import os
from google import genai
# 🚨 New necessary import for configuration
from google.genai import types 
from pydantic import BaseModel
import json

class AIScoreResponse(BaseModel):
    """Defines the structured output for the AI's compliance check."""
    score: int
    is_flagged: bool
    rationale: str

# Initialize client
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

prompt = "Check if the following text is compliant with ethical supplier standards: 'Supplier uses renewable materials and fair labor.' Provide a score from 1-10, where 10 is fully compliant. If the score is less than 5, set is_flagged to true."

# --- CORRECTED CALL SYNTAX using types.GenerateContentConfig ---

# 1. Create the configuration object
config = types.GenerateContentConfig(
    # Set the desired output format
    response_mime_type="application/json",
    # Pass the Pydantic class to define the structure
    response_schema=AIScoreResponse, 
)

# 2. Call the API, passing the config object to the 'config' argument
response = client.models.generate_content(
    model="gemini-2.5-flash", 
    contents=prompt,
    config=config, # Pass the config object here
)

# 3. Parse the JSON output (same as before)
try:
    ai_result = AIScoreResponse.model_validate_json(response.text)
    
    print("--- Structured AI Response ---")
    print(f"Compliance Score: {ai_result.score}")
    print(f"Flagged for review: {ai_result.is_flagged}")
    print(f"Rationale: {ai_result.rationale}")

except Exception as e:
    print(f"Error parsing JSON: {e}")
    print(f"Raw response text: {response.text}")