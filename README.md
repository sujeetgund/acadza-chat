# Acadza Chat - AI Student Psychologist Bot

A real-time chat application that connects students with "Acadza Bot," a witty AI psychologist designed to help students manage stress and improve their study habits. The bot uses Hinglish and empathetic responses to create an engaging conversational experience.


## 🎥 Demo

Watch the project in action:


https://github.com/user-attachments/assets/0ee0d02b-3916-4a79-89c9-0387dc80e33f


### Screenshots

<div align="center">
  <img src="assets/screenshot-1.png" alt="Chat Interface" width="45%">
  <img src="assets/screenshot-2.png" alt="Conversation Example" width="45%">
</div>

## ✨ Features

- **Real-time WebSocket Communication**: Instant bidirectional messaging between client and server
- **Multi-AI Provider Support**: Seamlessly switch between Google Gemini and Groq AI models
- **Conversational Memory**: Maintains conversation history throughout the chat session
- **Hinglish Support**: Bot responds in a mix of Hindi and English for better cultural connection
- **Empathetic AI**: Designed to help students open up about stress and study challenges
- **Clean UI**: Simple, responsive web interface for smooth user experience

## 🏗️ Architecture

### Project Structure

```
acadza-chat/
├── src/
│   ├── app.py              # FastAPI application with WebSocket endpoint
│   ├── config.py           # Configuration management with Pydantic
│   ├── llm.py              # LLM provider selection logic
│   ├── logger.py           # Logging configuration
│   └── ai/
│       ├── gemini.py       # Google Gemini integration
│       └── groq.py         # Groq AI integration
├── static/
│   ├── index.html          # Frontend HTML
│   ├── script.js           # WebSocket client & UI logic
│   └── style.css           # Styling
├── docs/
│   ├── recording.mp4       # Demo video
│   ├── screenshot-1.png    # UI screenshot
│   └── screenshot-2.png    # Conversation screenshot
├── Dockerfile              # Container configuration
├── pyproject.toml          # Project dependencies
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

### Tech Stack

- **Backend**: FastAPI (Python 3.12+)
- **AI Models**:
  - Google Gemini (gemini-2.5-flash-lite)
  - Groq (openai/gpt-oss-120b)
- **Communication**: WebSocket for real-time messaging
- **Frontend**: Vanilla JavaScript with WebSocket API
- **Configuration**: Pydantic Settings with environment variables

## 🤖 AI Integration

### Multi-Provider Architecture

The application supports two AI providers with automatic fallback:

1. **Groq AI** (Priority): Used if `GROQ_API_KEY` is provided
2. **Google Gemini** (Fallback): Used if only `GOOGLE_API_KEY` is provided

The provider selection happens automatically in [src/llm.py](src/llm.py):

```python
if settings.GROQ_API_KEY:
    from src.ai.groq import generate_groq_response as generate_chat_response
else:
    from src.ai.gemini import generate_gemini_response as generate_chat_response
```

### AI Response Flow

Both providers follow the same interface and return structured responses:

```python
{
    "response": str,      # The AI-generated message
    "is_final": bool      # Flag to end conversation if user wants to exit
}
```

#### Google Gemini Integration ([src/ai/gemini.py](src/ai/gemini.py))

- Uses Google's `genai` SDK
- Implements JSON schema validation with Pydantic
- Builds conversation context from message history
- Generates responses with structured output format

#### Groq Integration ([src/ai/groq.py](src/ai/groq.py))

- Uses Groq's Python SDK
- Leverages system prompts for consistent behavior
- Maintains conversation history with role-based messages
- Enforces JSON schema for reliable parsing

### System Prompt

Both AI providers use the same core prompt:

```
You are 'Acadza Bot', a witty inquirer and student psychologist.

**Your Goal**
- Use HINGLISH to connect with a stressed-out student
- Use empathy and light teasing to get the student to open up
- Structure your responses to dig more deeply into their challenges
- You are not his study partner, but his psychologist

