import json
import httpx
from typing import Optional
from app.core.config import settings


class LLMService:
    @classmethod
    def query_gemini(cls, prompt: str, system_prompt: str) -> str:
        """
        Queries Google Gemini API using google-generativeai SDK.
        """
        if not settings.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY is not configured in environment variables.")

        import google.generativeai as genai
        
        genai.configure(api_key=settings.GEMINI_API_KEY)
        
        # We default to gemini-1.5-flash as the primary engine because it is fast,
        # cost-effective, and highly capable for formatting and style reproduction.
        model_name = "gemini-1.5-flash"
        
        # Configure model parameters
        generation_config = {
            "temperature": 0.2,
            "top_p": 0.95,
            "max_output_tokens": 1024,
        }
        
        model = genai.GenerativeModel(
            model_name=model_name,
            generation_config=generation_config,
            system_instruction=system_prompt
        )
        
        response = model.generate_content(prompt)
        return response.text.strip()

    @classmethod
    def query_ollama(cls, prompt: str, system_prompt: str) -> str:
        """
        Queries a local running Ollama instance via HTTP requests.
        Utilizes host.docker.internal to bridge connection out of Docker.
        """
        url = f"{settings.OLLAMA_API_URL}/api/generate"
        
        # We default to llama3 or mistral, but make it adaptable.
        # Ollama will pull the model automatically or run if pre-loaded.
        payload = {
            "model": "llama3",
            "prompt": prompt,
            "system": system_prompt,
            "stream": False,
            "options": {
                "temperature": 0.3,
                "top_p": 0.9,
            }
        }
        
        try:
            with httpx.Client(timeout=45.0) as client:
                response = client.post(url, json=payload)
                response.raise_for_status()
                result = response.json()
                return result.get("response", "").strip()
        except httpx.RequestError as e:
            print(f"Ollama connection error at {url}: {e}")
            # If Ollama fails, provide a fallback mock draft in DEV mode
            if settings.ENV == "dev":
                return (
                    "Hi there, [Fallback Mock Draft] Thanks for your email! "
                    "I am currently running in dev mode and Ollama local server was unreachable. "
                    "Please verify your local Ollama installation is running and Llama3 is loaded."
                )
            raise ConnectionError(f"Failed to communicate with local Ollama service: {e}")

    @classmethod
    def generate_response(cls, prompt: str, system_prompt: str) -> str:
        """
        Entry point to generate text responses.
        Dispatches to the appropriate model based on LLM_PROVIDER setting.
        """
        provider = settings.LLM_PROVIDER.lower().strip()
        
        if provider == "gemini":
            try:
                return cls.query_gemini(prompt, system_prompt)
            except Exception as e:
                print(f"Gemini API failure: {e}. Falling back to Ollama.")
                # Auto-fallback to local Ollama if Gemini fails
                return cls.query_ollama(prompt, system_prompt)
                
        # Default is Ollama
        return cls.query_ollama(prompt, system_prompt)
