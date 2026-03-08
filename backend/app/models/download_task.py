from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import DateTime, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class DownloadTask(Base):
    __tablename__ = "download_tasks"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    magnet_url: Mapped[str] = mapped_column(Text, nullable=False)
    torrent_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)
    task_name: Mapped[str] = mapped_column(String(255), default="未命名任务")
    status: Mapped[str] = mapped_column(String(32), default="pending")
    current_stage: Mapped[str] = mapped_column(String(32), default="等待开始")
    download_progress: Mapped[float] = mapped_column(Numeric(5, 2), default=0)
    upload_progress: Mapped[float] = mapped_column(Numeric(5, 2), default=0)
    total_size: Mapped[int] = mapped_column(default=0)
    downloaded_size: Mapped[int] = mapped_column(default=0)
    download_speed: Mapped[int] = mapped_column(default=0)
    source_dir: Mapped[str | None] = mapped_column(Text, nullable=True)
    output_dir: Mapped[str | None] = mapped_column(Text, nullable=True)
    error_stage: Mapped[str | None] = mapped_column(String(32), nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    files: Mapped[list["TaskFile"]] = relationship(back_populates="task", cascade="all, delete-orphan")
    assets: Mapped[list["MediaAsset"]] = relationship(back_populates="task", cascade="all, delete-orphan")
    logs: Mapped[list["TaskLog"]] = relationship(back_populates="task", cascade="all, delete-orphan")


from app.models.media_asset import MediaAsset
from app.models.task_file import TaskFile
from app.models.task_log import TaskLog