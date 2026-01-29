"""
Module to interact with Groq AI model for generating chat responses.
"""

from groq import Groq
from typing import List, Dict, Annotated
from src.config import settings
from pydantic import BaseModel
import json
from src.logger import logger


# System prompt for Groq model
system_prompt = """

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

        Your response:
    """


# Groq response model
class GroqResponse(BaseModel):
    response: Annotated[str, "The AI-generated response"]
    is_final: Annotated[bool, "Indicates if the conversation should end"]


# Initialize Groq client
groq_client = Groq(api_key=settings.GROQ_API_KEY)


def generate_groq_response(messages: List[Dict[str, str]]) -> str:
    """Generate a response in chat mode using conversation history.

    Args:
        messages (List[Dict[str, str]]): List of message dicts with 'role' and 'content' keys

    Returns:
        str: The AI response
    """
    try:
        # Create chat completion with Groq
        response = groq_client.chat.completions.create(
            model=settings.GROQ_MODEL_NAME,
            messages=[{"role": "system", "content": system_prompt}, *messages],
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": "GroqResponse",
                    "schema": GroqResponse.model_json_schema(),
                },
            },
        )

        # convert string response to GroqResponse model
        json_response = json.loads(response.choices[0].message.content)
        groq_response = GroqResponse(**json_response)
        logger.debug("Groq Response: %s", groq_response)
    except Exception as e:
        raise RuntimeError(f"Error generating content: {e}")

    return {
        "response": groq_response.response,
        "is_final": groq_response.is_final,
    }
