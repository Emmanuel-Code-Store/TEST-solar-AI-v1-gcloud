import os
import gdown
import logging
from tensorflow.keras.models import load_model
from fastapi import HTTPException

logger = logging.getLogger(__name__)
MODEL_PATH = "model/DEV-solar_panel_model-v2.h5"
_model = None

def download_model_from_drive(file_id: str, dest_path: str, retries: int = 3):
    try:
        url = f"https://drive.google.com/uc?id={file_id}&export=download"
        os.makedirs(os.path.dirname(dest_path), exist_ok=True)
        for attempt in range(retries):
            logger.info(f"Attempt {attempt + 1}/{retries}: Downloading model from {url} to {dest_path}")
            gdown.download(url, dest_path, quiet=False)
            if os.path.exists(dest_path) and os.path.getsize(dest_path) > 1_000_000:
                logger.info(f"Model downloaded successfully: {dest_path}, size: {os.path.getsize(dest_path)} bytes")
                return
            logger.warning(f"Download attempt {attempt + 1} failed or file too small")
            if os.path.exists(dest_path):
                os.remove(dest_path)
        raise ValueError(f"Failed to download model after {retries} attempts")
    except Exception as e:
        logger.error(f"Model download failed: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Model download failed: {str(e)}")

def load_model_from_path(model_path=MODEL_PATH):
    global _model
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
    if _model is None:
        logger.error("Model not loaded")
        raise HTTPException(status_code=500, detail="Model not loaded")
    return _model