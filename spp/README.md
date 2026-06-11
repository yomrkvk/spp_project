# Модуль управления СПП

Прототип веб-приложения для управления иерархическим справочником структуры программ и проектов (СПП) с историчностью, каскадным распределением бюджетов и экспортом в Excel.

## Быстрый старт

```bash
git clone <repo-url>
cd spp
docker-compose up --build
```

Приложение будет доступно:

- Фронтенд: http://localhost:3000
- API (Swagger): http://localhost:8000/docs
- Health: http://localhost:8000/health

Первый запуск занимает 2-3 минуты: собираются образы, PostgreSQL инициализируется с демо-данными через `scripts/init.sql`.

## Стек

| Слой | Технология |
|---|---|
| API | Python 3.12, FastAPI 0.115, SQLAlchemy 2.0 async |
| БД | PostgreSQL 16 |
| Кэш | Redis 7 |
| Фронт | Next.js 15 (App Router), React 19, Tailwind CSS |
| Контейнеры | Docker, docker-compose |
| Экспорт | openpyxl 3.1 |

## Архитектурные решения

### Историчность СПП — SCD Type 2

Каждый узел дерева имеет поля `valid_from` / `valid_to`. При запросе среза на дату выполняется условие:

```sql
WHERE valid_from <= :date AND (valid_to IS NULL OR valid_to > :date)
```

Это позволяет получить точный срез структуры на любую историческую дату без хранения дублей всей схемы целиком. При изменении узла старая запись закрывается (выставляется `valid_to`), новая открывается с новым `valid_from` — identity узла сохраняется через `business_key`.

### Redis -> БД -> Real-time

Схема работы:

```
Клиент → POST /distribution/run
          └── алгоритм считает распределение
          └── результат пишется в Redis (TTL=1h, ключ calc:{session}:{uuid})
          └── возвращает redis_key + дерево с суммами

Клиент → POST /distribution/save  (с redis_key)
          └── читаем из Redis
          └── пишем в PostgreSQL (snapshot JSONB)
          └── WS-бродкаст всем соединениям сессии → {"event": "calculation_saved", ...}

Клиент (WebSocket) → получает событие → вставляет запись в список без перезагрузки
```

Зачем Redis: расчёт может быть отменён или скорректирован до сохранения. Временное хранение в Redis изолирует черновик от постоянных данных и не загрязняет БД промежуточными состояниями.

### Алгоритм распределения

1. Из выбранных узлов определяются "корни веток" — узлы, чьи родители не выбраны.
2. Общая сумма делится поровну между корнями веток. Остаток от деления (копейки) добавляется к первому корню.
3. Каждый корень рекурсивно раздаёт свою долю поровну между листьями своего поддерева.
4. После раздачи листьям — проход снизу вверх: каждый родитель суммирует детей.
5. Все значения округлены до двух знаков через `ROUND_HALF_UP`.

### Сессионность

`session_id` — UUID, генерируется в `sessionStorage` браузера при первом открытии вкладки. WebSocket подключается к каналу `/ws/{session_id}`. Таким образом, несколько вкладок одного пользователя с одним `session_id` синхронизируются автоматически.

## Демо-данные

При первом старте `scripts/init.sql` создаёт:

- 6 отделов
- Дерево СПП с тремя срезами:
  - `2024-01-01` — начальная структура (3 программы, 7 подпрограмм, 16 мероприятий)
  - `2024-07-01` — переименование подпрограммы "Данные и аналитика" + добавление узла ML
  - `2025-01-01` — добавление новой подпрограммы "Качество и контроль"
- Привязки мероприятий к отделам
- Один узел со статусом "Недействующий" для демонстрации фильтрации

## API endpoints

| Метод | Путь | Описание |
|---|---|---|
| GET | /api/v1/spp/dates | Список доступных дат срезов |
| GET | /api/v1/spp/tree?at_date= | Дерево на дату |
| POST | /api/v1/distribution/run | Запуск распределения (результат в Redis) |
| POST | /api/v1/distribution/save | Перенос из Redis в PostgreSQL |
| GET | /api/v1/calculations?session_id= | Список сохранённых расчётов сессии |
| GET | /api/v1/calculations/{id} | Конкретный расчёт |
| GET | /api/v1/calculations/{id}/export | Скачать Excel |
| WS | /api/v1/ws/{session_id} | Подписка на события сессии |

## Структура проекта

```
spp/
├── backend/
│   ├── app/
│   │   ├── api/router.py          -- все эндпоинты
│   │   ├── core/
│   │   │   ├── config.py          -- настройки из env
│   │   │   ├── database.py        -- async SQLAlchemy
│   │   │   ├── redis_client.py    -- async Redis
│   │   │   └── ws_manager.py      -- WS connection manager
│   │   ├── models/models.py       -- ORM-модели
│   │   ├── schemas/schemas.py     -- Pydantic v2 схемы
│   │   └── services/
│   │       ├── distribution.py    -- алгоритм распределения
│   │       ├── spp_service.py     -- бизнес-логика
│   │       └── excel_service.py   -- генерация xlsx
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── app/                   -- Next.js App Router
│       ├── components/
│       │   ├── SppApp.tsx         -- корневой клиентский компонент
│       │   ├── tree/              -- дерево и выбор даты
│       │   ├── distribution/      -- панель распределения
│       │   └── saved/             -- список сохранённых
│       ├── hooks/useSessionWs.ts  -- WebSocket хук
│       ├── lib/
│       │   ├── api.ts             -- typed HTTP-клиент
│       │   └── session.ts         -- управление session_id
│       └── types/index.ts         -- TypeScript типы
├── scripts/init.sql               -- DDL + демо-данные
├── docker-compose.yml
└── README.md
```
