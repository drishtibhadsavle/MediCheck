// MediCheck AI Chatbot Widget
class MediCheckChatbot {
    constructor() {
        this.isOpen = false;
        this.conversationHistory = [];
        this.isTyping = false;
        this.isListening = false;
        this.recognition = null;
        this.synthesis = window.speechSynthesis;
        this.init();
    }

    init() {
        this.createWidget();
        this.attachEventListeners();
        this.initializeSpeechRecognition();
        this.addWelcomeMessage();
    }

    createWidget() {
        const widgetHTML = `
            <div class="chatbot-widget" id="chatbotWidget">
                <div class="chatbot-container" id="chatbotContainer">
                    <div class="chatbot-header">
                        <h3>
                            <svg viewBox="0 0 24 24" width="24" height="24" fill="white">
                                <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z"/>
                            </svg>
                            MediCheck AI
                        </h3>
                        <button class="close-btn" id="closeChatbot">
                            <svg viewBox="0 0 24 24" width="20" height="20" fill="white">
                                <path d="M19 6.41L17.59 5 12 10.59 6.41 5 5 6.41 10.59 12 5 17.59 6.41 19 12 13.41 17.59 19 19 17.59 13.41 12z"/>
                            </svg>
                        </button>
                    </div>
                    <div class="chatbot-messages" id="chatbotMessages"></div>
                    <div class="chatbot-input-container">
                        <input type="text" class="chatbot-input" id="chatbotInput" placeholder="Ask me anything about health..." />
                        <button class="chatbot-mic" id="micButton" title="Voice Input">
                            <svg viewBox="0 0 24 24" width="20" height="20" fill="white">
                                <path d="M12 14c1.66 0 3-1.34 3-3V5c0-1.66-1.34-3-3-3S9 3.34 9 5v6c0 1.66 1.34 3 3 3z"/>
                                <path d="M17 11c0 2.76-2.24 5-5 5s-5-2.24-5-5H5c0 3.53 2.61 6.43 6 6.92V21h2v-3.08c3.39-.49 6-3.39 6-6.92h-2z"/>
                            </svg>
                        </button>
                        <button class="chatbot-send" id="sendMessage">
                            <svg viewBox="0 0 24 24" width="20" height="20" fill="white">
                                <path d="M2.01 21L23 12 2.01 3 2 10l15 2-15 2z"/>
                            </svg>
                        </button>
                    </div>
                </div>
                <button class="chatbot-toggle" id="chatbotToggle">
                    <svg viewBox="0 0 24 24" width="30" height="30" fill="white">
                        <path d="M20 2H4c-1.1 0-2 .9-2 2v18l4-4h14c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2zm0 14H6l-2 2V4h16v12z"/>
                    </svg>
                </button>
            </div>
        `;

        document.body.insertAdjacentHTML('beforeend', widgetHTML);
    }

