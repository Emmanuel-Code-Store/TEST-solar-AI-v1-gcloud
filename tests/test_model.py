"""Tests for AI model service"""
import pytest
import numpy as np
from PIL import Image
import io

from app.services.ai_model import get_classification_data


def test_classification_data_generation():
    """Test classification data formatting"""
    raw_scores = np.array([0.1, 0.2, 0.3, 0.15, 0.1, 0.05, 0.1])
    result = get_classification_data(raw_scores)
    
    assert "class_probabilities" in result
    assert "class_names" in result
    assert len(result["class_probabilities"]) == 7
    assert len(result["class_names"]) == 7


def test_create_test_image():
    """Test creating a test image"""
    image = Image.new('RGB', (224, 224), color='red')
    image_bytes = io.BytesIO()
    image.save(image_bytes, format='JPEG')
    image_bytes.seek(0)
    
    assert image_bytes.getvalue() is not None
