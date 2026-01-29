let ws = null;

const userInput = document.getElementById("userInput");
const sendBtn = document.getElementById("sendBtn");
const conversation = document.getElementById("conversation");
const status = document.getElementById("status");

// Add event listeners
sendBtn.addEventListener("click", () => {
  sendMessage();
});

userInput.addEventListener("keypress", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    sendMessage();
  }
});

function connectWebSocket() {
  const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
  const wsUrl = `${protocol}//${window.location.host}/ws`;
  status.textContent = "Connecting...";

  ws = new WebSocket(wsUrl);

  ws.onopen = () => {
    status.textContent = "";
    sendBtn.disabled = false;
    userInput.disabled = false;
    userInput.focus();
  };

  ws.onmessage = (event) => {
    const aiResponse = event.data;
    addMessage(aiResponse, "ai");
    sendBtn.disabled = false;
    status.textContent = "";
    userInput.value = "";
    userInput.focus();
  };

  ws.onerror = (error) => {
    console.error("WebSocket error:", error);
    status.textContent = "Connection error. Please refresh and try again.";
    sendBtn.disabled = true;
  };

  ws.onclose = () => {
    console.log("WebSocket connection closed");
    ws = null;
    sendBtn.disabled = true;
    status.textContent = "Disconnected.";
  };
}

function sendMessage() {
  const message = userInput.value.trim();

  if (!message) {
    return;
  }

  if (!ws || ws.readyState === WebSocket.CLOSED) {
    console.log("WebSocket not connected, connecting...");
    // Connect if not connected
    connectWebSocket();

    // Wait a moment for connection, then send
    setTimeout(() => {
      if (ws && ws.readyState === WebSocket.OPEN) {
        ws.send(message);
        addMessage(message, "user");
        userInput.value = "";
        sendBtn.disabled = true;
      } else {
        console.log(
          "WebSocket not ready after timeout. State:",
          ws?.readyState,
        );
      }
    }, 300);
  } else if (ws.readyState === WebSocket.OPEN) {
    // Send immediately if already connected
    ws.send(message);
    addMessage(message, "user");
    userInput.value = "";
    sendBtn.disabled = true;
  } else {
    console.log("WebSocket in unexpected state:", ws.readyState);
  }
}

function addMessage(text, type) {
  const messageDiv = document.createElement("div");
  messageDiv.className = `message ${type}`;

  const bubble = document.createElement("div");
  bubble.className = "message-bubble";
  bubble.textContent = text;

  messageDiv.appendChild(bubble);
  conversation.appendChild(messageDiv);
  conversation.scrollTop = conversation.scrollHeight;
}
