"""User endpoints"""
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
import logging

from app.database import get_db, HistoricalAnalysis
from app.schemas import HistoricalRecord, HistoryResponse
from app.services import get_current_user_from_cookie

router = APIRouter(prefix="/user", tags=["user"])
logger = logging.getLogger(__name__)


@router.get("/analyse-history", response_model=HistoryResponse)
async def user_history(user=Depends(get_current_user_from_cookie), db: Session = Depends(get_db)):
    """Get user's analysis history"""
    try:
        history = db.query(HistoricalAnalysis).filter(HistoricalAnalysis.user_id == user.id).all()
        records = [HistoricalRecord(**record.__dict__) for record in history]
        return HistoryResponse(history=records)
    except Exception as e:
        logger.error(f"Failed to fetch user history: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to fetch user history: {str(e)}")
