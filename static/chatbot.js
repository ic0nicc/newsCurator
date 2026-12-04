const chatToggle = document.getElementById("chatbot-toggle");
const chatPanel = document.getElementById("chatbot-panel");
const chatClose = document.getElementById("chatbot-close");
const chatForm = document.getElementById("chatbot-form");
const chatInput = document.getElementById("chatbot-input");
const chatMessages = document.getElementById("chatbot-messages");
const chatSend = document.getElementById("chatbot-send");

function setChatOpen(isOpen) {
    chatPanel.hidden = !isOpen;
    chatToggle.setAttribute("aria-expanded", String(isOpen));
    if (isOpen) chatInput.focus();
}

function addMessage(message, sender) {
    const messageElement = document.createElement("div");
    messageElement.className = `chat-message ${sender}-message`;

    const paragraph = document.createElement("p");
    paragraph.textContent = message;
    messageElement.appendChild(paragraph);
    chatMessages.appendChild(messageElement);
    chatMessages.scrollTop = chatMessages.scrollHeight;
    return messageElement;
}

chatToggle.addEventListener("click", () => {
    setChatOpen(chatPanel.hidden);
});

chatClose.addEventListener("click", () => setChatOpen(false));

chatForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const message = chatInput.value.trim();

    if (!message || chatSend.disabled) return;

    addMessage(message, "user");
    chatInput.value = "";
    chatSend.disabled = true;
    chatInput.disabled = true;

    const loadingMessage = addMessage("Thinking...", "bot");

    try {
        const response = await fetch("/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ message })
        });

        const data = await response.json();
        loadingMessage.querySelector("p").textContent = response.ok
            ? data.answer
            : (data.error || "Something went wrong. Please try again.");
    } catch (error) {
        loadingMessage.querySelector("p").textContent =
            "Unable to connect to the chatbot. Please check your connection and try again.";
    } finally {
        chatSend.disabled = false;
        chatInput.disabled = false;
        chatInput.focus();
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }
});
