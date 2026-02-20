"""AI Model service - THE BRAIN"""
import os
import gdown
import logging
from tensorflow.keras.models import load_model
from fastapi import HTTPException
import numpy as np
from PIL import Image
import io
from typing import Tuple, List, Dict
from tensorflow.keras.preprocessing.image import img_to_array

from app.core.config import settings

logger = logging.getLogger(__name__)
_model = None


def download_model_from_drive(file_id: str, dest_path: str, retries: int = 3):
    """Download ML model from Google Drive"""
    try:
        url = f"https://drive.google.com/uc?id={file_id}&export=download"
        os.makedirs(os.path.dirname(dest_path), exist_ok=True)
        
        for attempt in range(retries):
            logger.info(f"Attempt {attempt + 1}/{retries}: Downloading model from {url} to {dest_path}")
            try:
                gdown.download(url, dest_path, quiet=False)
            except Exception as download_error:
                logger.warning(f"Download error on attempt {attempt + 1}: {str(download_error)}")
                if os.path.exists(dest_path):
                    os.remove(dest_path)
                continue
            
            # Check if file exists and is valid
            if os.path.exists(dest_path):
                file_size = os.path.getsize(dest_path)
                if file_size > 1_000_000:
                    logger.info(f"Model downloaded successfully: {dest_path}, size: {file_size} bytes")
                    return
                else:
                    logger.warning(f"Download attempt {attempt + 1} resulted in file too small: {file_size} bytes")
                    os.remove(dest_path)
            else:
                logger.warning(f"Download attempt {attempt + 1} failed - file does not exist")
        
        raise ValueError(f"Failed to download model after {retries} attempts")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Model download failed: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Model download failed: {str(e)}")


def load_model_from_path(model_path: str = None):
    """Load keras model from disk"""
    global _model
    model_path = model_path or settings.MODEL_PATH
    
    if _model is not None:
        logger.info("Returning cached model")
        return _model
    
    if not os.path.exists(model_path):
        logger.error(f"Model file not found at {model_path}")
        raise HTTPException(status_code=500, detail=f"Model file not found at {model_path}")
    
    try:
        _model = load_model(model_path, compile=False)
        logger.info(f"Model loaded successfully from {model_path}")
        return _model
    except Exception as e:
        logger.error(f"Failed to load model from {model_path}: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to load model: {str(e)}")


def get_model():
    """Get cached model instance"""
    if _model is None:
        logger.error("Model not loaded")
        raise HTTPException(status_code=500, detail="Model not loaded")
    return _model


def classify_image(image_bytes: bytes, model) -> Tuple[str, float, np.ndarray]:
    """Classify solar panel image using the ML model"""
    try:
        logger.debug("Loading and preprocessing image")
        image = Image.open(io.BytesIO(image_bytes)).convert('RGB')
        image = image.resize((settings.MODEL_INPUT_SIZE, settings.MODEL_INPUT_SIZE))
        image_array = img_to_array(image) / 255.0
        image_array = np.expand_dims(image_array, axis=0)

        logger.debug("Performing model inference")
        predictions = model.predict(image_array)[0]
        predicted_class_idx = np.argmax(predictions)
        confidence = float(predictions[predicted_class_idx])
        predicted_class = settings.CLASS_NAMES[predicted_class_idx]

        return predicted_class, confidence, predictions
    except Exception as e:
        logger.error(f"Error in classify_image: {str(e)}", exc_info=True)
        raise


def get_classification_data(raw_scores: np.ndarray) -> Dict[str, List]:
    """Format raw model scores into classification data"""
    try:
        logger.debug("Generating classification data")
        probabilities = [float(score) for score in raw_scores.tolist()]
        
        if len(probabilities) != len(settings.CLASS_NAMES):
            logger.error(f"Mismatch between probabilities ({len(probabilities)}) and class names ({len(settings.CLASS_NAMES)})")
            raise ValueError("Number of probabilities does not match number of class names")

        return {
            "class_probabilities": probabilities,
            "class_names": settings.CLASS_NAMES
        }
    except Exception as e:
        logger.error(f"Error in get_classification_data: {str(e)}", exc_info=True)
        raise
