from pydantic import BaseModel, Field


class ProgressMessage(BaseModel):
    task_id: str = Field(alias="taskId")
    status: str
    current_stage: str = Field(alias="currentStage")
    download_progress: float = Field(alias="downloadProgress")
    upload_progress: float = Field(alias="uploadProgress")
    download_speed: int = Field(alias="downloadSpeed")
    message: str