from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
from database.models import HistoricalAnalysis
from database.session import get_db
from services.auth import get_current_user_from_cookie

router = APIRouter(prefix="/user", tags=["user"])

class HistoricalRecord(BaseModel):
    id: int
    user_id: int
    date: datetime
    image_name: str
    predicted_class: str
    confidence: float
    time_elapsed: int

@router.get("/analyse-history", response_class=JSONResponse)
async def user_history(user=Depends(get_current_user_from_cookie), db: Session = Depends(get_db)):
    try:
        history = db.query(HistoricalAnalysis).filter(HistoricalAnalysis.user_id == user.id).all()
        return {"history": [HistoricalRecord(**record.__dict__) for record in history]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch user history: {str(e)}")