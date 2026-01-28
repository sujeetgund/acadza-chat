from pathlib import Path
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from src.llm import generate_chat_response
from src.logger import logger

app = FastAPI()

# Mount static files directory
static_dir = Path(__file__).parent.parent / "static"
static_dir.mkdir(exist_ok=True)
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")


# Serve the main HTML page
@app.get("/", response_class=HTMLResponse)
async def root():
    index_file = static_dir / "index.html"
    return HTMLResponse(content=index_file.read_text(), status_code=200)


# WebSocket endpoint for real-time communication
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()

    messages = []
    logger.info("WebSocket connection established")

    try:
        while True:
            # Receive text from user
            user_input = await websocket.receive_text()
            logger.debug(f"Received from user: {user_input}")

            # Add user message to history
            messages.append({"role": "user", "content": user_input})

            try:
                # Generate AI response using chat mode
                ai_response = generate_chat_response(messages)
                logger.debug(f"Generated response: {ai_response}")

                if ai_response.strip() == "FINAL":
                    ai_response = "Thanks for sharing!"
                    await websocket.send_text(ai_response)
                    break

                # Add AI response to history
                messages.append({"role": "assistant", "content": ai_response})

                # Send response to UI
                await websocket.send_text(ai_response)
            except Exception as e:
                logger.error(f"Error generating response: {e}")
                error_msg = f"Error: {str(e)}"
                await websocket.send_text(error_msg)

    except WebSocketDisconnect:
        logger.info("User disconnected")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app)
