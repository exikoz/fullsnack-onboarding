# activities.py (The Text Processor)
import os
from pathlib import Path
from temporalio import activity
from pydantic import BaseModel, Field
import google.genai as genai
from google.genai import types
from typing import Dict, Any

# Load .env file
try:
    from dotenv import load_dotenv
    env_path = Path(__file__).parent / '.env'
    load_dotenv(env_path)
except ImportError:
    pass  # dotenv not installed, will rely on environment variables


# --- Pydantic Model for Structured AI Output ---
class AIScoreResponse(BaseModel):
    """Schema for AI analysis response"""
    score: int = Field(description="Compliance score between 0 and 100, where higher is better.") 
    is_flagged: bool = Field(description="True if high risk (e.g., score < 50) or compliance issues detected.")
    rationale: str = Field(description="A brief, thorough justification for the score and flagging decision.")


# Initialize Gemini Client
try:
    AI_CLIENT = genai.Client()
except Exception:
    activity.logger.warning("Gemini Client initialization failed. Check GEMINI_API_KEY.")
    AI_CLIENT = None


@activity.defn
async def ai_review_compliance_text(supplier_id: str, compliance_text: str) -> Dict[str, Any]:
    """
    Directly analyzes the raw compliance text using Google Gemini API.
    """
    activity.logger.info(f"Running AI analysis for supplier {supplier_id} based on raw text.")
    
    if not AI_CLIENT:
        activity.logger.error("AI Client is not initialized. Cannot run analysis.")
        return {"score": 50, "is_flagged": True, "rationale": "AI system initialization failure."}

    # Define system instruction for the model
    system_instruction = (
        "You are a compliance analyst reviewing the provided supplier text for risk assessment. "
        "Return ONLY a JSON object that strictly adheres to the provided schema. "
        "Score the text from 0-100 based on the ethical compliance and risk mentioned. "
        "Flag the supplier (is_flagged=true) if the text mentions any labor violations or high financial risk."
    )

    # Configure Structured Output
    config = types.GenerateContentConfig(
        system_instruction=system_instruction,
        response_mime_type="application/json",
        response_schema=AIScoreResponse.model_json_schema(), 
    )

    try:
        response = AI_CLIENT.models.generate_content(
            model="gemini-2.5-flash",
            contents=compliance_text, # The raw text is the direct content
            config=config,
        )

        ai_result = AIScoreResponse.model_validate_json(response.text)
        return ai_result.model_dump()

    except Exception as e:
        activity.logger.error(f"Error during AI analysis for {supplier_id}: {str(e)}")
        return {
            "score": 10,
            "is_flagged": True,
            "rationale": f"AI analysis failed: {str(e)}. Flagged for manual review."
        }


@activity.defn
async def log_compliance_complete(supplier_id: str, final_status: str) -> str:
    """Log final status of the simple onboarding process."""
    activity.logger.info(
        f"Onboarding complete for {supplier_id}. Final Status: {final_status}"
    )
    return "Onboarding status logged."