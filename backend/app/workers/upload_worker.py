from __future__ import annotations

import asyncio
from datetime import datetime, timezone

from sqlalchemy import select

from app.core.database import SessionLocal
from app.models.download_task import DownloadTask
from app.models.media_asset import MediaAsset
from app.services.log_service import LogService
from app.services.oss_upload_service import OssUploadService
from app.services.progress_service import ProgressService


class UploadWorker:
    def __init__(self) -> None:
        self.log_service = LogService()
        self.oss_upload_service = OssUploadService()
        self.progress_service = ProgressService()

    def _publish(self, task: DownloadTask, message: str) -> None:
        asyncio.run(self.progress_service.publish_task(task, message))

    def run_task(self, task_id: str) -> None:
        db = SessionLocal()
        try:
            task = db.get(DownloadTask, task_id)
            if task is None:
                return

            assets = list(db.scalars(select(MediaAsset).where(MediaAsset.task_id == task.id).order_by(MediaAsset.is_primary.desc(), MediaAsset.created_at.asc())).all())
            if not assets:
                raise RuntimeError("未找到可上传资源")

            try:
                task.status = "uploading"
                task.current_stage = "上传 OSS 中"
                task.upload_progress = 0
                task.updated_at = datetime.now(timezone.utc)
                self.log_service.add_log(db, task.id, "uploading", "开始上传处理后资源到 OSS")
                db.commit()
                db.refresh(task)
                self._publish(task, "开始上传处理后资源到 OSS")

                self.oss_upload_service.upload_task_assets(db, task, assets)
                task.status = "ready"
                task.current_stage = "已完成"
                task.upload_progress = 100
                task.finished_at = datetime.now(timezone.utc)
                task.updated_at = datetime.now(timezone.utc)
                self.log_service.add_log(db, task.id, "ready", "资源上传完成，已生成播放地址")
                db.commit()
                db.refresh(task)
                self._publish(task, "资源上传完成，已生成播放地址")
            except Exception as exc:
                task.status = "failed"
                task.current_stage = "上传失败"
                task.error_stage = "uploading"
                task.error_message = str(exc)
                task.updated_at = datetime.now(timezone.utc)
                self.log_service.add_log(db, task.id, "failed", f"上传失败: {exc}", level="error")
                db.commit()
                db.refresh(task)
                self._publish(task, f"上传失败: {exc}")
        finally:
            db.close()