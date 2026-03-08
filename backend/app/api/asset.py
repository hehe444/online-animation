from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.asset import PlayInfoResponse
from app.services.asset_service import AssetService

router = APIRouter(prefix="/assets", tags=["assets"])

asset_service = AssetService()


@router.get("/{asset_id}/play", response_model=PlayInfoResponse)
async def get_play_info(asset_id: str, db: Session = Depends(get_db)) -> PlayInfoResponse:
    play_info = asset_service.get_play_info(db, asset_id)
    if play_info is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Asset not found")
    return play_info