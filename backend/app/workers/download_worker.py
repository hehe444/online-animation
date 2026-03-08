from __future__ import annotations

import asyncio
import time
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import SessionLocal
from app.models.download_task import DownloadTask
from app.services.log_service import LogService
from app.services.progress_service import ProgressService
from app.services.qbittorrent_service import QbittorrentService
from app.workers.process_worker import ProcessWorker


class DownloadWorker:
    def __init__(self) -> None:
        self.qbittorrent_service = QbittorrentService()
        self.log_service = LogService()
        self.progress_service = ProgressService()
        self.process_worker = ProcessWorker()

    def _publish(self, task: DownloadTask, message: str) -> None:
        asyncio.run(self.progress_service.publish_task(task, message))

    def _mark_failed(self, db: Session, task: DownloadTask, message: str) -> None:
        task.status = "failed"
        task.current_stage = "下载失败"
        task.error_stage = "downloading"
        task.error_message = message
        task.updated_at = datetime.now(timezone.utc)
        self.log_service.add_log(db, task.id, "failed", message, level="error")
        db.commit()
        db.refresh(task)
        self._publish(task, message)

    def sync_task_snapshot(self, db: Session, task: DownloadTask) -> bool:
        if not task.torrent_hash:
            raise RuntimeError("当前任务尚未记录 torrent hash，无法同步下载状态")

        snapshot = self.qbittorrent_service.get_download_snapshot(task.torrent_hash)
        if snapshot is None:
            raise RuntimeError("qBittorrent 中不存在该下载任务，无法同步状态")

        if not task.task_name or task.task_name == "未命名任务":
            task.task_name = snapshot["name"]

        task.status = "downloading"
        task.current_stage = "下载中"
        task.download_progress = snapshot["progress"]
        task.download_speed = snapshot["download_speed"]
        task.downloaded_size = snapshot["downloaded_size"]
        task.total_size = snapshot["total_size"]
        task.source_dir = snapshot.get("content_path") or snapshot["save_path"]
        task.error_stage = None
        task.error_message = None
        task.updated_at = datetime.now(timezone.utc)

        if snapshot["is_completed"]:
            task.status = "processing"
            task.current_stage = "下载完成，待扫描文件"
            task.download_progress = 100
            task.download_speed = 0
            task.source_dir = snapshot.get("content_path") or snapshot["save_path"]
            task.updated_at = datetime.now(timezone.utc)
            self.log_service.add_log(db, task.id, "processing", "手动同步后确认下载完成，进入文件扫描阶段")
            db.commit()
            db.refresh(task)
            self._publish(task, "手动同步后确认下载完成，进入文件扫描阶段")
            return True

        self.log_service.add_log(db, task.id, "downloading", "已手动同步 qBittorrent 下载状态")
        db.commit()
        db.refresh(task)
        self._publish(task, "已手动同步 qBittorrent 下载状态")
        return False

    def run_task(self, task_id: str, magnet_url: str) -> None:
        db = SessionLocal()
        try:
            task = db.get(DownloadTask, task_id)
            if task is None:
                return

            try:
                existing_snapshot = None
                if task.torrent_hash:
                    existing_snapshot = self.qbittorrent_service.get_download_snapshot(task.torrent_hash)

                if existing_snapshot is None:
                    task.current_stage = "提交下载任务中"
                    task.updated_at = datetime.now(timezone.utc)
                    db.commit()
                    db.refresh(task)
                    self._publish(task, "任务已提交，等待 qBittorrent 接收")

                    torrent_hash = self.qbittorrent_service.add_task(magnet_url, task.source_dir or settings.download_root)
                    task.torrent_hash = torrent_hash
                    task.status = "downloading"
                    task.current_stage = "下载中"
                    if not task.source_dir:
                        task.source_dir = settings.download_root
                    task.updated_at = datetime.now(timezone.utc)
                    self.log_service.add_log(db, task.id, "downloading", "已提交到 qBittorrent")
                    db.commit()
                    db.refresh(task)
                    self._publish(task, "已提交到 qBittorrent")
                else:
                    task.status = "downloading"
                    task.current_stage = "下载中"
                    task.updated_at = datetime.now(timezone.utc)
                    self.log_service.add_log(db, task.id, "downloading", "检测到已有下载任务，继续监控下载进度")
                    db.commit()
                    db.refresh(task)
                    self._publish(task, "检测到已有下载任务，继续监控下载进度")
            except Exception as exc:
                self._mark_failed(db, task, f"提交下载任务失败: {exc}")
                return

            while True:
                time.sleep(settings.qbt_poll_interval_seconds)
                task = db.get(DownloadTask, task_id)
                if task is None or not task.torrent_hash:
                    return

                try:
                    snapshot = self.qbittorrent_service.get_download_snapshot(task.torrent_hash)
                except Exception as exc:
                    self._mark_failed(db, task, f"查询下载进度失败: {exc}")
                    return

                if snapshot is None:
                    self._mark_failed(db, task, "下载任务不存在或已被移除")
                    return

                if not task.task_name or task.task_name == "未命名任务":
                    task.task_name = snapshot["name"]
                task.status = "downloading"
                task.current_stage = "下载中"
                task.download_progress = snapshot["progress"]
                task.download_speed = snapshot["download_speed"]
                task.downloaded_size = snapshot["downloaded_size"]
                task.total_size = snapshot["total_size"]
                task.source_dir = snapshot.get("content_path") or snapshot["save_path"]
                task.updated_at = datetime.now(timezone.utc)
                db.commit()
                db.refresh(task)
                self._publish(task, "下载进度更新")

                if snapshot["is_completed"]:
                    task.status = "processing"
                    task.current_stage = "下载完成，待扫描文件"
                    task.download_progress = 100
                    task.download_speed = 0
                    task.finished_at = None
                    task.source_dir = snapshot.get("content_path") or snapshot["save_path"]
                    task.updated_at = datetime.now(timezone.utc)
                    self.log_service.add_log(db, task.id, "processing", "下载完成，等待进入文件扫描阶段")
                    db.commit()
                    db.refresh(task)
                    self._publish(task, "下载完成，待扫描文件")
                    self.process_worker.run_task(task.id)
                    return
        finally:
            db.close()