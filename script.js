// script.js - VIP Chat Suite Frontend Logic

// DOM Elements
const chatContainer = document.getElementById('chat-container');
const userInput = document.getElementById('user-input');
const sendBtn = document.getElementById('send-btn');
const loadingIndicator = document.getElementById('loading-indicator');

// API Endpoint
const API_URL = '/api/chat';

// Event Listeners
sendBtn.addEventListener('click', sendMessage);
userInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') sendMessage();
});

// Function to send message
async function sendMessage() {
    const message = userInput.value.trim();
    if (!message) return;

    // Add user message to chat
    appendMessage('user', message);
    userInput.value = '';
    loadingIndicator.style.display = 'block';

    try {
        // Send message to backend
        const response = await fetch(API_URL, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ message }),
        });

        if (!response.ok) throw new Error('Network response was not ok');

        const data = await response.json();
        appendMessage('bot', data.reply);
    } catch (error) {
        console.error('Error:', error);
        appendMessage('error', 'Oops! Something went wrong. Please try again.');
    } finally {
        loadingIndicator.style.display = 'none';
    }
}

// Function to append message to chat
function appendMessage(sender, message) {
    const messageElement = document.createElement('div');
    messageElement.classList.add('message', sender);
    messageElement.textContent = message;
    chatContainer.appendChild(messageElement);
    chatContainer.scrollTop = chatContainer.scrollHeight;
}

// Initialize chatbot with a welcome message
window.onload = () => {
    appendMessage('bot', 'Welcome to the VIP Chat Suite! How can I assist you today?');
};