Constraints:
- Be concise and engaging (under 50 words)
- No generic messages or advanced words
- Never insult or shame
- Set is_final=true when user wants to end the conversation
```

## 🔄 WebSocket Flow

### Connection Lifecycle

```mermaid
sequenceDiagram
    participant Client as Web Browser
    participant Server as FastAPI Server
    participant AI as AI Provider (Gemini/Groq)

    Client->>Server: WebSocket Connection Request (ws://localhost:8000/ws)
    Server->>Client: Connection Accepted
    Note over Server: Initialize empty message history []

    loop Conversation Loop
        Client->>Server: Send user message (text)
        Note over Server: Append to history as {"role": "user", "content": "..."}
        Server->>AI: Send message history for context
        AI->>Server: Return {"response": "...", "is_final": false}
        Note over Server: Append to history as {"role": "assistant", "content": "..."}
        Server->>Client: Send AI response (text)
    end

    alt User wants to exit
        Client->>Server: "bye" or exit message
        Server->>AI: Send message history
        AI->>Server: Return {"response": "...", "is_final": true}
        Server->>Client: Send final response
        Note over Server: Break loop and close connection
    end

    alt Error occurs
        Server->>Client: Send error message
        Note over Server,Client: Connection remains open
    end

    alt Client disconnects
        Client->>Server: WebSocket Disconnect
        Note over Server: Log disconnection
    end
```

### Detailed WebSocket Flow

1. **Connection Establishment** ([src/app.py](src/app.py#L34-L38))

   ```python
   @app.websocket("/ws")
   async def websocket_endpoint(websocket: WebSocket):
       await websocket.accept()
       messages = []  # Initialize conversation history
   ```

2. **Message Reception** ([src/app.py](src/app.py#L42-L47))
   - Server receives text message from client
   - User message is appended to conversation history

   ```python
   user_input = await websocket.receive_text()
   messages.append({"role": "user", "content": user_input})
   ```

3. **AI Processing** ([src/app.py](src/app.py#L50-L52))
   - Full conversation history sent to AI provider
   - AI generates contextually-aware response

   ```python
   ai_response = generate_chat_response(messages)
   ```

4. **Conversation State Check** ([src/app.py](src/app.py#L55-L59))
   - If `is_final=true`, send final message and break loop
   - Otherwise, append AI response to history

   ```python
   if ai_response.get("is_final"):
       await websocket.send_text(ai_response["response"])
       break
   ```

5. **Response Transmission** ([src/app.py](src/app.py#L66))
   - AI response sent back to client
   - Client displays message in chat interface

6. **Error Handling** ([src/app.py](src/app.py#L67-L71))
   - Errors caught and formatted
   - Error message sent to client without closing connection

### Frontend WebSocket Client ([static/script.js](static/script.js))

The client establishes WebSocket connection and handles UI updates:

```javascript
const ws = new WebSocket("ws://localhost:8000/ws");

ws.onopen = () => {
  // Connection established
  showStatus("Connected", "success");
};

ws.onmessage = (event) => {
  // Display AI response in chat
  addMessage(event.data, "bot");
};

ws.onerror = () => {
  showStatus("Connection error", "error");
};

ws.onclose = () => {
  showStatus("Disconnected", "error");
};
```

## 🚀 Getting Started

### Prerequisites

- Python 3.12 or higher
- `uv` (recommended) or `pip` for dependency management
- API key for either:
  - Google Gemini (get from [Google AI Studio](https://aistudio.google.com/apikey))
  - Groq (get from [Groq Console](https://console.groq.com/keys))

### Installation

1. **Clone the repository**

   ```bash
   git clone https://github.com/sujeetgund/acadza-chat.git
   cd acadza-assignment
   ```

2. **Create a virtual environment** (if not using `uv`)

   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies**

   Using `uv` (recommended):

   ```bash
   uv sync
   ```

   Using `pip`:

   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**

   Create a `.env` file in the project root:

   ```env
   # Option 1: Use Groq (Priority)
   GROQ_API_KEY=your_groq_api_key_here
   GROQ_MODEL_NAME=openai/gpt-oss-120b

   # Option 2: Use Google Gemini (Fallback)
   GOOGLE_API_KEY=your_google_api_key_here
   GEMINI_MODEL_NAME=gemini-2.5-flash-lite

   # Note: You must provide at least one API key
   ```

### Running Locally

#### Method 1: Using `uv` (Recommended)

```bash
uv run python -m src.app
```

#### Method 2: Using Python directly

```bash
python -m src.app
```

#### Method 3: Using Uvicorn

```bash
uvicorn src.app:app --reload
```

The server will start at `http://localhost:8000`

### Accessing the Application

1. Open your browser and navigate to: `http://localhost:8000`
2. Start chatting with Acadza Bot!
3. Type messages in the input box and press "Send" or hit Enter
4. The bot will respond in real-time through the WebSocket connection

### Health Check

To verify the server is running:

```bash
curl http://localhost:8000/health
```

Expected response:

```json
{ "status": "ok" }
```

## 🐳 Docker Deployment

### Build the Docker image

```bash
docker build -t acadza-chat .
```

### Run the container

```bash
docker run -p 8000:8000 \
  -e GROQ_API_KEY=your_groq_api_key \
  -e GOOGLE_API_KEY=your_google_api_key \
  acadza-chat
```

Or using a `.env` file:

```bash
docker run -p 8000:8000 --env-file .env acadza-chat
```

Access the application at `http://localhost:8000`

## 🧪 Testing the WebSocket Connection

You can test the WebSocket endpoint using tools like:

### Using `wscat` (Node.js)

```bash
npm install -g wscat
wscat -c ws://localhost:8000/ws
```

Then type messages and see responses in real-time.

### Using Python

```python
import asyncio
import websockets

async def test_chat():
    uri = "ws://localhost:8000/ws"
    async with websockets.connect(uri) as websocket:
        # Send a message
        await websocket.send("Hello, I'm stressed about exams")

        # Receive response
        response = await websocket.recv()
        print(f"Bot: {response}")

asyncio.run(test_chat())
```

## 📝 Configuration

All configuration is managed in [src/config.py](src/config.py) using Pydantic Settings:

| Environment Variable | Description           | Default                 | 
| -------------------- | --------------------- | ----------------------- | 
| `GROQ_API_KEY`       | Groq API key          | None                    | 
| `GROQ_MODEL_NAME`    | Groq model to use     | `openai/gpt-oss-120b`   | 
| `GOOGLE_API_KEY`     | Google Gemini API key | None                    |
| `GEMINI_MODEL_NAME`  | Gemini model to use   | `gemini-2.5-flash-lite` |

**Note**: At least one API key (`GROQ_API_KEY` or `GOOGLE_API_KEY`) must be provided.

## 🔍 Logging

The application uses structured logging configured in [src/logger.py](src/logger.py). Logs include:

- WebSocket connection events
- User messages and AI responses
- Error tracking and debugging information
- Model selection and initialization


## 📄 License

This project is created for the Acadza assignment.
