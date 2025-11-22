# Empathetic AI Companion - Web Frontend

A beautiful web interface for your empathetic chatbot powered by Google's Gemini AI.

## Features

- 🎨 Modern, responsive chat interface
- 💬 Real-time messaging with typing indicators
- 🤗 Empathetic AI responses using Gemini 2.5 Flash Lite
- 📱 Mobile-friendly design
- ⚡ Fast and lightweight

## Setup Instructions

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the Application**
   ```bash
   python app.py
   ```

3. **Open Your Browser**
   Navigate to: `http://localhost:5000`

## Files Structure

- `app.py` - Flask web server and API endpoints
- `main.py` - Original command-line chatbot (still functional)
- `templates/index.html` - Web interface with embedded CSS and JavaScript
- `requirements.txt` - Python dependencies

## API Endpoints

- `GET /` - Serves the chat interface
- `POST /chat` - Handles chat messages (JSON API)

## Usage

Simply type your message in the input field and press Enter or click Send. The AI will respond with empathetic and supportive messages.

## Security Note

Remember to keep your Google AI API key secure and consider using environment variables in production.
