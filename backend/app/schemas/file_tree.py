from pydantic import BaseModel, Field


class TaskFileNodeResponse(BaseModel):
    id: str
    name: str
    type: str
    path: str
    size: int
    playable: bool
    selected_as_main: bool = Field(alias="selectedAsMain")
    is_dir: bool = Field(alias="isDir")
    children: list["TaskFileNodeResponse"]


TaskFileNodeResponse.model_rebuild()


class TaskFileTreeResponse(BaseModel):
    task_id: str = Field(alias="taskId")
    file_tree: list[TaskFileNodeResponse] = Field(alias="fileTree")