from __future__ import annotations

import os
from pathlib import Path

from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.models.download_task import DownloadTask
from app.models.task_file import TaskFile


class FileScanService:
    VIDEO_EXTENSIONS = {".mkv", ".mp4", ".avi", ".mov", ".wmv", ".m4v", ".webm"}
    SUBTITLE_EXTENSIONS = {".ass", ".ssa", ".srt", ".vtt", ".sub"}
    IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp"}

    def _resolve_root(self, task: DownloadTask) -> Path:
        if not task.source_dir:
            raise FileNotFoundError("任务未记录下载目录")
        source_path = Path(task.source_dir)
        if not source_path.exists():
            raise FileNotFoundError(f"下载目录不存在: {source_path}")
        return source_path

    def _get_file_type(self, path: Path, is_dir: bool) -> tuple[str, bool, str | None]:
        if is_dir:
            return "directory", False, None

        suffix = path.suffix.lower()
        if suffix in self.VIDEO_EXTENSIONS:
            return "video", True, suffix.lstrip(".")
        if suffix in self.SUBTITLE_EXTENSIONS:
            return "subtitle", False, suffix.lstrip(".")
        if suffix in self.IMAGE_EXTENSIONS:
            return "image", False, suffix.lstrip(".")
        return "other", False, suffix.lstrip(".") if suffix else None

    def scan(self, db: Session, task: DownloadTask) -> list[TaskFile]:
        root = self._resolve_root(task)

        db.execute(delete(TaskFile).where(TaskFile.task_id == task.id))
        db.flush()

        entries: list[TaskFile] = []
        sort_index = 0

        if root.is_file():
            file_type, playable, file_ext = self._get_file_type(root, False)
            file_record = TaskFile(
                task_id=task.id,
                file_path=root.name,
                parent_path=None,
                file_name=root.name,
                file_type=file_type,
                file_ext=file_ext,
                file_size=root.stat().st_size,
                is_dir=False,
                depth=0,
                sort_index=sort_index,
                playable=playable,
                selected_as_main=False,
            )
            db.add(file_record)
            entries.append(file_record)
            db.flush()
            return entries

        for current_root, dirs, files in os.walk(root):
            current_path = Path(current_root)
            relative_root = current_path.relative_to(root)
            depth = len(relative_root.parts)
            parent_path = str(relative_root.parent).replace("\\", "/") if relative_root.parts else None
            if parent_path == ".":
                parent_path = None

            dirs.sort()
            files.sort()

            for directory_name in dirs:
                sort_index += 1
                dir_relative = (relative_root / directory_name) if relative_root.parts else Path(directory_name)
                dir_record = TaskFile(
                    task_id=task.id,
                    file_path=str(dir_relative).replace("\\", "/"),
                    parent_path=str(relative_root).replace("\\", "/") if relative_root.parts else None,
                    file_name=directory_name,
                    file_type="directory",
                    file_ext=None,
                    file_size=0,
                    is_dir=True,
                    depth=depth,
                    sort_index=sort_index,
                    playable=False,
                    selected_as_main=False,
                )
                db.add(dir_record)
                entries.append(dir_record)

            for file_name in files:
                sort_index += 1
                file_path = current_path / file_name
                relative_path = (relative_root / file_name) if relative_root.parts else Path(file_name)
                file_type, playable, file_ext = self._get_file_type(file_path, False)
                file_record = TaskFile(
                    task_id=task.id,
                    file_path=str(relative_path).replace("\\", "/"),
                    parent_path=str(relative_root).replace("\\", "/") if relative_root.parts else None,
                    file_name=file_name,
                    file_type=file_type,
                    file_ext=file_ext,
                    file_size=file_path.stat().st_size,
                    is_dir=False,
                    depth=depth,
                    sort_index=sort_index,
                    playable=playable,
                    selected_as_main=False,
                )
                db.add(file_record)
                entries.append(file_record)

        db.flush()
        return entries