    attachEventListeners() {
        const toggle = document.getElementById('chatbotToggle');
        const close = document.getElementById('closeChatbot');
        const send = document.getElementById('sendMessage');
        const input = document.getElementById('chatbotInput');
        const mic = document.getElementById('micButton');

        toggle.addEventListener('click', () => this.toggleChatbot());
        close.addEventListener('click', () => this.toggleChatbot());
        send.addEventListener('click', () => this.sendMessage());
        mic.addEventListener('click', () => this.toggleVoiceRecognition());
        input.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                this.sendMessage();
            }
        });
    }

    toggleChatbot() {
        this.isOpen = !this.isOpen;
        const container = document.getElementById('chatbotContainer');
        container.classList.toggle('active', this.isOpen);

        if (this.isOpen) {
            document.getElementById('chatbotInput').focus();
        }
    }

    initializeSpeechRecognition() {
        if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
            const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            this.recognition = new SpeechRecognition();
            this.recognition.continuous = false;
            this.recognition.interimResults = false;
            this.recognition.lang = 'en-US';

            this.recognition.onstart = () => {
                this.isListening = true;
                const micButton = document.getElementById('micButton');
                micButton.classList.add('listening');
            };

            this.recognition.onresult = (event) => {
                const transcript = event.results[0][0].transcript;
                const input = document.getElementById('chatbotInput');
                input.value = transcript;
                this.sendMessage();
            };

            this.recognition.onerror = (event) => {
                console.error('Speech recognition error:', event.error);
                this.isListening = false;
                const micButton = document.getElementById('micButton');
                micButton.classList.remove('listening');

                if (event.error === 'not-allowed') {
                    this.addMessage('Microphone access denied. Please allow microphone access to use voice input.', 'bot');
                }
            };

            this.recognition.onend = () => {
                this.isListening = false;
                const micButton = document.getElementById('micButton');
                micButton.classList.remove('listening');
            };
        } else {
            console.warn('Speech recognition not supported in this browser');
            const micButton = document.getElementById('micButton');
            if (micButton) {
                micButton.style.display = 'none';
            }
        }
    }

    toggleVoiceRecognition() {
        if (!this.recognition) {
            this.addMessage('Voice recognition is not supported in your browser. Please use Chrome or Edge for voice input.', 'bot');
            return;
        }

        if (this.isListening) {
            this.recognition.stop();
        } else {
            this.recognition.start();
        }
    }

    speak(text) {
        if (!this.synthesis) {
            return;
        }

        this.synthesis.cancel();

        const utterance = new SpeechSynthesisUtterance(text);
        utterance.rate = 1;
        utterance.pitch = 1;
        utterance.volume = 1;

        const voices = this.synthesis.getVoices();
        const preferredVoice = voices.find(voice => voice.lang.includes('en'));
        if (preferredVoice) {
            utterance.voice = preferredVoice;
        }

        this.synthesis.speak(utterance);
    }

    addWelcomeMessage() {
        const welcomeMessage = `Hello! 👋 I'm MediCheck AI, your health assistant.

I can help you with:
• Health-related questions and advice
• Understanding your symptoms
• Navigating the MediCheck platform
• General wellness tips

💬 You can type or use the 🎤 microphone button to speak!

How can I assist you today?`;

        this.addMessage(welcomeMessage, 'bot');
    }

    addMessage(content, role) {
        const messagesContainer = document.getElementById('chatbotMessages');
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${role}`;

        const timestamp = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
        messageDiv.innerHTML = `
            ${this.formatMessage(content)}
            <span class="timestamp">${timestamp}</span>
        `;

        messagesContainer.appendChild(messageDiv);
        messagesContainer.scrollTop = messagesContainer.scrollHeight;

        if (role === 'user') {
            this.conversationHistory.push({ role: 'user', content: content });
        } else if (role === 'bot') {
            this.conversationHistory.push({ role: 'model', content: content });
        }
    }

    formatMessage(content) {
        return content
            .replace(/\n/g, '<br>')
            .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
            .replace(/\*(.*?)\*/g, '<em>$1</em>')
            .replace(/•/g, '•');
    }

    showTypingIndicator() {
        const messagesContainer = document.getElementById('chatbotMessages');
        const typingDiv = document.createElement('div');
        typingDiv.className = 'typing-indicator';
        typingDiv.id = 'typingIndicator';
        typingDiv.innerHTML = `
            <span></span>
            <span></span>
            <span></span>
        `;
        messagesContainer.appendChild(typingDiv);
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }

    removeTypingIndicator() {
        const typingIndicator = document.getElementById('typingIndicator');
        if (typingIndicator) {
            typingIndicator.remove();
        }
    }

    async sendMessage() {
        const input = document.getElementById('chatbotInput');
        const message = input.value.trim();

        if (!message || this.isTyping) {
            return;
        }

        this.isTyping = true;
        input.value = '';
        input.disabled = true;

        this.addMessage(message, 'user');
        this.showTypingIndicator();

        try {
            const response = await fetch('/api/chatbot', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    message: message,
                    history: this.conversationHistory
                })
            });

            const data = await response.json();

            this.removeTypingIndicator();

            if (data.error) {
                this.addMessage('Sorry, I encountered an error. Please try again.', 'bot');
            } else {
                this.addMessage(data.response, 'bot');
                this.speak(data.response);
            }
        } catch (error) {
            this.removeTypingIndicator();
            this.addMessage('Sorry, I\'m having trouble connecting. Please try again later.', 'bot');
            console.error('Chatbot error:', error);
        } finally {
            this.isTyping = false;
            input.disabled = false;
            input.focus();
        }
    }
}

// Initialize chatbot when DOM is loaded
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => {
        window.mediCheckChatbot = new MediCheckChatbot();
    });
} else {
    window.mediCheckChatbot = new MediCheckChatbot();
}
