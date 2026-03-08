from pydantic import BaseModel, Field


class AssetItemResponse(BaseModel):
    id: str
    task_id: str = Field(alias="taskId")
    asset_type: str = Field(alias="assetType")
    title: str
    output_format: str | None = Field(alias="outputFormat", default=None)
    resolution: str | None = None
    duration_seconds: int | None = Field(alias="durationSeconds", default=None)
    file_size: int = Field(alias="fileSize")
    is_primary: bool = Field(alias="isPrimary")
    cdn_url: str | None = Field(alias="cdnUrl", default=None)


class PlayInfoResponse(BaseModel):
    asset_id: str = Field(alias="assetId")
    task_id: str = Field(alias="taskId")
    title: str
    video_url: str = Field(alias="videoUrl")
    subtitle_url: str | None = Field(alias="subtitleUrl", default=None)
    poster_url: str | None = Field(alias="posterUrl", default=None)
    resolution: str | None = None
    duration_seconds: int | None = Field(alias="durationSeconds", default=None)