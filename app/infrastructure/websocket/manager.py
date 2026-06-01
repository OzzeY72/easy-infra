from collections import defaultdict

from fastapi import WebSocket


class ConnectionManager:
    def __init__(self) -> None:
        self._connections: dict[int, set[WebSocket]] = defaultdict(set)

    async def connect(self, deployment_id: int, ws: WebSocket) -> None:
        await ws.accept()
        self._connections[deployment_id].add(ws)

    def disconnect(self, deployment_id: int, ws: WebSocket) -> None:
        self._connections[deployment_id].discard(ws)
        if not self._connections[deployment_id]:
            del self._connections[deployment_id]

    async def broadcast(self, deployment_id: int, data: dict) -> None:
        dead: set[WebSocket] = set()
        for ws in list(self._connections.get(deployment_id, [])):
            try:
                await ws.send_json(data)
            except Exception:
                dead.add(ws)
        for ws in dead:
            self.disconnect(deployment_id, ws)


ws_manager = ConnectionManager()
