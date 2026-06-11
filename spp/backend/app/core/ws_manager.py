import asyncio
import json
from typing import Any
from fastapi import WebSocket


class ConnectionManager:
    """
    Хранит активные WebSocket-соединения, сгруппированные по session_id.
    При сохранении расчёта в БД бродкастим всем участникам сессии.
    """

    def __init__(self):
        self._connections: dict[str, list[WebSocket]] = {}
        self._lock = asyncio.Lock()

    async def connect(self, session_id: str, websocket: WebSocket):
        await websocket.accept()
        async with self._lock:
            if session_id not in self._connections:
                self._connections[session_id] = []
            self._connections[session_id].append(websocket)

    async def disconnect(self, session_id: str, websocket: WebSocket):
        async with self._lock:
            if session_id in self._connections:
                try:
                    self._connections[session_id].remove(websocket)
                except ValueError:
                    pass
                if not self._connections[session_id]:
                    del self._connections[session_id]

    async def broadcast_to_session(self, session_id: str, message: dict[str, Any]):
        async with self._lock:
            targets = list(self._connections.get(session_id, []))

        dead = []
        for ws in targets:
            try:
                await ws.send_text(json.dumps(message, default=str))
            except Exception:
                dead.append(ws)

        if dead:
            async with self._lock:
                for ws in dead:
                    try:
                        self._connections.get(session_id, []).remove(ws)
                    except ValueError:
                        pass


manager = ConnectionManager()
