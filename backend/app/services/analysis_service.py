import logging
from typing import Dict, Any

from app.services.ml_service import predict_sif
from app.services.llm_extraction_service import extract_safety_information
from app.services.lsr_mapping_service import map_to_lsr

logger = logging.getLogger(__name__)

# Default fallbacks in case downstream services encounter exceptions
_DEFAULT_EXTRACTION = {
    "activity": "Not specified",
    "location": "Not specified",
    "hazard": "Not specified",
    "exposure": "Not specified",
    "barrier": "Not specified",
    "barrier_failure": "Not specified",
    "root_cause": "Not specified",
}

_DEFAULT_LSR_MAPPING = {
    "life_saving_rule": "Not specified",
    "mapping_confidence": 0.0,
}


def analyze_report(report_text: str) -> Dict[str, Any]:
    """
    Central orchestration pipeline for analyzing safety incident reports.

    Execution Pipeline:
      1. Input Validation & Normalization
      2. SIF ML Classification via predict_sif()
      3. Structured Safety Information Extraction via extract_safety_information()
      4. Semantic LSR Mapping via map_to_lsr()
      5. Result Consolidation

    Args:
        report_text (str): Raw safety report narrative text.

    Returns:
        dict: Consolidated analysis containing SIF prediction, extracted safety entities,
              and mapped Life-Saving Rule with confidence score.
    """
    # Step 1: Input Validation
    if not isinstance(report_text, str) or not report_text.strip():
        raise ValueError("Report text must be a non-empty string.")

    normalized_text = report_text.strip()

    # Step 2: SIF ML Prediction (Predict SIF from trained model exclusively)
    sif_result = predict_sif(normalized_text)

    # Step 3: Structured Information Extraction (With graceful error handling)
    try:
        extraction_result = extract_safety_information(normalized_text)
    except Exception as e:
        logger.error(f"Extraction component error: {e}. Using default fallback.")
        extraction_result = _DEFAULT_EXTRACTION.copy()

    # Step 4: Semantic LSR Mapping (With graceful error handling)
    try:
        lsr_result = map_to_lsr(extraction_result)
    except Exception as e:
        logger.error(f"LSR Mapping component error: {e}. Using default fallback.")
        lsr_result = _DEFAULT_LSR_MAPPING.copy()

    # Step 5: Consolidate Output Object
    return {
        "sif_prediction": sif_result.get("sif_prediction", 0),
        "sif_probability": sif_result.get("sif_probability", 0.0),

        "activity": extraction_result.get("activity", "Not specified"),
        "location": extraction_result.get("location", "Not specified"),
        "hazard": extraction_result.get("hazard", "Not specified"),
        "exposure": extraction_result.get("exposure", "Not specified"),
        "barrier": extraction_result.get("barrier", "Not specified"),
        "barrier_failure": extraction_result.get("barrier_failure", "Not specified"),
        "root_cause": extraction_result.get("root_cause", "Not specified"),

        "life_saving_rule": lsr_result.get("life_saving_rule", "Not specified"),
        "mapping_confidence": lsr_result.get("mapping_confidence", 0.0),
    }
