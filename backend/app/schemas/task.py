from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class TaskCreateRequest(BaseModel):
    magnet_url: str = Field(alias="magnetUrl", min_length=10)
    task_name: str | None = Field(alias="taskName", default=None, max_length=255)


class TaskLogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    stage: str
    level: str
    message: str
    created_at: datetime


class TaskListItemResponse(BaseModel):
    id: str
    task_name: str = Field(alias="taskName")
    status: str
    current_stage: str = Field(alias="currentStage")
    file_count: int = Field(alias="fileCount")
    download_progress: float = Field(alias="downloadProgress")
    upload_progress: float = Field(alias="uploadProgress")
    error_stage: str | None = Field(alias="errorStage", default=None)
    error_message: str | None = Field(alias="errorMessage", default=None)
    updated_at: datetime = Field(alias="updatedAt")
    primary_asset_id: str | None = Field(alias="primaryAssetId", default=None)


class TaskListResponse(BaseModel):
    total: int
    items: list[TaskListItemResponse]


class TaskDetailResponse(BaseModel):
    id: str
    task_name: str = Field(alias="taskName")
    magnet_url: str = Field(alias="magnetUrl")
    status: str
    current_stage: str = Field(alias="currentStage")
    file_count: int = Field(alias="fileCount")
    download_progress: float = Field(alias="downloadProgress")
    upload_progress: float = Field(alias="uploadProgress")
    total_size: int = Field(alias="totalSize")
    downloaded_size: int = Field(alias="downloadedSize")
    download_speed: int = Field(alias="downloadSpeed")
    error_stage: str | None = Field(alias="errorStage", default=None)
    error_message: str | None = Field(alias="errorMessage", default=None)
    primary_video_name: str | None = Field(alias="primaryVideoName", default=None)
    default_subtitle_name: str | None = Field(alias="defaultSubtitleName", default=None)
    poster_name: str | None = Field(alias="posterName", default=None)
    primary_asset_id: str | None = Field(alias="primaryAssetId", default=None)
    created_at: datetime = Field(alias="createdAt")
    updated_at: datetime = Field(alias="updatedAt")
    logs: list[TaskLogResponse]