const messages = document.getElementById("messages");
const input = document.getElementById("input");
const sendButton = document.getElementById("send");

function appendMessage(text, className = "message") {
  const element = document.createElement("div");
  element.className = className;
  element.textContent = text;
  messages.appendChild(element);
  messages.scrollTop = messages.scrollHeight;
}

function send(message) {
  chrome.runtime.sendMessage(message);
}

function appendApproval(request) {
  const element = document.createElement("div");
  element.className = "approval";

  const title = document.createElement("div");
  title.textContent = request.title || request.tool_name || "Approval required";
  element.appendChild(title);

  const details = document.createElement("pre");
  details.textContent = JSON.stringify(
    {
      tool_id: request.tool_id,
      input: request.input,
    },
    null,
    2
  );
  element.appendChild(details);

  const allow = document.createElement("button");
  allow.type = "button";
  allow.textContent = "Allow";
  allow.addEventListener("click", () => {
    allow.disabled = true;
    deny.disabled = true;
    send({
      type: "approval",
      callback_id: request.callback_id,
      decision: "allow",
    });
  });

  const deny = document.createElement("button");
  deny.type = "button";
  deny.className = "deny";
  deny.textContent = "Deny";
  deny.addEventListener("click", () => {
    allow.disabled = true;
    deny.disabled = true;
    send({
      type: "approval",
      callback_id: request.callback_id,
      decision: "deny",
    });
  });

  element.appendChild(allow);
  element.appendChild(deny);
  messages.appendChild(element);
  messages.scrollTop = messages.scrollHeight;
}

chrome.runtime.onMessage.addListener((message) => {
  if (!message || message.type !== "bridgeMessage") {
    return;
  }
  const bridgeMessage = message.message;
  if (bridgeMessage.type === "message") {
    appendMessage(bridgeMessage.text, "message assistant");
  } else if (bridgeMessage.type === "error") {
    appendMessage(bridgeMessage.error, "error");
  } else if (bridgeMessage.type === "approval") {
    bridgeMessage.requests.forEach(appendApproval);
  }
});

function sendChat() {
  const text = input.value.trim();
  if (!text) {
    return;
  }
  appendMessage(text, "message user");
  input.value = "";
  send({ type: "chat", text });
}

sendButton.addEventListener("click", sendChat);
input.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    sendChat();
  }
});

send({ type: "ping" });
