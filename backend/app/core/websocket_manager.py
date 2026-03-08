from collections import defaultdict

from fastapi import WebSocket


class WebSocketManager:
    def __init__(self) -> None:
        self.connections: set[WebSocket] = set()
        self.subscriptions: dict[str, set[WebSocket]] = defaultdict(set)

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        self.connections.add(websocket)

    def disconnect(self, websocket: WebSocket) -> None:
        self.connections.discard(websocket)
        for sockets in self.subscriptions.values():
            sockets.discard(websocket)

    def subscribe(self, task_id: str, websocket: WebSocket) -> None:
        self.subscriptions[task_id].add(websocket)

    async def send_task_update(self, task_id: str, payload: dict) -> None:
        targets = self.subscriptions.get(task_id) or self.connections
        stale_connections: list[WebSocket] = []
        for websocket in targets:
            try:
                await websocket.send_json(payload)
            except Exception:
                stale_connections.append(websocket)
        for websocket in stale_connections:
            self.disconnect(websocket)


websocket_manager = WebSocketManager()