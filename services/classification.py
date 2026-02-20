import numpy as np
from PIL import Image
import io
import logging
from tensorflow.keras.preprocessing.image import img_to_array
from typing import Tuple, List, Dict

logger = logging.getLogger(__name__)

def classify_image(image_bytes: bytes, model) -> Tuple[str, float, np.ndarray]:
    try:
        logger.debug("Loading and preprocessing image")
        image = Image.open(io.BytesIO(image_bytes)).convert('RGB')
        image = image.resize((224, 224))  # Adjust to your model's input size
        image_array = img_to_array(image) / 255.0
        image_array = np.expand_dims(image_array, axis=0)

        logger.debug("Performing model inference")
        predictions = model.predict(image_array)[0]
        predicted_class_idx = np.argmax(predictions)
        confidence = float(predictions[predicted_class_idx])

        class_names = ["Bird-drop", "Clean", "Dusty", "Electrical-Damage", "Physical-Damage", "Snow-Covered", "Dirty"]
        predicted_class = class_names[predicted_class_idx]

        return predicted_class, confidence, predictions
    except Exception as e:
        logger.error(f"Error in classify_image: {str(e)}", exc_info=True)
        raise

def get_classification_data(raw_scores: np.ndarray) -> Dict[str, List]:
    try:
        logger.debug("Generating classification data")
        class_names = ["Bird-drop", "Clean", "Dusty", "Electrical-Damage", "Physical-Damage", "Snow-Covered", "Dirty"]
        probabilities = [float(score) for score in raw_scores.tolist()]
        
        if len(probabilities) != len(class_names):
            logger.error(f"Mismatch between probabilities ({len(probabilities)}) and class names ({len(class_names)})")
            raise ValueError("Number of probabilities does not match number of class names")

        return {
            "class_probabilities": probabilities,
            "class_names": class_names
        }
    except Exception as e:
        logger.error(f"Error in get_classification_data: {str(e)}", exc_info=True)
        raise