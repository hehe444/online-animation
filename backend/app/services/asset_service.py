from pathlib import Path

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models.media_asset import MediaAsset
from app.models.task_file import TaskFile
from app.schemas.asset import AssetItemResponse, PlayInfoResponse


class AssetService:
    def replace_task_assets(self, db: Session, task_id: str, asset_payloads: list[dict]) -> list[MediaAsset]:
        db.execute(delete(MediaAsset).where(MediaAsset.task_id == task_id))
        db.flush()

        created_assets: list[MediaAsset] = []
        primary_video_asset: MediaAsset | None = None

        for payload in asset_payloads:
            asset = MediaAsset(
                task_id=task_id,
                source_file_id=payload.get("source_file_id"),
                asset_type=payload["asset_type"],
                title=payload["title"],
                source_file_path=payload.get("source_file_path"),
                output_file_path=payload.get("output_file_path"),
                output_format=payload.get("output_format"),
                duration_seconds=payload.get("duration_seconds"),
                resolution=payload.get("resolution"),
                file_size=payload.get("file_size", 0),
                is_primary=payload.get("is_primary", False),
            )
            db.add(asset)
            db.flush()
            if asset.asset_type == "video" and asset.is_primary:
                primary_video_asset = asset
            created_assets.append(asset)

        if primary_video_asset:
            for asset, payload in zip(created_assets, asset_payloads, strict=False):
                if payload.get("link_to_primary") and asset.id != primary_video_asset.id:
                    asset.linked_video_asset_id = primary_video_asset.id
            db.flush()

        return created_assets

    def list_task_assets(self, db: Session, task_id: str) -> list[AssetItemResponse]:
        assets = db.scalars(select(MediaAsset).where(MediaAsset.task_id == task_id).order_by(MediaAsset.is_primary.desc(), MediaAsset.created_at.asc())).all()
        return [
            AssetItemResponse(
                id=asset.id,
                taskId=asset.task_id,
                assetType=asset.asset_type,
                title=asset.title,
                outputFormat=asset.output_format,
                resolution=asset.resolution,
                durationSeconds=asset.duration_seconds,
                fileSize=asset.file_size,
                isPrimary=asset.is_primary,
                cdnUrl=asset.cdn_url,
            )
            for asset in assets
        ]

    def get_selected_files(self, db: Session, task_id: str) -> tuple[TaskFile | None, TaskFile | None, TaskFile | None]:
        files = list(db.scalars(select(TaskFile).where(TaskFile.task_id == task_id)).all())
        primary_file = next((item for item in files if item.selected_as_main), None)
        subtitle_file = next(
            (
                item
                for item in files
                if item.file_type == "subtitle" and item.related_video_id == (primary_file.id if primary_file else None)
            ),
            None,
        )
        poster_file = next(
            (
                item
                for item in files
                if item.file_type == "image" and item.related_video_id == (primary_file.id if primary_file else None)
            ),
            next((item for item in files if item.file_type == "image"), None),
        )
        return primary_file, subtitle_file, poster_file

    def build_task_file_path(self, task_source_dir: str | None, file_record: TaskFile | None) -> str | None:
        if not task_source_dir or file_record is None:
            return None
        source_path = Path(task_source_dir)
        if source_path.is_file():
            if not file_record.file_path or file_record.file_path in {source_path.name, str(source_path.name)}:
                return str(source_path.resolve())
            return str((source_path.parent / file_record.file_path).resolve())
        return str((source_path / file_record.file_path).resolve())

    def get_play_info(self, db: Session, asset_id: str) -> PlayInfoResponse | None:
        asset = db.get(MediaAsset, asset_id)
        if asset is None:
            return None

        subtitle_asset = db.scalars(
            select(MediaAsset).where(
                MediaAsset.task_id == asset.task_id,
                MediaAsset.asset_type == "subtitle",
                MediaAsset.linked_video_asset_id == asset.id,
            )
        ).first()
        poster_asset = db.scalars(
            select(MediaAsset).where(
                MediaAsset.task_id == asset.task_id,
                MediaAsset.asset_type == "poster",
            )
        ).first()
        video_url = asset.cdn_url or ""
        return PlayInfoResponse(
            assetId=asset.id,
            taskId=asset.task_id,
            title=asset.title,
            videoUrl=video_url,
            subtitleUrl=subtitle_asset.cdn_url if subtitle_asset else None,
            posterUrl=poster_asset.cdn_url if poster_asset else None,
            resolution=asset.resolution,
            durationSeconds=asset.duration_seconds,
        )