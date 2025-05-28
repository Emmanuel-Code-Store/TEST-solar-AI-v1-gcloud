from fastapi import APIRouter, File, UploadFile, HTTPException, Depends, Request
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from typing import List, Dict
from sqlalchemy.orm import Session
from database.session import get_db
from database.models import HistoricalAnalysis
from services.classification import classify_image, get_classification_data
from services.auth import get_current_user_from_cookie
from utils.model_loader import get_model
from config.settings import settings
import time
import logging
from pathlib import Path
from datetime import datetime

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/analysis", tags=["analysis"])
templates = Jinja2Templates(directory="templates")

class ClassificationData(BaseModel):
    class_probabilities: List[float]
    class_names: List[str]

class ClassificationResponse(BaseModel):
    predicted_class: str
    confidence: float
    time_elapsed: int
    classificationData: ClassificationData  

class HistoricalRecord(BaseModel):
    id: int
    user_id: int
    date: datetime
    image_name: str
    predicted_class: str
    confidence: float
    time_elapsed: int

async def emit_classification_result(result):
    from main import sio
    await sio.emit("classification_result", {"result": result["predicted_class"]})

@router.post("/classify", response_model=ClassificationResponse)
async def classify_upload(
    file: UploadFile = File(...),
    user=Depends(get_current_user_from_cookie),
    db: Session = Depends(get_db),
    model=Depends(get_model)
):
    try:
        logger.debug(f"Received file: {file.filename}, size: {file.size}, content_type: {file.content_type}")
        start_time = time.time()
        image_bytes = await file.read()

        # Validation checks
        if not image_bytes:
            logger.error("No image data provided")
            raise HTTPException(status_code=400, detail="No image data provided")
        if not file.filename.lower().endswith(('.png', '.jpg', '.jpeg')):
            logger.error(f"Invalid image format: {file.filename}")
            raise HTTPException(status_code=400, detail="Invalid image format")
        if file.size == 0 or file.size > 5 * 1024 * 1024:
            logger.error(f"Invalid file size: {file.size}")
            raise HTTPException(status_code=400, detail="Invalid file size")
        if file.content_type not in ["image/png", "image/jpeg", "image/jpg"]:
            logger.error(f"Invalid content type: {file.content_type}")
            raise HTTPException(status_code=400, detail="Invalid image content type.")

        logger.debug("Starting image classification")
        predicted_class, confidence, raw_scores = classify_image(image_bytes, model)
        classification_data = get_classification_data(raw_scores)
        time_elapsed = int((time.time() - start_time) * 1000)
        logger.debug(f"Classification complete: {predicted_class}, confidence: {confidence}, time: {time_elapsed}ms")

        logger.debug(f"Saving to HistoricalAnalysis for user_id: {user.id}")
        history = HistoricalAnalysis(
            user_id=user.id,
            image_name=file.filename,
            predicted_class=predicted_class,
            confidence=confidence,
            time_elapsed=time_elapsed
        )
        db.add(history)
        db.commit()
        logger.debug("Database entry saved")

        response = {
            "predicted_class": predicted_class,
            "confidence": confidence,
            "time_elapsed": time_elapsed,
            "classificationData": classification_data
        }

        await emit_classification_result(response)

        return response
    except Exception as e:
        logger.error(f"Classification error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.post("/webcam-classify", response_model=ClassificationResponse)
async def classify_image_endpoint(
    file: UploadFile = File(...),
    user=Depends(get_current_user_from_cookie),
    db: Session = Depends(get_db),
    model=Depends(get_model)
):
    try:
        image_bytes = await file.read()
        start_time = time.time()

        # Validation checks
        if not image_bytes:
            raise HTTPException(status_code=400, detail="No image data provided")
        if not file.filename.lower().endswith(('.png', '.jpg', '.jpeg')):
            raise HTTPException(status_code=400, detail="Invalid image format. Only PNG, JPG, and JPEG are allowed.")
        if file.content_type not in ["image/png", "image/jpeg", "image/jpg"]:
            raise HTTPException(status_code=400, detail="Invalid image content type.")

        predicted_class, confidence, raw_scores = classify_image(image_bytes, model)
        classification_data = get_classification_data(raw_scores)
        time_elapsed = int((time.time() - start_time) * 1000)

        # Save to database
        history = HistoricalAnalysis(
            user_id=user.id,
            image_name=file.filename,
            predicted_class=predicted_class,
            confidence=confidence,
            time_elapsed=time_elapsed
        )
        db.add(history)
        db.commit()

        response = {
            "predicted_class": predicted_class,
            "confidence": confidence,
            "time_elapsed": time_elapsed,
            "classificationData": classification_data
        }

        await emit_classification_result(response)

        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.get("/history", response_model=List[HistoricalRecord])
async def get_history(db: Session = Depends(get_db), user=Depends(get_current_user_from_cookie)):
    history = db.query(HistoricalAnalysis).filter(HistoricalAnalysis.user_id == user.id).all()
    return [HistoricalRecord(**record.__dict__) for record in history]

@router.get("/analyse", response_class=HTMLResponse)
async def analyse_page(request: Request, db: Session = Depends(get_db), user=Depends(get_current_user_from_cookie)):
    history_data = db.query(HistoricalAnalysis).filter(HistoricalAnalysis.user_id == user.id).order_by(HistoricalAnalysis.date.desc()).limit(10).all()
    historical_records = [HistoricalRecord(**record.__dict__) for record in history_data]
    return templates.TemplateResponse("analyse.html", {"request": request, "history": historical_records})

@router.get("/", response_class=FileResponse)
async def home():
    file_path = Path(__file__).parent.parent / "static" / "index.html"
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Home page not found")
    return FileResponse(file_path)

@router.get("/about", response_class=FileResponse)
async def about():
    file_path = Path(__file__).parent.parent / "static" / "about.html"
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="About page not found")
    return FileResponse(file_path)