from __future__ import annotations

import asyncio
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.models.download_task import DownloadTask
from app.services.file_scan_service import FileScanService
from app.services.log_service import LogService
from app.services.media_process_service import MediaProcessService
from app.services.media_select_service import MediaSelectService
from app.services.progress_service import ProgressService
from app.workers.upload_worker import UploadWorker


class ProcessWorker:
    def __init__(self) -> None:
        self.file_scan_service = FileScanService()
        self.media_select_service = MediaSelectService()
        self.media_process_service = MediaProcessService()
        self.log_service = LogService()
        self.progress_service = ProgressService()
        self.upload_worker = UploadWorker()

    def _publish(self, task: DownloadTask, message: str) -> None:
        asyncio.run(self.progress_service.publish_task(task, message))

    def _mark_failed(self, db: Session, task: DownloadTask, message: str) -> None:
        failed_stage_label = "处理失败"
        if "扫描" in (task.current_stage or ""):
            failed_stage_label = "文件扫描失败"
        elif "识别" in (task.current_stage or ""):
            failed_stage_label = "媒体识别失败"
        task.status = "failed"
        task.current_stage = failed_stage_label
        task.error_stage = "processing"
        task.error_message = message
        task.updated_at = datetime.now(timezone.utc)
        self.log_service.add_log(db, task.id, "failed", message, level="error")
        db.commit()
        db.refresh(task)
        self._publish(task, message)

    def run_task(self, task_id: str) -> None:
        db = SessionLocal()
        try:
            task = db.get(DownloadTask, task_id)
            if task is None:
                return

            try:
                task.status = "processing"
                task.current_stage = "扫描文件中"
                task.updated_at = datetime.now(timezone.utc)
                self.log_service.add_log(db, task.id, "processing", "开始扫描下载目录")
                db.commit()
                db.refresh(task)
                self._publish(task, "开始扫描下载目录")

                files = self.file_scan_service.scan(db, task)
                self.log_service.add_log(db, task.id, "processing", f"文件扫描完成，共识别 {len(files)} 个节点")
                task.current_stage = "识别主视频中"
                task.updated_at = datetime.now(timezone.utc)
                db.commit()
                db.refresh(task)
                self._publish(task, "文件扫描完成，开始识别主视频")

                selection = self.media_select_service.select_primary_media(db, task)
                primary_video_name = selection.get("primary_video_name")
                subtitle_name = selection.get("default_subtitle_name")
                poster_name = selection.get("poster_name")
                summary_message = (
                    f"主视频: {primary_video_name or '未识别'}，"
                    f"字幕: {subtitle_name or '未识别'}，"
                    f"封面: {poster_name or '未识别'}"
                )
                self.log_service.add_log(db, task.id, "processing", f"媒体识别完成，{summary_message}")
                task.current_stage = "视频处理中"
                task.updated_at = datetime.now(timezone.utc)
                db.commit()
                db.refresh(task)
                self._publish(task, f"文件扫描完成，开始转码。{summary_message}")

                assets = self.media_process_service.process_primary_media(db, task)
                self.log_service.add_log(db, task.id, "processing", f"媒体处理完成，共生成 {len(assets)} 个资源文件")
                task.current_stage = "媒体处理完成，待上传"
                task.updated_at = datetime.now(timezone.utc)
                db.commit()
                db.refresh(task)
                self._publish(task, "媒体处理完成，待上传")

                self.upload_worker.run_task(task.id)
            except Exception as exc:
                self._mark_failed(db, task, f"文件扫描或媒体识别失败: {exc}")
        finally:
            db.close()