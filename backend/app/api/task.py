from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.asset import AssetItemResponse
from app.schemas.file_tree import TaskFileTreeResponse
from app.schemas.task import TaskCreateRequest, TaskDetailResponse, TaskListItemResponse, TaskListResponse
from app.services.asset_service import AssetService
from app.services.file_tree_service import FileTreeService
from app.services.task_service import TaskService
from app.workers.download_worker import DownloadWorker
from app.workers.process_worker import ProcessWorker
from app.workers.upload_worker import UploadWorker

router = APIRouter(prefix="/tasks", tags=["tasks"])

task_service = TaskService()
file_tree_service = FileTreeService()
asset_service = AssetService()
download_worker = DownloadWorker()
process_worker = ProcessWorker()
upload_worker = UploadWorker()


@router.post("", response_model=TaskListItemResponse, status_code=status.HTTP_201_CREATED)
async def create_task(
    payload: TaskCreateRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
) -> TaskListItemResponse:
    task = task_service.create_task(db, payload.magnet_url, payload.task_name)
    background_tasks.add_task(download_worker.run_task, task.id, payload.magnet_url)
    return TaskListItemResponse(
        id=task.id,
        taskName=task.task_name,
        status=task.status,
        currentStage="提交下载任务中",
        fileCount=len(task.files),
        downloadProgress=float(task.download_progress or 0),
        uploadProgress=float(task.upload_progress or 0),
        errorStage=task.error_stage,
        errorMessage=task.error_message,
        updatedAt=task.updated_at,
        primaryAssetId=None,
    )


@router.get("", response_model=TaskListResponse)
async def get_tasks(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, alias="pageSize", ge=1, le=100),
    status: str | None = Query(default=None),
    keyword: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> TaskListResponse:
    total, tasks = task_service.list_tasks(db, page, page_size, status, keyword)
    items = [
        TaskListItemResponse(
            id=task.id,
            taskName=task.task_name,
            status=task.status,
            currentStage=task.current_stage,
            fileCount=len(task.files),
            downloadProgress=float(task.download_progress or 0),
            uploadProgress=float(task.upload_progress or 0),
            errorStage=task.error_stage,
            errorMessage=task.error_message,
            updatedAt=task.updated_at,
            primaryAssetId=next((asset.id for asset in task.assets if asset.asset_type == "video" and asset.is_primary), None),
        )
        for task in tasks
    ]
    return TaskListResponse(total=total, items=items)


@router.get("/{task_id}", response_model=TaskDetailResponse)
async def get_task_detail(task_id: str, db: Session = Depends(get_db)) -> TaskDetailResponse:
    task = task_service.get_task(db, task_id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

    primary_file = next((item for item in task.files if item.selected_as_main), None)
    subtitle_file = next((item for item in task.files if item.file_type == "subtitle" and item.related_video_id == (primary_file.id if primary_file else None)), None)
    poster_file = next((item for item in task.files if item.file_type == "image"), None)
    primary_asset = next((item for item in task.assets if item.asset_type == "video" and item.is_primary), None)

    return TaskDetailResponse(
        id=task.id,
        taskName=task.task_name,
        magnetUrl=task.magnet_url,
        status=task.status,
        currentStage=task.current_stage,
        fileCount=len(task.files),
        downloadProgress=float(task.download_progress or 0),
        uploadProgress=float(task.upload_progress or 0),
        totalSize=task.total_size,
        downloadedSize=task.downloaded_size,
        downloadSpeed=task.download_speed,
        errorStage=task.error_stage,
        errorMessage=task.error_message,
        primaryVideoName=primary_file.file_name if primary_file else None,
        defaultSubtitleName=subtitle_file.file_name if subtitle_file else None,
        posterName=poster_file.file_name if poster_file else None,
        primaryAssetId=primary_asset.id if primary_asset else None,
        createdAt=task.created_at,
        updatedAt=task.updated_at,
        logs=task.logs,
    )


@router.get("/{task_id}/files", response_model=TaskFileTreeResponse)
async def get_task_files(task_id: str, db: Session = Depends(get_db)) -> TaskFileTreeResponse:
    task = task_service.get_task(db, task_id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

    files = task_service.list_task_files(db, task_id)
    return TaskFileTreeResponse(taskId=task_id, fileTree=file_tree_service.build_tree(files))


@router.get("/{task_id}/assets", response_model=list[AssetItemResponse])
async def get_task_assets(task_id: str, db: Session = Depends(get_db)) -> list[AssetItemResponse]:
    task = task_service.get_task(db, task_id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return asset_service.list_task_assets(db, task_id)


@router.post("/{task_id}/retry", response_model=TaskListItemResponse)
async def retry_task(task_id: str, background_tasks: BackgroundTasks, db: Session = Depends(get_db)) -> TaskListItemResponse:
    task = task_service.get_task(db, task_id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    if task.status != "failed":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only failed tasks can be retried")

    retry_stage = task.error_stage or "downloading"
    task = task_service.prepare_retry(db, task)

    if retry_stage == "uploading":
        background_tasks.add_task(upload_worker.run_task, task.id)
    elif retry_stage == "processing":
        background_tasks.add_task(process_worker.run_task, task.id)
    else:
        background_tasks.add_task(download_worker.run_task, task.id, task.magnet_url)

    return TaskListItemResponse(
        id=task.id,
        taskName=task.task_name,
        status=task.status,
        currentStage=task.current_stage,
        fileCount=len(task.files),
        downloadProgress=float(task.download_progress or 0),
        uploadProgress=float(task.upload_progress or 0),
        errorStage=task.error_stage,
        errorMessage=task.error_message,
        updatedAt=task.updated_at,
        primaryAssetId=next((asset.id for asset in task.assets if asset.asset_type == "video" and asset.is_primary), None),
    )


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: str, db: Session = Depends(get_db)) -> None:
    task = task_service.get_task(db, task_id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    try:
        task_service.delete_task(db, task)
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"删除任务失败: {exc}") from exc


@router.post("/{task_id}/sync-download", response_model=TaskListItemResponse)
def sync_download_status(task_id: str, background_tasks: BackgroundTasks, db: Session = Depends(get_db)) -> TaskListItemResponse:
    task = task_service.get_task(db, task_id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    if not task.torrent_hash:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Task has no torrent hash")
    if task.status in {"processing", "uploading", "ready"}:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only pending, downloading, or download-failed tasks can sync")

    try:
        is_completed = download_worker.sync_task_snapshot(db, task)
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    task = task_service.get_task(db, task_id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

    if is_completed:
        background_tasks.add_task(process_worker.run_task, task.id)

    return TaskListItemResponse(
        id=task.id,
        taskName=task.task_name,
        status=task.status,
        currentStage=task.current_stage,
        fileCount=len(task.files),
        downloadProgress=float(task.download_progress or 0),
        uploadProgress=float(task.upload_progress or 0),
        errorStage=task.error_stage,
        errorMessage=task.error_message,
        updatedAt=task.updated_at,
        primaryAssetId=next((asset.id for asset in task.assets if asset.asset_type == "video" and asset.is_primary), None),
    )