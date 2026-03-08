from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.asset import router as asset_router
from app.api.task import router as task_router
from app.api.websocket import router as websocket_router
from app.core.config import settings
from app.core.database import Base, engine
from app.models import DownloadTask, MediaAsset, TaskFile, TaskLog


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(task_router, prefix=settings.api_prefix)
app.include_router(asset_router, prefix=settings.api_prefix)
app.include_router(websocket_router, prefix=settings.api_prefix)


@app.get("/")
async def healthcheck() -> dict[str, str]:
    return {"status": "ok", "app": settings.app_name}