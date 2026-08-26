import json
import logging
from pathlib import Path
from typing import Dict, Any, List
import numpy as np
from sentence_transformers import SentenceTransformer

logger = logging.getLogger(__name__)

# Resolve path to backend/data/lsr_knowledge_base.json
CURRENT_FILE = Path(__file__).resolve()
APP_DIR = CURRENT_FILE.parent.parent            # backend/app
BACKEND_DIR = APP_DIR.parent                    # backend
DATA_FILE = BACKEND_DIR / "data" / "lsr_knowledge_base.json"

if not DATA_FILE.is_file():
    raise FileNotFoundError(f"LSR Knowledge Base file not found at: {DATA_FILE}")

# Load knowledge base once at module load time
with open(DATA_FILE, "r", encoding="utf-8") as f:
    _KNOWLEDGE_BASE: List[Dict[str, str]] = json.load(f)

_VALID_LSR_NAMES = {rule["name"] for rule in _KNOWLEDGE_BASE}

# Load SentenceTransformer embedding model once at module load time
# Selected Model: 'all-MiniLM-L6-v2' (Fast, 384-d semantic embeddings optimized for similarity search)
_MODEL_NAME = "all-MiniLM-L6-v2"
logger.info(f"Loading SentenceTransformer embedding model '{_MODEL_NAME}'...")
_embedding_model = SentenceTransformer(_MODEL_NAME)

# Pre-compute normalized embeddings for all 9 official Life-Saving Rules
_LSR_TEXTS = [
    f"Life-Saving Rule: {rule['name']}. Mandatory safety requirements: {rule['description']}"
    for rule in _KNOWLEDGE_BASE
]
_LSR_EMBEDDINGS = _embedding_model.encode(
    _LSR_TEXTS,
    normalize_embeddings=True
)

# Confidence threshold below which mapping returns "Not specified"
CONFIDENCE_THRESHOLD = 0.30


def map_to_lsr(safety_information: Dict[str, Any]) -> Dict[str, Any]:
    """
    Map extracted safety information to the official IOGP Life-Saving Rule using semantic embeddings.

    Args:
        safety_information (dict): Structured safety information containing keys like:
                                    activity, location, hazard, exposure, barrier, barrier_failure, root_cause.

    Returns:
        dict: {
            "life_saving_rule": str (Exact official name or "Not specified"),
            "mapping_confidence": float (0.00 to 1.00)
        }
    """
    if not isinstance(safety_information, dict):
        raise ValueError("Input safety_information must be a dictionary.")

    # Prioritize critical safety fields (hazard, barrier, activity, exposure) for embedding
    meaningful_tokens = []
    field_priority = ["hazard", "barrier_failure", "barrier", "activity", "exposure", "location", "root_cause"]
    
    for key in field_priority:
        val = safety_information.get(key)
        if isinstance(val, str) and val.strip() and val.strip().lower() != "not specified":
            meaningful_tokens.append(val.strip())

    query_text = ". ".join(meaningful_tokens)

    # If no meaningful safety details exist in the report, return Not specified
    if not query_text.strip():
        return {
            "life_saving_rule": "Not specified",
            "mapping_confidence": 0.0
        }

    # Generate normalized embedding vector for input query text
    query_embedding = _embedding_model.encode(
        [query_text],
        normalize_embeddings=True
    )[0]

    # Calculate cosine similarity scores against pre-computed LSR vectors
    similarities = np.dot(_LSR_EMBEDDINGS, query_embedding)

    best_index = int(np.argmax(similarities))
    best_score = float(similarities[best_index])
    matched_rule_name = _KNOWLEDGE_BASE[best_index]["name"]

    # Enforce threshold and valid knowledge base rule name verification
    if best_score < CONFIDENCE_THRESHOLD or matched_rule_name not in _VALID_LSR_NAMES:
        return {
            "life_saving_rule": "Not specified",
            "mapping_confidence": round(best_score, 4) if best_score > 0 else 0.0
        }

    return {
        "life_saving_rule": matched_rule_name,
        "mapping_confidence": round(best_score, 4)
    }
