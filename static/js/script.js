// DOM Elements
const chatMessages = document.getElementById('chatMessages');
const chatForm = document.getElementById('chatForm');
const messageInput = document.getElementById('messageInput');
const sendButton = document.getElementById('sendButton');
const typingIndicator = document.getElementById('typingIndicator');
const languageSelect = document.getElementById('languageSelect');
const video = document.getElementById('video');
const canvas = document.getElementById('canvas');
const emotionText = document.getElementById('emotionText');
const emotionLevel = document.getElementById('emotionLevel');
const confidenceText = document.getElementById('confidenceText');
const toggleCameraBtn = document.getElementById('toggleCamera');
const loadingOverlay = document.getElementById('loadingOverlay');

// State
let currentLanguage = 'en';
let isCameraOn = false;
let stream = null;
let emotionCheckInterval = null;
let lastEmotion = 'neutral';
let lastConfidence = 0;
let isProcessing = false;

// Emotion colors for UI
const emotionColors = {
    happy: '#4CAF50',
    sad: '#2196F3',
    angry: '#F44336',
    surprise: '#FFC107',
    fear: '#9C27B0',
    neutral: '#9E9E9E',
    disgust: '#8BC34A'
};

// Initialize the application
async function initApp() {
    loadLanguages();
    setupEventListeners();
    await checkCameraAccess();
}

// Set up event listeners
function setupEventListeners() {
    // Toggle camera button
    toggleCameraBtn.addEventListener('click', toggleCamera);
    
    // Handle chat form submission
    chatForm.addEventListener('submit', handleChatSubmit);
    
    // Handle language change
    languageSelect.addEventListener('change', (e) => {
        currentLanguage = e.target.value;
        updateWelcomeMessage();
    });
    
    // Handle window resize
    window.addEventListener('resize', handleResize);
}

// Check camera access and request permissions if needed
async function checkCameraAccess() {
    try {
        const stream = await navigator.mediaDevices.getUserMedia({ video: true });
        // Stop all tracks to release the camera
        stream.getTracks().forEach(track => track.stop());
        return true;
    } catch (err) {
        console.warn('Camera access denied:', err);
        toggleCameraBtn.textContent = 'Enable Camera';
        toggleCameraBtn.disabled = false;
        return false;
    }
}

function addMessage(content, isUser = false) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${isUser ? 'user' : 'bot'}`;
    
    const messageContent = document.createElement('div');
    messageContent.className = 'message-content';
    messageContent.textContent = content;
    
    messageDiv.appendChild(messageContent);
    chatMessages.appendChild(messageDiv);
    
    // Scroll to bottom
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function showTypingIndicator() {
    typingIndicator.style.display = 'block';
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function hideTypingIndicator() {
    typingIndicator.style.display = 'none';
}

function setLoading(loading) {
    sendButton.disabled = loading;
    sendButton.textContent = loading ? 'Sending...' : 'Send';
    messageInput.disabled = loading;
}

// Load available languages
async function loadLanguages() {
    try {
        const response = await fetch('/languages');
        const languages = await response.json();
        
        languageSelect.innerHTML = '';
        for (const [code, name] of Object.entries(languages)) {
            const option = document.createElement('option');
            option.value = code;
            option.textContent = name;
            languageSelect.appendChild(option);
        }
    } catch (error) {
        console.error('Error loading languages:', error);
    }
}

// Handle language change
languageSelect.addEventListener('change', (e) => {
    currentLanguage = e.target.value;
    updateWelcomeMessage();
});

// Update welcome message based on selected language
async function updateWelcomeMessage() {
    const welcomeDiv = document.querySelector('.welcome-message');
    const welcomeMessages = {
        'en': '👋 Hello! I\'m your empathetic AI companion. Feel free to share what\'s on your mind - I\'m here to listen and support you.',
        'es': '👋 ¡Hola! Soy tu compañero de IA empático. Siéntete libre de compartir lo que tienes en mente: estoy aquí para escucharte y apoyarte.',
        'fr': '👋 Bonjour ! Je suis votre compagnon IA empathique. N\'hésitez pas à partager ce qui vous préoccupe - je suis là pour vous écouter et vous soutenir.',
        'de': '👋 Hallo! Ich bin dein einfühlsamer KI-Begleiter. Teile gerne mit, was dir durch den Kopf geht - ich bin hier, um zuzuhören und dich zu unterstützen.',
        'it': '👋 Ciao! Sono il tuo compagno IA empatico. Sentiti libero di condividere quello che hai in mente - sono qui per ascoltarti e supportarti.',
        'pt': '👋 Olá! Sou seu companheiro de IA empático. Sinta-se à vontade para compartilhar o que está em sua mente - estou aqui para ouvir e apoiá-lo.',
        'ru': '👋 Привет! Я ваш эмпатичный ИИ-компаньон. Не стесняйтесь делиться тем, что у вас на уме - я здесь, чтобы слушать и поддерживать вас.',
        'ja': '👋 こんにちは！私はあなたの共感的なAIコンパニオンです。心に思うことを自由に共有してください。私はあなたの話を聞き、サポートするためにここにいます。',
        'ko': '👋 안녕하세요! 저는 당신의 공감적인 AI 동반자입니다. 마음에 있는 것을 자유롭게 공유해 주세요 - 저는 듣고 지원하기 위해 여기 있습니다.',
        'zh': '👋 你好！我是你富有同情心的AI伙伴。请随时分享你心中所想 - 我在这里倾听并支持你。',
        'ar': '👋 مرحبا! أنا رفيقك الذكي المتعاطف. لا تتردد في مشاركة ما يدور في ذهنك - أنا هنا للاستماع ودعمك.',
        'hi': '👋 नमस्ते! मैं आपका सहानुभूतिपूर्ण AI साथी हूं। बेझिझक अपने मन की बात साझा करें - मैं सुनने और आपका समर्थन करने के लिए यहां हूं।'
    };
    
    if (welcomeMessages[currentLanguage]) {
        welcomeDiv.textContent = welcomeMessages[currentLanguage];
    }
}

async function sendMessage(message) {
    try {
        console.log('Sending message:', { message, language: currentLanguage });
        const response = await fetch('/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Accept': 'application/json'
            },
            body: JSON.stringify({ 
                message: message,
                language: currentLanguage 
            })
        });

        console.log('Response status:', response.status);
        
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            console.error('Error response:', errorData);
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data = await response.json();
        console.log('Response data:', data);
        return data.response || data.message || "I'm not sure how to respond to that.";
    } catch (error) {
        console.error('Error details:', {
            name: error.name,
            message: error.message,
            stack: error.stack
        });
        
        const errorMessages = {
            'en': `I'm sorry, I'm having trouble connecting right now (${error.message}). Please try again.`,
            'es': `Lo siento, tengo problemas para conectarme ahora (${error.message}). Por favor, inténtalo de nuevo.`,
            'fr': `Je suis désolé, j'ai des difficultés à me connecter maintenant (${error.message}). Veuillez réessayer.`,
            'de': `Es tut mir leid, ich habe gerade Verbindungsprobleme (${error.message}). Bitte versuchen Sie es erneut.`,
            'it': `Mi dispiace, sto avendo problemi di connessione ora (${error.message}). Per favore riprova.`,
            'pt': `Desculpe, estou tendo problemas de conexão agora (${error.message}). Por favor, tente novamente.`,
            'ru': `Извините, у меня проблемы с подключением (${error.message}). Пожалуйста, попробуйте еще раз.`,
            'ja': `申し訳ありませんが、現在接続に問題があります (${error.message})。もう一度お試しください。`,
            'ko': `죄송합니다. 지금 연결에 문제가 있습니다 (${error.message}). 다시 시도해 주세요.`,
            'zh': `抱歉，我现在连接有问题 (${error.message})。请再试一次。`,
            'ar': `آسف، أواجه مشكلة في الاتصال الآن (${error.message}). يرجى المحاولة مرة أخرى.`,
            'hi': `क्षमा करें, मुझे अभी कनेक्ट करने में समस्या हो रही है (${error.message})। कृपया पुनः प्रयास करें।`
        };
        return errorMessages[currentLanguage] || errorMessages['en'];
    }
}

chatForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const message = messageInput.value.trim();
    if (!message) return;

    try {
        // Add user message
        addMessage(message, true);
        messageInput.value = '';
        
        // Show loading state
        setLoading(true);
        showTypingIndicator();

        // Send message and get response
        const response = await sendMessage(message);
        
        // Add bot response
        addMessage(response, false);
    } catch (error) {
        console.error('Error sending message:', error);
        addMessage("I'm having trouble connecting to the server. Please try again.", false);
    } finally {
        // Always clean up
        hideTypingIndicator();
        setLoading(false);
        messageInput.focus();
    }
});

// Initialize when page loads
window.addEventListener('load', async () => {
    await loadLanguages();
    messageInput.focus();
});

// Handle Enter key
messageInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        chatForm.dispatchEvent(new Event('submit'));
    }
});

// Speech to Text functionality using Web Speech API
const recordButton = document.getElementById('recordButton');
let recognition;
let isRecording = false;

// Check if Web Speech API is supported
if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    recognition = new SpeechRecognition();
    
    recognition.continuous = false;
    recognition.interimResults = false;
    recognition.lang = 'en-US';
    
    recognition.onstart = function() {
        console.log('Speech recognition started');
        recordButton.classList.add('recording');
        isRecording = true;
    };
    
    recognition.onresult = function(event) {
        const transcript = event.results[0][0].transcript;
        console.log('Recognized text:', transcript);
        messageInput.value = transcript;
        messageInput.focus();
    };
    
    recognition.onerror = function(event) {
        console.error('Speech recognition error:', event.error);
        recordButton.classList.remove('recording');
        isRecording = false;
        
        let errorMessage = 'Speech recognition error: ';
        switch(event.error) {
            case 'no-speech':
                errorMessage += 'No speech detected. Please try again.';
                break;
            case 'audio-capture':
                errorMessage += 'No microphone found. Please check your microphone.';
                break;
            case 'not-allowed':
                errorMessage += 'Microphone permission denied. Please allow microphone access.';
                break;
            default:
                errorMessage += event.error;
        }
        alert(errorMessage);
    };
    
    recognition.onend = function() {
        console.log('Speech recognition ended');
        recordButton.classList.remove('recording');
        isRecording = false;
        messageInput.placeholder = 'Type your message...';
        // Auto-submit if we have text
        if (messageInput.value.trim()) {
            chatForm.dispatchEvent(new Event('submit'));
        }
    };
} else {
    console.warn('Web Speech API not supported in this browser');
    recordButton.style.display = 'none';
}

// Toggle speech recognition
recordButton.addEventListener('click', function(e) {
    e.preventDefault();
    
    if (!recognition) {
        alert('Speech recognition not supported in this browser. Please use Chrome, Edge, or Safari.');
        return;
    }
    
    if (isRecording) {
        recognition.stop();
        return;
    }
    
    try {
        recognition.start();
        messageInput.placeholder = 'Listening...';
    } catch (error) {
        console.error('Error starting speech recognition:', error);
        alert('Error accessing microphone. Please ensure you have granted microphone permissions.');
    }
    
    if (isRecording) {
        recognition.stop();
    } else {
        recognition.start();
    }
});
