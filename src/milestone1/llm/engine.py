import os
import json
import logging
import google.generativeai as genai
from typing import List, Dict, Any

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def generate_recommendations(prompt: str) -> List[Dict[str, str]]:
    """
    Sends the prompt to the LLM and requests a structured JSON output.
    Returns a list of dictionaries with 'restaurant_name' and 'explanation'.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        logger.error("GEMINI_API_KEY is not set. Falling back to default output.")
        return _fallback_recommendation()

    try:
        genai.configure(api_key=api_key)
        # Using gemini-1.5-flash as it is fast and supports response_mime_type
        model = genai.GenerativeModel("gemini-1.5-flash", generation_config={"response_mime_type": "application/json"})
        
        # Enforce JSON output in the prompt
        json_instruction = (
            "\n\nYou MUST respond with ONLY a valid JSON array of objects. "
            "Do not include any Markdown formatting like ```json. "
            "Each object must have exactly two keys: 'restaurant_name' and 'explanation'. "
            "Example:\n"
            "[\n  {\n    \"restaurant_name\": \"Example Restaurant\",\n    \"explanation\": \"Example reason.\"\n  }\n]"
        )
        final_prompt = prompt + json_instruction
        
        response = model.generate_content(final_prompt)
        text = response.text.strip()
        
        # Strip potential markdown formatting if model didn't respect response_mime_type perfectly
        if text.startswith("```json"):
            text = text[7:]
        if text.endswith("```"):
            text = text[:-3]
        text = text.strip()
            
        data = json.loads(text)
        if isinstance(data, list):
            return data
        else:
            logger.error(f"Unexpected JSON format: {data}")
            return _fallback_recommendation()
            
    except Exception as e:
        logger.error(f"LLM generation failed: {e}")
        return _fallback_recommendation()

def _fallback_recommendation() -> List[Dict[str, str]]:
    """Fallback if the LLM fails."""
    return [
        {
            "restaurant_name": "Fallback Recommendation",
            "explanation": "We couldn't generate AI recommendations at the moment. Please check the available matches or try again later."
        }
    ]
