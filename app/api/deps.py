"""API dependencies"""
import logging
from fastapi import HTTPException

from app.services.ai_model import get_model

logger = logging.getLogger(__name__)


def get_ai_model():
    """Dependency for getting the AI model instance"""
    return get_ai_model()
