from __future__ import annotations

import asyncio
import time
from pathlib import Path

import oss2
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.download_task import DownloadTask
from app.models.media_asset import MediaAsset
from app.services.oss_client_service import OssClientService
from app.services.progress_service import ProgressService


class OssUploadService:
    def __init__(self) -> None:
        self.oss_client_service = OssClientService()
        self.progress_service = ProgressService()

    def _should_use_simple_upload(self, file_size: int) -> bool:
        threshold = max(1, settings.oss_simple_upload_threshold_mb) * 1024 * 1024
        return file_size <= threshold

    def _build_object_key(self, task_id: str, asset: MediaAsset) -> str:
        file_name = Path(asset.output_file_path or "").name
        folder_map = {
            "video": "video",
            "subtitle": "subtitle",
            "poster": "poster",
        }
        folder = folder_map.get(asset.asset_type, "misc")
        return f"anime/{task_id}/{folder}/{file_name}"

    def _build_oss_url(self, object_key: str) -> str:
        if settings.oss_public_url_base:
            return f"{settings.oss_public_url_base.rstrip('/')}/{object_key}"
        if settings.oss_host:
            return f"{settings.oss_host.rstrip('/')}/{object_key}"
        endpoint = settings.oss_endpoint or ""
        bucket = settings.oss_bucket_name or ""
        return f"https://{bucket}.{endpoint}/{object_key}"

    def _build_cdn_url(self, object_key: str) -> str:
        return f"{settings.oss_cdn_base_url.rstrip('/')}/{object_key}"

    def _upload_single_asset(
        self,
        bucket: oss2.Bucket,
        task: DownloadTask,
        object_key: str,
        output_path: Path,
        progress_callback,
    ) -> None:
        last_error: Exception | None = None
        part_size = max(1, settings.oss_upload_part_size_mb) * 1024 * 1024

        for attempt in range(1, settings.oss_upload_max_retries + 1):
            try:
                oss2.resumable_upload(
                    bucket,
                    object_key,
                    str(output_path),
                    part_size=part_size,
                    num_threads=max(1, settings.oss_upload_threads),
                    progress_callback=progress_callback,
                )
                return
            except oss2.exceptions.RequestError as exc:
                last_error = exc
                if attempt >= settings.oss_upload_max_retries:
                    break
                time.sleep(min(2 * attempt, 6))

        raise RuntimeError(
            f"OSS 上传超时或网络异常，已重试 {settings.oss_upload_max_retries} 次仍失败: {last_error}"
        ) from last_error

    def upload_task_assets(self, db: Session, task: DownloadTask, assets: list[MediaAsset]) -> list[MediaAsset]:
        bucket = self.oss_client_service.create_client()
        uploadable_assets = [asset for asset in assets if asset.output_file_path and Path(asset.output_file_path).exists()]
        if not uploadable_assets:
            raise RuntimeError("未找到可上传的输出文件")
        total_size = sum(Path(asset.output_file_path).stat().st_size for asset in uploadable_assets)
        uploaded_state = {"completed": 0, "last_percent": -1}

        async def publish(message: str) -> None:
            await self.progress_service.publish_task(task, message)

        def make_progress_callback(file_size: int):
            def callback(consumed_bytes: int, _: int) -> None:
                current_total = uploaded_state["completed"] + consumed_bytes
                percent = 100 if total_size == 0 else round(current_total / total_size * 100, 2)
                now = time.time()
                last_percent = uploaded_state.get("last_percent", -1)
                last_report_at = uploaded_state.get("last_report_at", 0.0)
                should_report = (
                    percent >= 100
                    or int(percent) >= last_percent + 5
                    or now - last_report_at >= 1.5
                )
                if should_report:
                    task.upload_progress = percent
                    db.commit()
                    db.refresh(task)
                    uploaded_state["last_percent"] = int(percent)
                    uploaded_state["last_report_at"] = now
                    asyncio.run(publish("上传进度更新"))
            return callback

        for asset in uploadable_assets:
            output_path = Path(asset.output_file_path or "")
            file_size = output_path.stat().st_size
            object_key = self._build_object_key(task.id, asset)
            progress_callback = make_progress_callback(file_size)
            if self._should_use_simple_upload(file_size):
                bucket.put_object_from_file(object_key, str(output_path), progress_callback=progress_callback)
            else:
                self._upload_single_asset(bucket, task, object_key, output_path, progress_callback)
            asset.oss_key = object_key
            asset.oss_url = self._build_oss_url(object_key)
            asset.cdn_url = self._build_cdn_url(object_key)
            uploaded_state["completed"] += file_size
            task.upload_progress = 100 if total_size == 0 else round(uploaded_state["completed"] / total_size * 100, 2)
            db.flush()

        return uploadable_assets