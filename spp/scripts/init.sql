-- =============================================================
-- Инициализация схемы и демо-данные для СПП
-- =============================================================

-- Справочник отделов
CREATE TABLE IF NOT EXISTS departments (
    id          SERIAL PRIMARY KEY,
    code        VARCHAR(32)  NOT NULL UNIQUE,
    name        VARCHAR(256) NOT NULL,
    created_at  TIMESTAMPTZ  NOT NULL DEFAULT now()
);

-- Дерево СПП (SCD Type 2: historicity via valid_from / valid_to)
CREATE TABLE IF NOT EXISTS spp_nodes (
    id                  SERIAL PRIMARY KEY,
    business_key        VARCHAR(64)  NOT NULL,
    parent_business_key VARCHAR(64),
    code                VARCHAR(64)  NOT NULL,
    name                VARCHAR(512) NOT NULL,
    level               INTEGER      NOT NULL,
    is_active           BOOLEAN      NOT NULL DEFAULT true,
    valid_from          DATE         NOT NULL,
    valid_to            DATE,
    created_at          TIMESTAMPTZ  NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS ix_spp_nodes_bkey  ON spp_nodes (business_key);
CREATE INDEX IF NOT EXISTS ix_spp_nodes_valid ON spp_nodes (valid_from, valid_to);

-- Связь узлов СПП с отделами
CREATE TABLE IF NOT EXISTS spp_department_links (
    id             SERIAL PRIMARY KEY,
    spp_node_id    INTEGER NOT NULL REFERENCES spp_nodes   (id) ON DELETE CASCADE,
    department_id  INTEGER NOT NULL REFERENCES departments (id) ON DELETE CASCADE,
    created_at     TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Результаты расчётов
CREATE TABLE IF NOT EXISTS calculation_results (
    id              UUID         PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id      VARCHAR(128) NOT NULL,
    total_amount    NUMERIC(18,2) NOT NULL,
    snapshot        JSONB        NOT NULL,
    spp_valid_date  DATE         NOT NULL,
    status          VARCHAR(32)  NOT NULL DEFAULT 'saved',
    created_at      TIMESTAMPTZ  NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS ix_calc_session ON calculation_results (session_id);
CREATE INDEX IF NOT EXISTS ix_calc_created ON calculation_results (created_at);

-- =============================================================
-- Демо-данные
-- =============================================================

INSERT INTO departments (code, name) VALUES
    ('DEPT-FIN',  'Финансовый департамент'),
    ('DEPT-IT',   'Департамент информационных технологий'),
    ('DEPT-OPS',  'Операционный департамент'),
    ('DEPT-HR',   'Департамент управления персоналом'),
    ('DEPT-RISK', 'Риск-менеджмент'),
    ('DEPT-MKT',  'Маркетинг и развитие')
ON CONFLICT (code) DO NOTHING;

-- =============================================================
-- Срез 1: начальная структура с 2024-01-01
-- Три уровня: Программа -> Подпрограмма -> Мероприятие
-- =============================================================

INSERT INTO spp_nodes (business_key, parent_business_key, code, name, level, is_active, valid_from, valid_to) VALUES

-- Уровень 0: корневые программы
('BK-01',     NULL,    '01',     'Цифровая трансформация',             0, true,  '2024-01-01', NULL),
('BK-02',     NULL,    '02',     'Операционная эффективность',         0, true,  '2024-01-01', NULL),
('BK-03',     NULL,    '03',     'Управление персоналом',              0, true,  '2024-01-01', NULL),

-- Уровень 1: подпрограммы — дочерние к BK-01
('BK-01-01',  'BK-01', '01.01',  'Инфраструктура и платформы',         1, true,  '2024-01-01', NULL),
('BK-01-02',  'BK-01', '01.02',  'Прикладные системы',                 1, true,  '2024-01-01', NULL),
('BK-01-03',  'BK-01', '01.03',  'Данные и аналитика',                 1, true,  '2024-01-01', NULL),

-- Уровень 1: подпрограммы — дочерние к BK-02
('BK-02-01',  'BK-02', '02.01',  'Автоматизация процессов',            1, true,  '2024-01-01', NULL),
('BK-02-02',  'BK-02', '02.02',  'Снижение операционных затрат',       1, true,  '2024-01-01', NULL),

-- Уровень 1: подпрограммы — дочерние к BK-03
('BK-03-01',  'BK-03', '03.01',  'Обучение и развитие',                1, true,  '2024-01-01', NULL),
('BK-03-02',  'BK-03', '03.02',  'Рекрутинг',                          1, true,  '2024-01-01', NULL),

-- Уровень 2: мероприятия — дочерние к BK-01-01
('BK-01-01-01', 'BK-01-01', '01.01.01', 'Модернизация серверной инфраструктуры', 2, true,  '2024-01-01', NULL),
('BK-01-01-02', 'BK-01-01', '01.01.02', 'Внедрение облачных сервисов',           2, true,  '2024-01-01', NULL),
('BK-01-01-03', 'BK-01-01', '01.01.03', 'Сетевая безопасность',                  2, true,  '2024-01-01', NULL),

-- Уровень 2: мероприятия — дочерние к BK-01-02
('BK-01-02-01', 'BK-01-02', '01.02.01', 'CRM-система',                           2, true,  '2024-01-01', NULL),
('BK-01-02-02', 'BK-01-02', '01.02.02', 'ERP-интеграция',                         2, true,  '2024-01-01', NULL),

-- Уровень 2: мероприятия — дочерние к BK-01-03
('BK-01-03-01', 'BK-01-03', '01.03.01', 'Хранилище данных',                       2, true,  '2024-01-01', NULL),
('BK-01-03-02', 'BK-01-03', '01.03.02', 'BI-платформа',                           2, true,  '2024-01-01', NULL),

-- Уровень 2: мероприятия — дочерние к BK-02-01
('BK-02-01-01', 'BK-02-01', '02.01.01', 'RPA-роботизация',                        2, true,  '2024-01-01', NULL),
('BK-02-01-02', 'BK-02-01', '02.01.02', 'Цифровой документооборот',               2, true,  '2024-01-01', NULL),

-- Уровень 2: мероприятия — дочерние к BK-02-02
('BK-02-02-01', 'BK-02-02', '02.02.01', 'Оптимизация логистики',                  2, true,  '2024-01-01', NULL),
('BK-02-02-02', 'BK-02-02', '02.02.02', 'Управление поставками',                  2, true,  '2024-01-01', NULL),

-- Уровень 2: мероприятия — дочерние к BK-03-01
('BK-03-01-01', 'BK-03-01', '03.01.01', 'Корпоративный университет',              2, true,  '2024-01-01', NULL),
('BK-03-01-02', 'BK-03-01', '03.01.02', 'Программы наставничества',               2, true,  '2024-01-01', NULL),

-- Уровень 2: мероприятия — дочерние к BK-03-02
('BK-03-02-01', 'BK-03-02', '03.02.01', 'Внешний рекрутинг',                      2, true,  '2024-01-01', NULL),
('BK-03-02-02', 'BK-03-02', '03.02.02', 'Реферальная программа',                  2, false, '2024-01-01', NULL);

-- =============================================================
-- Срез 2: изменение структуры с 2024-07-01
-- Закрываем старую запись BK-01-03 (аналитика переименована)
-- и открываем новую версию + добавляем новый узел
-- =============================================================

-- Закрываем старую запись
UPDATE spp_nodes
SET valid_to = '2024-06-30'
WHERE business_key = 'BK-01-03' AND valid_to IS NULL;

-- Открываем новую версию с новым именем
INSERT INTO spp_nodes (business_key, parent_business_key, code, name, level, is_active, valid_from, valid_to) VALUES
('BK-01-03',  'BK-01', '01.03',  'Данные, аналитика и ML',             1, true,  '2024-07-01', NULL);

-- Новый узел в дереве — появился с середины года
INSERT INTO spp_nodes (business_key, parent_business_key, code, name, level, is_active, valid_from, valid_to) VALUES
('BK-01-03-03', 'BK-01-03', '01.03.03', 'ML и предиктивная аналитика',          2, true,  '2024-07-01', NULL);

-- =============================================================
-- Срез 3: ещё одно изменение с 2025-01-01
-- Программа BK-02 переструктурирована: добавили подпрограмму
-- =============================================================

INSERT INTO spp_nodes (business_key, parent_business_key, code, name, level, is_active, valid_from, valid_to) VALUES
('BK-02-03',    'BK-02',    '02.03',    'Качество и контроль',                 1, true,  '2025-01-01', NULL),
('BK-02-03-01', 'BK-02-03', '02.03.01', 'Системы менеджмента качества',        2, true,  '2025-01-01', NULL),
('BK-02-03-02', 'BK-02-03', '02.03.02', 'Внутренний аудит',                    2, true,  '2025-01-01', NULL);

-- =============================================================
-- Привязка отделов к листовым узлам
-- =============================================================

INSERT INTO spp_department_links (spp_node_id, department_id)
SELECT n.id, d.id
FROM spp_nodes n, departments d
WHERE n.business_key = 'BK-01-01-01' AND d.code = 'DEPT-IT'
  AND n.valid_to IS NULL;

INSERT INTO spp_department_links (spp_node_id, department_id)
SELECT n.id, d.id
FROM spp_nodes n, departments d
WHERE n.business_key = 'BK-01-01-02' AND d.code = 'DEPT-IT'
  AND n.valid_to IS NULL;

INSERT INTO spp_department_links (spp_node_id, department_id)
SELECT n.id, d.id
FROM spp_nodes n, departments d
WHERE n.business_key = 'BK-01-01-03' AND d.code = 'DEPT-IT'
  AND n.valid_to IS NULL;

INSERT INTO spp_department_links (spp_node_id, department_id)
SELECT n.id, d.id
FROM spp_nodes n, departments d
WHERE n.business_key = 'BK-01-02-01' AND d.code IN ('DEPT-IT', 'DEPT-OPS')
  AND n.valid_to IS NULL;

INSERT INTO spp_department_links (spp_node_id, department_id)
SELECT n.id, d.id
FROM spp_nodes n, departments d
WHERE n.business_key = 'BK-01-02-02' AND d.code = 'DEPT-FIN'
  AND n.valid_to IS NULL;

INSERT INTO spp_department_links (spp_node_id, department_id)
SELECT n.id, d.id
FROM spp_nodes n, departments d
WHERE n.business_key = 'BK-01-03-01' AND d.code = 'DEPT-IT'
  AND n.valid_to IS NULL;

INSERT INTO spp_department_links (spp_node_id, department_id)
SELECT n.id, d.id
FROM spp_nodes n, departments d
WHERE n.business_key = 'BK-01-03-02' AND d.code IN ('DEPT-IT', 'DEPT-FIN')
  AND n.valid_to IS NULL;

INSERT INTO spp_department_links (spp_node_id, department_id)
SELECT n.id, d.id
FROM spp_nodes n, departments d
WHERE n.business_key = 'BK-02-01-01' AND d.code = 'DEPT-OPS'
  AND n.valid_to IS NULL;

INSERT INTO spp_department_links (spp_node_id, department_id)
SELECT n.id, d.id
FROM spp_nodes n, departments d
WHERE n.business_key = 'BK-02-01-02' AND d.code = 'DEPT-OPS'
  AND n.valid_to IS NULL;

INSERT INTO spp_department_links (spp_node_id, department_id)
SELECT n.id, d.id
FROM spp_nodes n, departments d
WHERE n.business_key = 'BK-02-02-01' AND d.code = 'DEPT-OPS'
  AND n.valid_to IS NULL;

INSERT INTO spp_department_links (spp_node_id, department_id)
SELECT n.id, d.id
FROM spp_nodes n, departments d
WHERE n.business_key = 'BK-02-02-02' AND d.code IN ('DEPT-OPS', 'DEPT-FIN')
  AND n.valid_to IS NULL;

INSERT INTO spp_department_links (spp_node_id, department_id)
SELECT n.id, d.id
FROM spp_nodes n, departments d
WHERE n.business_key = 'BK-03-01-01' AND d.code = 'DEPT-HR'
  AND n.valid_to IS NULL;

INSERT INTO spp_department_links (spp_node_id, department_id)
SELECT n.id, d.id
FROM spp_nodes n, departments d
WHERE n.business_key = 'BK-03-01-02' AND d.code = 'DEPT-HR'
  AND n.valid_to IS NULL;

INSERT INTO spp_department_links (spp_node_id, department_id)
SELECT n.id, d.id
FROM spp_nodes n, departments d
WHERE n.business_key = 'BK-03-02-01' AND d.code = 'DEPT-HR'
  AND n.valid_to IS NULL;

INSERT INTO spp_department_links (spp_node_id, department_id)
SELECT n.id, d.id
FROM spp_nodes n, departments d
WHERE n.business_key = 'BK-01-03-03' AND d.code IN ('DEPT-IT', 'DEPT-RISK')
  AND n.valid_to IS NULL;

INSERT INTO spp_department_links (spp_node_id, department_id)
SELECT n.id, d.id
FROM spp_nodes n, departments d
WHERE n.business_key = 'BK-02-03-01' AND d.code = 'DEPT-OPS'
  AND n.valid_to IS NULL;

INSERT INTO spp_department_links (spp_node_id, department_id)
SELECT n.id, d.id
FROM spp_nodes n, departments d
WHERE n.business_key = 'BK-02-03-02' AND d.code IN ('DEPT-FIN', 'DEPT-RISK')
  AND n.valid_to IS NULL;
