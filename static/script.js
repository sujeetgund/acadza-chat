let ws = null;
let followUpCount = 0;

const userInput = document.getElementById("userInput");
const launchBtn = document.getElementById("launchBtn");
const conversation = document.getElementById("conversation");
const status = document.getElementById("status");

launchBtn.addEventListener("click", launch);
userInput.addEventListener("keypress", (e) => {
  if (e.key === "Enter" && !launchBtn.disabled) {
    launch();
  }
});

function launch() {
  const message = userInput.value.trim();

  if (!message) {
    alert("Please enter a sentence first!");
    return;
  }

  if (!ws) {
    // First launch - connect WebSocket
    connectWebSocket();
  } else {
    // Subsequent messages
    sendMessage(message);
  }
}

function connectWebSocket() {
  const wsUrl = `ws://${window.location.host}/ws`;
  status.textContent = "Connecting...";

  ws = new WebSocket(wsUrl);

  ws.onopen = () => {
    status.textContent = "Connected! Sending your message...";
    followUpCount = 0;

    // Send the initial message
    const message = userInput.value.trim();
    sendMessage(message);
  };

  ws.onmessage = (event) => {
    const aiResponse = event.data;

    if (aiResponse === "Thanks, we have got your data.") {
      // Final message
      addMessage(aiResponse, "final");
      status.textContent = "Conversation complete!";
      launchBtn.disabled = true;
      userInput.disabled = true;
      ws.close();
    } else {
      // Follow-up question
      followUpCount++;
      addMessage(aiResponse, "ai");
      status.textContent = `Follow-up ${followUpCount}/3 - Type your answer and click Launch`;
      userInput.value = "";
      userInput.focus();
      launchBtn.disabled = false;
    }
  };

  ws.onerror = (error) => {
    console.error("WebSocket error:", error);
    status.textContent = "Connection error. Please refresh and try again.";
    launchBtn.disabled = false;
  };

  ws.onclose = () => {
    console.log("WebSocket connection closed");
    ws = null;
  };
}

function sendMessage(message) {
  if (ws && ws.readyState === WebSocket.OPEN) {
    ws.send(message);
    addMessage(message, "user");
    userInput.value = "";
    launchBtn.disabled = true;
    status.textContent = "Waiting for AI response...";
  }
}

function addMessage(text, type) {
  const messageDiv = document.createElement("div");
  messageDiv.className = `message ${type}`;

  if (type !== "final") {
    const label = document.createElement("div");
    label.className = "message-label";
    label.textContent = type === "user" ? "You" : "AI";
    messageDiv.appendChild(label);
  }

  const content = document.createElement("div");
  content.textContent = text;
  messageDiv.appendChild(content);

  conversation.appendChild(messageDiv);
  conversation.scrollTop = conversation.scrollHeight;
}
