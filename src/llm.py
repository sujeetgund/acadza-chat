from src.config import settings
from src.logger import logger

if settings.GROQ_API_KEY:
    logger.info("Using Groq LLM model")
    from src.ai.groq import generate_groq_response as generate_chat_response
else:
    logger.info("Using Gemini LLM model")
    from src.ai.gemini import generate_gemini_response as generate_chat_response
