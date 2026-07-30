from groq import Groq
from app.config import GROQ_API_KEY, GROQ_MODEL, LLM_TEMPERATURE
from app.logger import get_logger

logger = get_logger(__name__)

class LLMClient:
    """
    Handles communication with the Groq API (or any other LLM backend).
    Isolated here so the rest of the app doesn't depend on a specific LLM vendor.
    """
    def __init__(self):
        if not GROQ_API_KEY or GROQ_API_KEY == "your_api_key_here":
            logger.warning("GROQ_API_KEY is missing or invalid. LLM calls will fail.")
        self.client = Groq(api_key=GROQ_API_KEY)
        self.model = GROQ_MODEL
        self.temperature = LLM_TEMPERATURE

    def generate(self, prompt: str) -> str:
        logger.info(f"Sending prompt to LLM ({self.model}) with temperature {self.temperature}...")
        try:
            chat_completion = self.client.chat.completions.create(
                messages=[
                    {
                        "role": "user",
                        "content": prompt,
                    }
                ],
                model=self.model,
                temperature=self.temperature,
            )
            response = chat_completion.choices[0].message.content
            logger.info("Successfully received response from LLM.")
            return response
        except Exception as e:
            logger.error(f"LLM generation failed. Reason: {e}")
            return f"Error: Could not generate response. {e}"
