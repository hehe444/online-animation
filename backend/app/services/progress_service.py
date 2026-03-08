from app.core.websocket_manager import websocket_manager
from app.models.download_task import DownloadTask


class ProgressService:
    async def publish_task(self, task: DownloadTask, message: str) -> None:
        payload = {
            "taskId": task.id,
            "status": task.status,
            "currentStage": task.current_stage,
            "downloadProgress": float(task.download_progress or 0),
            "uploadProgress": float(task.upload_progress or 0),
            "downloadSpeed": task.download_speed,
            "message": message,
        }
        await websocket_manager.send_task_update(task.id, payload)