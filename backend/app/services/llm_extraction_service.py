import json
import logging
import os
from pathlib import Path
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field
from dotenv import load_dotenv

# Load backend/.env environment variables
BACKEND_DIR = Path(__file__).resolve().parent.parent.parent
ENV_FILE = BACKEND_DIR / ".env"
if ENV_FILE.is_file():
    load_dotenv(ENV_FILE)
else:
    load_dotenv()

logger = logging.getLogger(__name__)


class SafetyExtractionSchema(BaseModel):
    activity: str = Field(default="Not specified", description="Work or activity being performed")
    location: str = Field(default="Not specified", description="Location or area where event occurred")
    hazard: str = Field(default="Not specified", description="Dangerous condition or hazard source")
    exposure: str = Field(default="Not specified", description="How worker/equipment was exposed to hazard")
    barrier: str = Field(default="Not specified", description="Safety barrier or protective control in place")
    barrier_failure: str = Field(default="Not specified", description="How the safety barrier failed or was bypassed")
    root_cause: str = Field(default="Not specified", description="Underlying systemic or procedural root cause")


SYSTEM_PROMPT = """You are an expert industrial safety engineer.
Analyze the following safety incident report text and extract structured safety information into JSON.

EXTRACT EXACTLY THESE 7 FIELDS:
1. activity: What work or task was being performed?
2. location: Where did the incident/observation occur?
3. hazard: What dangerous condition or hazard source existed?
4. exposure: How was the worker or equipment exposed to the hazard?
5. barrier: What safety barrier, PPE, or control mechanism was present or required?
6. barrier_failure: How did the safety barrier fail, break, or get bypassed?
7. root_cause: What underlying systemic or procedural factor caused the situation?

CRITICAL CONSTRAINTS:
- Do NOT invent, assume, or extrapolate facts not present in the text.
- If a field cannot be determined reliably from the report, set its value to "Not specified".
- Do NOT provide any SIF (Serious Injury or Fatality) classifications or predictions.
- Do NOT alter or rewrite the original report text.
- Output MUST be a valid JSON object matching the 7 keys listed above.
"""


def _extract_with_groq(report_text: str, api_key: str) -> Optional[Dict[str, Any]]:
    """Attempt structured extraction using Groq API as the sole LLM provider."""
    try:
        from groq import Groq

        # Initialize Groq client with environment key (Never printed or logged)
        client = Groq(api_key=api_key)

        models_to_try = ["llama-3.3-70b-versatile", "llama-3.1-8b-instant"]
        prompt = f"SAFETY REPORT TEXT:\n\"\"\"{report_text}\"\"\""

        for model in models_to_try:
            try:
                response = client.chat.completions.create(
                    model=model,
                    messages=[
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": prompt}
                    ],
                    response_format={"type": "json_object"},
                    temperature=0.0
                )
                if response.choices and response.choices[0].message.content:
                    raw_json = response.choices[0].message.content
                    validated = SafetyExtractionSchema.model_validate_json(raw_json)
                    return validated.model_dump()
            except Exception as inner_err:
                logger.warning(f"Groq model '{model}' call failed: {inner_err}")
                continue

    except Exception as e:
        logger.warning(f"Groq SDK call failed: {e}")
    return None


def _extract_fallback_heuristic(report_text: str) -> Dict[str, Any]:
    """
    Rule-based fallback parser when GROQ_API_KEY is missing or when the Groq API is unavailable.
    Ensures backend operations remain 100% stable without throwing runtime errors.
    """
    text_lower = report_text.lower()

    activity = "Not specified"
    location = "Not specified"
    hazard = "Not specified"
    exposure = "Not specified"
    barrier = "Not specified"
    barrier_failure = "Not specified"
    root_cause = "Not specified"

    if "roof" in text_lower or "elevated" in text_lower:
        activity = "Working at height / Roof work"
    elif "scaffolding" in text_lower:
        activity = "Scaffold work"
    elif "welding" in text_lower:
        activity = "Hot work / Welding"

    if "roof" in text_lower:
        location = "Roof area"
    elif "scaffolding" in text_lower:
        location = "Scaffold structure"

    if "fall" in text_lower or "edge" in text_lower or "height" in text_lower:
        hazard = "Fall from height / Unprotected edge"
    elif "winch" in text_lower or "cable" in text_lower:
        hazard = "Suspended load / Mechanical failure"

    if "unprotected edge" in text_lower or "without" in text_lower:
        exposure = "Worker exposed to unguarded edge"
    elif "under" in text_lower and "load" in text_lower:
        exposure = "Worker positioned beneath suspended load"

    if "harness" in text_lower or "fall protection" in text_lower:
        barrier = "Personal Fall Protection Harness"
    elif "cable" in text_lower or "winch" in text_lower:
        barrier = "Hoisting cable & rigging equipment"

    if "without" in text_lower or "not attached" in text_lower or "not worn" in text_lower:
        barrier_failure = "Safety harness not attached or worn"
    elif "snapped" in text_lower or "broke" in text_lower:
        barrier_failure = "Mechanical failure / Cable snapped"

    if "harness" in text_lower and "without" in text_lower:
        root_cause = "Non-compliance with fall protection procedure"

    result = {
        "activity": activity,
        "location": location,
        "hazard": hazard,
        "exposure": exposure,
        "barrier": barrier,
        "barrier_failure": barrier_failure,
        "root_cause": root_cause
    }

    return SafetyExtractionSchema.model_validate(result).model_dump()


def extract_safety_information(report_text: str) -> Dict[str, Any]:
    """
    Extract structured safety information using Groq LLM as the sole provider.

    Args:
        report_text (str): The raw safety report text.

    Returns:
        dict: Schema-validated structured output with 7 safety fields.
    """
    if not isinstance(report_text, str) or not report_text.strip():
        raise ValueError("Input report_text must be a non-empty string.")

    # Read API key ONLY from GROQ_API_KEY environment variable
    groq_api_key = os.getenv("GROQ_API_KEY")

    if groq_api_key and groq_api_key.strip():
        logger.info("GROQ_API_KEY detected. Invoking Groq LLM extraction service...")
        extracted_data = _extract_with_groq(report_text, groq_api_key.strip())
        if extracted_data:
            return extracted_data
        logger.warning("Groq API call was unsuccessful. Falling back to heuristic extractor.")
    else:
        logger.info("GROQ_API_KEY not set. Using graceful fallback structured extractor.")

    return _extract_fallback_heuristic(report_text)
