from __future__ import annotations

from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.download_task import DownloadTask
from app.models.task_file import TaskFile


class MediaSelectService:
    TRAILER_KEYWORDS = {"sample", "trailer", "preview", "op", "ed", "cm"}
    POSTER_KEYWORDS = {"cover", "poster", "folder"}

    def _normalized_stem(self, file_name: str) -> str:
        stem = Path(file_name).stem.lower()
        for token in [" ", "_", "-", ".", "[", "]", "(", ")"]:
            stem = stem.replace(token, "")
        return stem

    def _contains_trailer_keyword(self, file_name: str) -> bool:
        lowered = file_name.lower()
        return any(keyword in lowered for keyword in self.TRAILER_KEYWORDS)

    def _score_video(self, file_item: TaskFile) -> tuple[int, int, int]:
        penalty = -1 if self._contains_trailer_keyword(file_item.file_name) else 0
        ext_bonus = 2 if (file_item.file_ext or "") in {"mkv", "mp4"} else 0
        return (penalty, ext_bonus, file_item.file_size)

    def select_primary_media(self, db: Session, task: DownloadTask) -> dict[str, str | None]:
        files = list(
            db.scalars(
                select(TaskFile).where(TaskFile.task_id == task.id).order_by(TaskFile.depth.asc(), TaskFile.sort_index.asc())
            ).all()
        )

        videos = [item for item in files if item.file_type == "video" and item.playable]
        subtitles = [item for item in files if item.file_type == "subtitle"]
        images = [item for item in files if item.file_type == "image"]

        for file_item in videos:
            file_item.selected_as_main = False

        if not videos:
            return {
                "primary_video_name": None,
                "default_subtitle_name": None,
                "poster_name": images[0].file_name if images else None,
            }

        primary_video = sorted(videos, key=self._score_video, reverse=True)[0]
        primary_video.selected_as_main = True

        normalized_primary_stem = self._normalized_stem(primary_video.file_name)

        default_subtitle: TaskFile | None = None
        for subtitle in subtitles:
            subtitle.related_video_id = None
            normalized_subtitle_stem = self._normalized_stem(subtitle.file_name)
            if normalized_primary_stem and normalized_primary_stem in normalized_subtitle_stem:
                default_subtitle = subtitle
                break
        if default_subtitle is None and subtitles:
            default_subtitle = subtitles[0]
        if default_subtitle is not None:
            default_subtitle.related_video_id = primary_video.id

        poster_file: TaskFile | None = None
        for image in images:
            image.related_video_id = None
            lowered = image.file_name.lower()
            if any(keyword in lowered for keyword in self.POSTER_KEYWORDS):
                poster_file = image
                break
        if poster_file is None and images:
            poster_file = images[0]
        if poster_file is not None:
            poster_file.related_video_id = primary_video.id

        db.flush()
        return {
            "primary_video_name": primary_video.file_name,
            "default_subtitle_name": default_subtitle.file_name if default_subtitle else None,
            "poster_name": poster_file.file_name if poster_file else None,
        }