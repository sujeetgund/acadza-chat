from pathlib import Path
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from src.llm import generate_follow_up_question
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
    follow_up_count = 0

    try:
        # Receive text from user
        user_input = await websocket.receive_text()
        logger.debug(f"Received from user: {user_input}")
        
        while follow_up_count < 3:
            # Generate follow-up question
            ai_question = generate_follow_up_question(user_input)
            logger.debug(f"Sending to user: {ai_question}")

            # Send back to UI and increment count
            await websocket.send_text(ai_question)
            follow_up_count += 1
            
            # Wait for user's answer
            user_input = await websocket.receive_text()
            logger.debug(f"Received from user: {user_input}")

        # Final message after 3 loops
        await websocket.send_text("Thanks, we have got your data.")
        logger.info("Conversation complete!")
        await websocket.close()

    except WebSocketDisconnect:
        logger.info("User disconnected")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app)
