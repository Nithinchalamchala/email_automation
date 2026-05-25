import json
import re
from typing import Dict, Any, List
from app.services.llm_service import LLMService


class StyleLearner:
    DEFAULT_STYLE_PROFILE = {
        "avg_length": 60,
        "tone": "professional-casual",
        "greeting_patterns": ["Hi [name],", "Hey [name],"],
        "closing_patterns": ["Best,", "Thanks,", "Cheers,"],
        "emoji_frequency": 0.1,
        "exclamation_usage": 0.15,
        "common_phrases": ["let me know", "sounds good", "thanks for reaching out", "happy to help"],
        "formality_score": 0.5,
        "response_time_avg": 120
    }

    STYLE_LEARNING_SYSTEM_PROMPT = """
You are an expert linguistic analyst and communication style modeler.
Your task is to analyze the provided historical sent emails from a user and build an accurate writing style profile.

Your response MUST be a single, valid JSON object ONLY. Do not include conversational text, markdown formatting (like ```json), or notes. The JSON must match this structure exactly:
{
  "avg_length": 120, // estimated average word count per email (integer)
  "tone": "formal|professional|casual|friendly", // primary communication tone
  "greeting_patterns": ["Hi [name],", "Hey [name],"], // top 2 or 3 greetings used
  "closing_patterns": ["Best,", "Thanks,"], // top 2 or 3 closings/signoffs used
  "emoji_frequency": 0.15, // float from 0.0 (never) to 1.0 (very frequent)
  "exclamation_usage": 0.1, // float from 0.0 (never) to 1.0 (very frequent)
  "common_phrases": ["let me know", "sounds good"], // list of 4-6 frequently used expressions
  "formality_score": 0.6, // float from 0.0 (extremely informal/slang) to 1.0 (extremely formal/stiff)
  "response_time_avg": 120 // leave at 120
}

Analyze patterns including: average sentence structure length, greeting preferences, signature preferences, word choice, and visual formatting like spacing, exclamation points, and emojis.
"""

    @classmethod
    def clean_json_response(cls, response_text: str) -> str:
        """
        Cleans markdown JSON wrapper blocks (e.g. ```json ... ```) 
        and whitespace from the LLM output to make it ready for json.loads.
        """
        cleaned = response_text.strip()
        # Remove triple backticks wrapper
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.MULTILINE)
        cleaned = re.sub(r"\s*```$", "", cleaned, flags=re.MULTILINE)
        return cleaned.strip()

    @classmethod
    def analyze_sent_emails(cls, sent_emails: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Takes list of fetched sent emails, packages them into a clean string representation,
        calls the LLM service to analyze writing style, parses the resulting JSON, and returns the profile.
        """
        if not sent_emails:
            print("No sent emails available to learn style. Returning default baseline profile.")
            return cls.DEFAULT_STYLE_PROFILE

        # Construct textual representations of past sent emails
        email_texts = []
        for i, email in enumerate(sent_emails[:100]):  # Analyze up to 100 emails for tokens efficiency
            subject = email.get("subject", "(No Subject)")
            body = email.get("body", "")
            # Truncate bodies to avoid token limits
            truncated_body = body[:500] + "..." if len(body) > 500 else body
            email_texts.append(f"EMAIL #{i+1}\nSubject: {subject}\nBody: {truncated_body}\n----------------")

        combined_emails_text = "\n\n".join(email_texts)
        
        user_prompt = f"""
Here are the sent emails written by the user. Carefully analyze them and return the JSON style profile.

Sent Emails Data:
{combined_emails_text}
"""
        
        try:
            raw_response = LLMService.generate_response(
                prompt=user_prompt,
                system_prompt=cls.STYLE_LEARNING_SYSTEM_PROMPT
            )
            
            cleaned_json = cls.clean_json_response(raw_response)
            profile = json.loads(cleaned_json)
            
            # Basic validation of keys
            required_keys = ["avg_length", "tone", "greeting_patterns", "closing_patterns", "emoji_frequency", "formality_score"]
            for key in required_keys:
                if key not in profile:
                    raise KeyError(f"Missing required key '{key}' in LLM style response.")
                    
            print("Successfully synthesized communication style profile.")
            return profile
            
        except Exception as e:
            print(f"Failed to learn writing style due to: {e}. Falling back to default baseline.")
            return cls.DEFAULT_STYLE_PROFILE
