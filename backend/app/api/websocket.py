from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.core.websocket_manager import websocket_manager

router = APIRouter(tags=["progress"])


@router.websocket("/progress")
async def progress_socket(websocket: WebSocket) -> None:
    await websocket_manager.connect(websocket)
    try:
        while True:
            payload = await websocket.receive_json()
            task_id = payload.get("taskId")
            if task_id:
                websocket_manager.subscribe(task_id, websocket)
    except WebSocketDisconnect:
        websocket_manager.disconnect(websocket)
    except Exception:
        websocket_manager.disconnect(websocket)