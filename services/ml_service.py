"""Machine Learning Inference Service for Support Queue and Priority Prediction.

Loads trained scikit-learn models (Word + Char TF-IDF LinearSVC) and provides
live classification with calibrated confidence scores.
"""

from pathlib import Path
import re
import joblib
import numpy as np
from scipy.special import softmax

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MODELS_DIR = PROJECT_ROOT / "models"
QUEUE_MODEL_PATH = MODELS_DIR / "queue_model.pkl"
PRIORITY_MODEL_PATH = MODELS_DIR / "priority_model.pkl"

_queue_model = None
_priority_model = None


def _clean_text(value: str) -> str:
    """Normalize input text matching training data preprocessing."""
    if not value:
        return ""
    val = str(value)
    val = val.replace("\n", " ").replace("\r", " ").replace("\t", " ")
    val = re.sub(r"\s+", " ", val)
    return val.strip()


def get_queue_model():
    """Lazy-load the queue classification pipeline."""
    global _queue_model
    if _queue_model is None:
        if not QUEUE_MODEL_PATH.exists():
            raise FileNotFoundError(f"Queue model not found at {QUEUE_MODEL_PATH}")
        _queue_model = joblib.load(QUEUE_MODEL_PATH)
    return _queue_model


def get_priority_model():
    """Lazy-load the priority prediction pipeline."""
    global _priority_model
    if _priority_model is None:
        if not PRIORITY_MODEL_PATH.exists():
            raise FileNotFoundError(f"Priority model not found at {PRIORITY_MODEL_PATH}")
        _priority_model = joblib.load(PRIORITY_MODEL_PATH)
    return _priority_model


def predict_ticket(subject: str, description: str, tags: str = "") -> dict:
    """Predict queue and priority for a complaint with calibrated confidence scores."""
    cleaned_subject = _clean_text(subject)
    cleaned_desc = _clean_text(description)
    cleaned_tags = _clean_text(tags)

    combined_text = f"{cleaned_subject} {cleaned_desc} {cleaned_tags}".strip()
    if not combined_text:
        combined_text = "General help request"

    # 1. Queue prediction
    queue_model = get_queue_model()
    queue_df = queue_model.decision_function([combined_text])
    if queue_df.ndim == 1:
        queue_probs = softmax([[-queue_df[0], queue_df[0]]], axis=1)[0]
    else:
        queue_probs = softmax(queue_df, axis=1)[0]

    top_queue_idx = int(np.argmax(queue_probs))
    predicted_queue = str(queue_model.classes_[top_queue_idx])
    queue_conf = float(queue_probs[top_queue_idx])

    # 2. Priority prediction
    priority_model = get_priority_model()
    priority_df = priority_model.decision_function([combined_text])
    if priority_df.ndim == 1:
        priority_probs = softmax([[-priority_df[0], priority_df[0]]], axis=1)[0]
    else:
        priority_probs = softmax(priority_df, axis=1)[0]

    top_prio_idx = int(np.argmax(priority_probs))
    raw_priority = str(priority_model.classes_[top_prio_idx]).upper()
    priority_conf = float(priority_probs[top_prio_idx])

    # Priority mapping to standard schema enum: LOW, MEDIUM, HIGH, CRITICAL
    prio_mapping = {
        "LOW": "LOW",
        "MEDIUM": "MEDIUM",
        "HIGH": "HIGH",
        "CRITICAL": "CRITICAL"
    }
    predicted_priority = prio_mapping.get(raw_priority, "MEDIUM")

    return {
        "queue": predicted_queue,
        "queue_confidence": round(queue_conf, 4),
        "priority": predicted_priority,
        "priority_confidence": round(priority_conf, 4),
        "model_type": "CLASSICAL",
        "model_version": "WordChar-TFIDF-LinearSVC-v1.0"
    }


def record_ticket_prediction(cursor, ticket_id: int, prediction: dict):
    """Persist prediction details into ticket_predictions table."""
    cursor.execute(
        """
        INSERT INTO ticket_predictions
        (
            ticket_id,
            model_type,
            queue_prediction,
            priority_prediction,
            queue_confidence,
            priority_confidence,
            model_version
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        """,
        (
            ticket_id,
            prediction.get("model_type", "CLASSICAL"),
            prediction.get("queue"),
            prediction.get("priority"),
            prediction.get("queue_confidence"),
            prediction.get("priority_confidence"),
            prediction.get("model_version", "WordChar-TFIDF-LinearSVC-v1.0")
        )
    )
