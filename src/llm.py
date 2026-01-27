import google.genai as genai
from src.config import settings

# Configure Gemini model
client = genai.Client(api_key=settings.GOOGLE_API_KEY)
model = client.models.get(model=settings.GEMINI_MODEL_NAME)


def generate_follow_up_question(user_input: str) -> str:
    """Generate follow up question based on user input.

    Args:
        user_input (str): Input text from the user

    Returns:
        str: The generated follow-up question
    """
    prompt = f"Ask a short follow-up question to user that MUST include a significant word from user input: '{user_input}'."

    response = client.models.generate_content(
        model=settings.GEMINI_MODEL_NAME,
        contents=prompt,
    )
    return response.text
