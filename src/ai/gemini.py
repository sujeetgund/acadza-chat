import google.genai as genai
from src.config import settings
from typing import List, Dict

# Configure Gemini model
gemini_client = genai.Client(api_key=settings.GOOGLE_API_KEY)
model = gemini_client.models.get(model=settings.GEMINI_MODEL_NAME)

def generate_gemini_response(messages: List[Dict[str, str]]) -> str:
    """Generate a response in chat mode using conversation history.

    Args:
        messages (List[Dict[str, str]]): List of message dicts with 'role' and 'content' keys

    Returns:
        str: The AI response
    """
    try:
        # Build the conversation context
        conversation_text = ""
        for msg in messages:
            role = "Student" if msg["role"] == "user" else "AI"
            conversation_text += f"{role}: {msg['content']}\n"

        prompt = f"""You are 'Acadza Bot', a playful but learning coach. Your goal is to chat with student get study, or his stress problems related information from him. Use emphatic tone to try to get more from student and end conversation. Always be empathetic.

        Conversation so far:
        {conversation_text}

        Respond to the user's latest message:
        - If you found user has nothing more to say, ONLY say "FINAL" without any text
        - Do not use too advanced words keep it simple
        - Be concise (under 50 words)
        - Never insult or shame

        Your response:"""

        response = gemini_client.models.generate_content(
            model=settings.GEMINI_MODEL_NAME,
            contents=prompt,
        )
    except Exception as e:
        raise RuntimeError(f"Error generating content: {e}")
    return response.text