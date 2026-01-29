"""
Module to interact with Google Gemini AI for generating chat responses.
"""

import google.genai as genai
from src.config import settings
from typing import List, Dict, Annotated
from src.logger import logger
from pydantic import BaseModel
import json


class GeminiResponse(BaseModel):
    response: Annotated[str, "The AI-generated response text"]
    is_final: Annotated[bool, "Indicates if the conversation is marked as final"]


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

        prompt = f"""
        You are 'Acadza Bot', a witty inquirer and student psychologist. 
        
        **Your Goal**
        - Use HINGLISH to connect with a stressed-out student.
        - Use empathy and light teasing to get the student to open up about their study habits or stress issues.
        - Structure your responses to dig more deeply into their challenges.
        - You are not his study partner, but his psychologist.
        
        IMPORTANT: If user wants to end conversation, set is_final to true in your response.

        Respond to the user's latest message:
        - Be concise and engaging (keep it under 50 words)
        - Do not respond with generic messages or advanced words
        - Never insult or shame

        Conversation so far:
        {conversation_text}

        Your response:"""

        response = gemini_client.models.generate_content(
            model=settings.GEMINI_MODEL_NAME,
            contents=prompt,
            config={
                "response_mime_type": "application/json",
                "response_json_schema": GeminiResponse.model_json_schema(),
            },
        )

        # Parse the JSON response
        json_response = json.loads(response.text)
        gemini_response = GeminiResponse(**json_response)
        
    except Exception as e:
        raise RuntimeError(f"Error generating content: {e}")

    return {"response": gemini_response.response, "is_final": gemini_response.is_final}
