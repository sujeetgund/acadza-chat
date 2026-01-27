from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    GOOGLE_API_KEY: str
    GEMINI_MODEL_NAME: str = "gemini-2.5-flash-lite"

    class Config:
        env_file = ".env"

settings = Settings()