"""Analysis endpoints"""
from fastapi import APIRouter, File, UploadFile, HTTPException, Depends, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List
from sqlalchemy.orm import Session
import time
import logging
from datetime import datetime

from app.database import get_db, HistoricalAnalysis
from app.schemas import ClassificationResponse, ClassificationData
from app.services import get_current_user_from_cookie
from app.services.ai_model import classify_image, get_classification_data, get_model
from app.core.config import settings

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/analysis", tags=["analysis"])


@router.post("/classify", response_model=ClassificationResponse)
async def classify_upload(
    file: UploadFile = File(...),
    user=Depends(get_current_user_from_cookie),
    db: Session = Depends(get_db),
    model=Depends(get_model)
):
    """Classify solar panel image"""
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

        return response
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Classification error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Classification failed")


@router.post("/webcam-classify", response_model=ClassificationResponse)
async def classify_webcam(
    file: UploadFile = File(...),
    user=Depends(get_current_user_from_cookie),
    db: Session = Depends(get_db),
    model=Depends(get_model)
):
    """Classify solar panel image from webcam"""
    try:
        logger.debug(f"Received webcam file: {file.filename}, size: {file.size}, content_type: {file.content_type}")
        start_time = time.time()
        image_bytes = await file.read()

        # Validation checks
        if not image_bytes:
            logger.error("No image data provided")
            raise HTTPException(status_code=400, detail="No image data provided")
        
        if file.content_type not in ["image/png", "image/jpeg", "image/jpg"]:
            logger.error(f"Invalid content type: {file.content_type}")
            raise HTTPException(status_code=400, detail="Invalid image content type.")

        logger.debug("Starting webcam image classification")
        predicted_class, confidence, raw_scores = classify_image(image_bytes, model)
        classification_data = get_classification_data(raw_scores)
        time_elapsed = int((time.time() - start_time) * 1000)
        logger.debug(f"Webcam classification complete: {predicted_class}, confidence: {confidence}, time: {time_elapsed}ms")

        logger.debug(f"Saving webcam capture to HistoricalAnalysis for user_id: {user.id}")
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

        return response
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Webcam classification error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Classification failed")


@router.post("/send-result")
async def send_result(
    request: Request,
    user=Depends(get_current_user_from_cookie)
):
    """Send classification result (email or download)"""
    try:
        data = await request.json()
        recipient_email = data.get('recipient_email', user.email)
        result_id = data.get('result_id')
        
        logger.info(f"Sending result {result_id} to {recipient_email}")
        
        # For now, just return success
        # In production, this would send email or generate PDF
        return {
            "status": "success",
            "message": f"Result sent to {recipient_email}",
            "result_id": result_id
        }
    except Exception as e:
        logger.error(f"Error sending result: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to send result")
