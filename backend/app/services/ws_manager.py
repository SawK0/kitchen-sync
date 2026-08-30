import uuid

from fastapi import WebSocket


class ConnectionManager:
    """In-process WebSocket room registry.

    Single-instance only, fine for one backend replica. Scaling to multiple
    replicas needs a shared pub/sub (Redis) fanning out to each replica's
    local connections instead — noted here rather than built, since this
    project runs as a single backend container.
    """

    def __init__(self) -> None:
        self._kitchen: set[WebSocket] = set()
        self._tables: dict[str, set[WebSocket]] = {}

    async def connect_kitchen(self, ws: WebSocket) -> None:
        await ws.accept()
        self._kitchen.add(ws)

    def disconnect_kitchen(self, ws: WebSocket) -> None:
        self._kitchen.discard(ws)

    async def connect_table(self, ws: WebSocket, table_id: uuid.UUID) -> None:
        await ws.accept()
        self._tables.setdefault(str(table_id), set()).add(ws)

    def disconnect_table(self, ws: WebSocket, table_id: uuid.UUID) -> None:
        room = self._tables.get(str(table_id))
        if room:
            room.discard(ws)

    async def broadcast_kitchen(self, message: dict) -> None:
        for ws in list(self._kitchen):
            await ws.send_json(message)

    async def broadcast_table(self, table_id: uuid.UUID, message: dict) -> None:
        for ws in list(self._tables.get(str(table_id), ())):
            await ws.send_json(message)


manager = ConnectionManager()
