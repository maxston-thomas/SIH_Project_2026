import joblib
from pathlib import Path

# Resolve base backend directory robustly using pathlib
CURRENT_FILE = Path(__file__).resolve()
APP_DIR = CURRENT_FILE.parent.parent           # backend/app
BACKEND_DIR = APP_DIR.parent                   # backend

def _resolve_model_path(filename: str) -> Path:
    """Find model file in backend/model/, backend/models/, or backend/ directory."""
    candidates = [
        BACKEND_DIR / "model" / filename,
        BACKEND_DIR / "models" / filename,
        BACKEND_DIR / filename,
    ]
    for candidate in candidates:
        if candidate.is_file() and candidate.stat().st_size > 0:
            return candidate
    raise FileNotFoundError(
        f"Could not locate '{filename}'. Tried paths: {[str(c) for c in candidates]}"
    )

# Load model and vectorizer once at module import time
_MODEL_PATH = _resolve_model_path("sif_logistic_regression.pkl")
_VECTORIZER_PATH = _resolve_model_path("sif_tfidf_vectorizer.pkl")

_model = joblib.load(_MODEL_PATH)
_vectorizer = joblib.load(_VECTORIZER_PATH)

# Determine index of positive SIF class (class 1)
_classes = list(_model.classes_)
_sif_class_index = _classes.index(1) if 1 in _classes else 1


def predict_sif(text: str) -> dict:
    """
    Predict SIF (Serious Injury and Fatality) potential for a given text description.
    
    Args:
        text (str): The safety report text description.
        
    Returns:
        dict: {
            "sif_prediction": int (0 or 1),
            "sif_probability": float (0.0 to 1.0)
        }
    """
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Input text must be a non-empty string.")

    # Transform text using saved TF-IDF vectorizer (do NOT fit)
    features = _vectorizer.transform([text])

    # Predict class and probabilities using saved Logistic Regression model
    prediction = int(_model.predict(features)[0])
    probabilities = _model.predict_proba(features)[0]
    sif_probability = float(probabilities[_sif_class_index])

    return {
        "sif_prediction": prediction,
        "sif_probability": round(sif_probability, 4)
    }
