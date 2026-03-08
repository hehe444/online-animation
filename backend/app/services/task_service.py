import shutil
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.core.config import settings
from app.models.download_task import DownloadTask
from app.models.task_file import TaskFile
from app.services.log_service import LogService
from app.services.qbittorrent_service import QbittorrentService


class TaskService:
    def __init__(self) -> None:
        self.log_service = LogService()
        self.qbittorrent_service = QbittorrentService()

    def create_task(self, db: Session, magnet_url: str, task_name: str | None = None) -> DownloadTask:
        normalized_task_name = (task_name or "").strip() or "未命名任务"
        task = DownloadTask(magnet_url=magnet_url, task_name=normalized_task_name)
        db.add(task)
        db.flush()
        self.log_service.add_log(db, task.id, "pending", "创建任务成功")
        db.commit()
        db.refresh(task)
        return task

    def list_tasks(self, db: Session, page: int, page_size: int, status: str | None, keyword: str | None) -> tuple[int, list[DownloadTask]]:
        statement = select(DownloadTask).options(selectinload(DownloadTask.files)).order_by(DownloadTask.updated_at.desc())
        statement = statement.options(selectinload(DownloadTask.assets))
        count_statement = select(func.count(DownloadTask.id))

        filters = []
        if status:
            filters.append(DownloadTask.status == status)
        if keyword:
            like_value = f"%{keyword}%"
            filters.append(or_(DownloadTask.task_name.like(like_value), DownloadTask.magnet_url.like(like_value)))
        if filters:
            statement = statement.where(*filters)
            count_statement = count_statement.where(*filters)

        total = db.scalar(count_statement) or 0
        items = db.scalars(statement.offset((page - 1) * page_size).limit(page_size)).all()
        return total, list(items)

    def get_task(self, db: Session, task_id: str) -> DownloadTask | None:
        statement = (
            select(DownloadTask)
            .where(DownloadTask.id == task_id)
            .options(
                selectinload(DownloadTask.files),
                selectinload(DownloadTask.assets),
                selectinload(DownloadTask.logs),
            )
        )
        return db.scalars(statement).first()

    def list_task_files(self, db: Session, task_id: str) -> list[TaskFile]:
        statement = select(TaskFile).where(TaskFile.task_id == task_id).order_by(TaskFile.depth.asc(), TaskFile.sort_index.asc(), TaskFile.file_name.asc())
        return list(db.scalars(statement).all())

    def prepare_retry(self, db: Session, task: DownloadTask) -> DownloadTask:
        retry_stage = task.error_stage or "downloading"

        task.error_stage = None
        task.error_message = None
        task.finished_at = None
        task.updated_at = datetime.now(timezone.utc)

        if retry_stage == "downloading":
            task.status = "pending"
            task.current_stage = "准备重新下载"
            task.upload_progress = 0
        elif retry_stage == "processing":
            task.status = "processing"
            task.current_stage = "准备重新处理"
            task.upload_progress = 0
        elif retry_stage == "uploading":
            task.status = "uploading"
            task.current_stage = "准备重新上传"
            task.upload_progress = 0
        else:
            task.status = "pending"
            task.current_stage = "准备重新执行"

        self.log_service.add_log(db, task.id, task.status, f"任务准备重试，重试阶段: {retry_stage}")
        db.commit()
        db.refresh(task)
        return task

    def _is_within_root(self, target_path: Path, root_path: Path) -> bool:
        try:
            target_path.resolve().relative_to(root_path.resolve())
            return True
        except ValueError:
            return False

    def _remove_managed_path(self, path_str: str | None, managed_root: str) -> None:
        if not path_str:
            return

        target_path = Path(path_str).resolve()
        root_path = Path(managed_root).resolve()

        if target_path == root_path:
            return
        if not self._is_within_root(target_path, root_path):
            return
        if not target_path.exists():
            return

        if target_path.is_dir():
            shutil.rmtree(target_path, ignore_errors=False)
        else:
            target_path.unlink(missing_ok=True)

    def delete_task(self, db: Session, task: DownloadTask) -> None:
        if task.torrent_hash:
            try:
                self.qbittorrent_service.delete_task(task.torrent_hash, delete_files=False)
            except Exception:
                pass

        self._remove_managed_path(task.output_dir, settings.output_root)
        self._remove_managed_path(task.source_dir, settings.download_root)

        db.delete(task)
        db.commit()