from pydantic_settings import BaseSettings
from dotenv import load_dotenv
from typing import Optional
from pydantic import model_validator

load_dotenv()


class Settings(BaseSettings):
    GOOGLE_API_KEY: Optional[str] = None
    GEMINI_MODEL_NAME: str = "gemini-2.5-flash-lite"

    GROQ_API_KEY: Optional[str] = None
    GROQ_MODEL_NAME: str = "openai/gpt-oss-120b"

    # Validator to ensure at least one API key is provided
    @model_validator(mode="after")
    def check_api_keys(self):
        if not self.GOOGLE_API_KEY and not self.GROQ_API_KEY:
            raise ValueError(
                "At least one API key must be provided: GOOGLE_API_KEY or GROQ_API_KEY"
            )
        return self

    class Config:
        env_file = ".env"


settings = Settings()
