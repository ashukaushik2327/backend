import time
from typing import Optional

from groq import Groq
from app.core.config import settings


class GroqService:
    """
    Centralized LLM service for all AI operations.

    Features:
    - Reusable across modules (Notes, Quiz, RAG)
    - Error handling
    - Config-based model selection
    - Response timing (useful for logging/monitoring)
    """

    def __init__(self):
        if not settings.GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY is not set in environment")

        self.client = Groq(api_key=settings.GROQ_API_KEY)
        self.model = settings.MODEL_NAME

    def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> str:
        """
        Generate response from LLM

        Args:
            prompt (str): User prompt
            system_prompt (str, optional): System instruction
            temperature (float): Creativity control
            max_tokens (int, optional): Limit response size

        Returns:
            str: Generated text response
        """

        try:
            start_time = time.time()

            messages = []

            if system_prompt:
                messages.append({
                    "role": "system",
                    "content": system_prompt
                })

            messages.append({
                "role": "user",
                "content": prompt
            })

            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )

            output = response.choices[0].message.content.strip()

            end_time = time.time()
            duration = round(end_time - start_time, 2)

            # Optional: Logging (can replace with proper logger later)
            print(f"🧠 Groq Response Time: {duration}s")

            return output

        except Exception as e:
            raise Exception(f"Groq API Error: {str(e)}")


# Singleton instance (best practice)
groq_service = GroqService()