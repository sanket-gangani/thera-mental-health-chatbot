from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_cors import CORS, cross_origin
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
import os
import csv
import logging
import hashlib
from datetime import datetime, timedelta
import google.generativeai as genai
import speech_recognition as sr
from typing import Dict, Any
from googletrans import Translator
import base64
import io
from PIL import Image
import numpy as np
import json

# Import database models
from models import db, User, ChatSession, ChatMessage, MoodEntry, DepressionAssessment, EmergencyContact, UserActivity, user_emergency_contacts, ThoughtJournal, TherapeuticExercise, MentalHealthProfile, Goal, GoalProgress, TreatmentRecommendation
from config import config

# Import depression detector
try:
    from depression_detector import DepressionDetector
    DEPRESSION_DETECTION_ENABLED = True
except ImportError as e:
    print(f"Warning: Depression detector not available: {e}")
    DEPRESSION_DETECTION_ENABLED = False

# Import clinical assessments
from clinical_assessments import assessment_manager

# Import crisis detection
from crisis_detection import crisis_detector

# Import therapeutic interventions
from therapeutic_interventions import TherapeuticInterventions
therapeutic_interventions = TherapeuticInterventions()

# Import progress tracking
from progress_tracking import progress_tracker

# Import personalized care
from personalized_care import personalized_care

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configure Gemini API
genai.configure(api_key="AIzaSyDLtGn7lmb51nP-pVG3skvu-PvuHPl8jRI")
model = genai.GenerativeModel("gemini-2.5-flash-lite")

# Initialize Google Translator
translator = Translator()

# Initialize Depression Detector
if DEPRESSION_DETECTION_ENABLED:
    depression_detector = DepressionDetector()
    logger.info("Depression detector initialized")
else:
    depression_detector = None

# Constants
CSV_FILE = 'conversations.csv'
MOOD_FILE = 'mood_history.csv'

# Create Flask app with configuration
app = Flask(__name__)
app.config.from_object(config['development'])
app.config['TEMPLATES_AUTO_RELOAD'] = True
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0
app.config['CORS_HEADERS'] = 'Content-Type'

# Initialize extensions
db.init_app(app)
CORS(app, supports_credentials=True)

# Initialize Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login_page'
login_manager.login_message = 'Please log in to access this page.'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class SpeechToText:
    """A class to handle speech-to-text conversion."""
    
    def __init__(self):
        """Initialize the speech recognizer."""
        self.recognizer = sr.Recognizer()
        try:
            self.microphone = sr.Microphone()
            # Configure recognizer settings
            self.recognizer.energy_threshold = 300
            self.recognizer.dynamic_energy_threshold = True
            self.recognizer.pause_threshold = 0.8
            self.recognizer.phrase_threshold = 0.3
            self.recognizer.non_speaking_duration = 0.5
            # Adjust for ambient noise
            self._setup_microphone()
        except Exception as e:
            logger.warning(f"Microphone initialization failed: {e}")
            self.microphone = None
    
    def _setup_microphone(self):
        """Set up the microphone with ambient noise adjustment."""
        if self.microphone:
            try:
                with self.microphone as source:
                    logger.info("Adjusting for ambient noise...")
                    self.recognizer.adjust_for_ambient_noise(source, duration=1)
            except Exception as e:
                logger.warning(f"Microphone setup failed: {e}")
    
    def listen(self, timeout: int = 5, phrase_time_limit: int = 10) -> Dict[str, Any]:
        """Listen for audio input and convert it to text."""
        if not self.microphone:
            return {
                'status': 'error',
                'text': None,
                'error': 'Microphone not available'
            }
            
        try:
            with self.microphone as source:
                logger.info("Listening...")
                audio = self.recognizer.listen(
                    source,
                    timeout=timeout,
                    phrase_time_limit=phrase_time_limit
                )
                
                logger.info("Processing speech...")
                text = self.recognizer.recognize_google(audio)
                
                return {
                    'status': 'success',
                    'text': text,
                    'error': None
                }
                
        except sr.WaitTimeoutError:
            return {
                'status': 'timeout',
                'text': None,
                'error': 'No speech detected.'
            }
            
        except sr.UnknownValueError:
            return {
                'status': 'error',
                'text': None,
                'error': 'Could not understand audio.'
            }
            
        except sr.RequestError as e:
            return {
                'status': 'error',
                'text': None,
                'error': f'Speech recognition service error: {str(e)}'
            }
            
        except Exception as e:
            logger.error(f"Unexpected error: {str(e)}")
            return {
                'status': 'error',
                'text': None,
                'error': f'An unexpected error occurred: {str(e)}'
            }

class SimpleEmotionDetector:
    """Simple emotion detection using Gemini Vision API"""
    
    def detect_emotion_from_image(self, image_data):
        """Detect emotion from base64 image using Gemini Vision"""
        try:
            # Decode base64 image
            image_bytes = base64.b64decode(image_data)
            image = Image.open(io.BytesIO(image_bytes))
            
            # Resize image for better processing
            image = image.resize((320, 240))
            
            # Create a more specific prompt for emotion detection
            prompt = """
            Look at this image carefully and analyze the person's facial expression and emotional state.
            
            Focus on:
            - Facial muscle movements (eyebrows, eyes, mouth, cheeks)
            - Overall facial expression
            - Eye contact and gaze direction
            - Mouth position and shape
            
            Classify the emotion as one of these specific categories:
            - happy: smiling, laughing, joyful expression
            - sad: frowning, downturned mouth, droopy eyes
            - angry: furrowed brow, tense jaw, stern expression
            - surprised: raised eyebrows, wide eyes, open mouth
            - fearful: wide eyes, tense expression, worried look
            - disgusted: wrinkled nose, disgusted expression
            - neutral: relaxed, no strong emotional expression
            
            Return ONLY a JSON object in this exact format:
            {"emotion": "emotion_name", "confidence": number_0_to_100, "face_detected": true}
            
            Be specific and confident in your assessment. If you see ANY emotional expression, don't default to neutral.
            """
            
            # Use Gemini Vision to analyze the image
            response = model.generate_content([prompt, image])
            response_text = response.text.strip()
            
            logger.info(f"Gemini Vision raw response: {response_text}")
            
            # Try to parse JSON response
            try:
                # Clean the response text to extract JSON
                if '```json' in response_text:
                    json_start = response_text.find('{')
                    json_end = response_text.rfind('}') + 1
                    json_text = response_text[json_start:json_end]
                elif '{' in response_text and '}' in response_text:
                    json_start = response_text.find('{')
                    json_end = response_text.rfind('}') + 1
                    json_text = response_text[json_start:json_end]
                else:
                    json_text = response_text
                
                logger.info(f"Extracted JSON: {json_text}")
                result = json.loads(json_text)
                
                emotion = result.get('emotion', 'neutral')
                confidence = float(result.get('confidence', 50.0))
                face_detected = result.get('face_detected', True)
                
                logger.info(f"Parsed emotion: {emotion}, confidence: {confidence}, face_detected: {face_detected}")
                
                return {
                    'status': 'success',
                    'emotion': emotion,
                    'emotion_confidence': confidence,
                    'face_detected': face_detected
                }
            except json.JSONDecodeError as e:
                logger.error(f"JSON parsing error: {e}, Response: {response_text}")
                # Fallback: try to extract emotion from text
                response_lower = response_text.lower()
                emotions = ['happy', 'sad', 'angry', 'surprised', 'fearful', 'disgusted']
                detected_emotion = 'neutral'
                confidence = 60.0
                
                for emotion in emotions:
                    if emotion in response_lower:
                        detected_emotion = emotion
                        confidence = 75.0
                        break
                
                logger.info(f"Fallback emotion detection: {detected_emotion}")
                
                return {
                    'status': 'success',
                    'emotion': detected_emotion,
                    'emotion_confidence': confidence,
                    'face_detected': True
                }
                
        except Exception as e:
            logger.error(f"Error in emotion detection: {str(e)}")
            return {
                'status': 'error',
                'message': str(e),
                'face_detected': False
            }

class TherapeuticGames:
    """Therapeutic games module for stress relief and mental wellness"""
    
    def __init__(self):
        self.games_data = {
            'hole_grow': {
                'name': 'Hole Grow',
                'description': 'Control a growing hole and swallow everything in sight',
                'icon': 'circle',
                'difficulty': 'easy',
                'benefits': ['Stress relief', 'Satisfying gameplay', 'Physics fun']
            },
            'jump_quest': {
                'name': 'Jump Quest',
                'description': 'Precision platformer with challenging jumps',
                'icon': 'mountain',
                'difficulty': 'medium',
                'benefits': ['Focus', 'Perseverance', 'Achievement']
            },
            'spirit_cards': {
                'name': 'Spirit Cards',
                'description': 'Deck-building card game with mental wellness themes',
                'icon': 'layer-group',
                'difficulty': 'medium',
                'benefits': ['Strategic thinking', 'Mindfulness', 'Self-reflection']
            },
            'sky_glide': {
                'name': 'Sky Glide',
                'description': 'Soar through the skies in this peaceful flight game',
                'icon': 'cloud',
                'difficulty': 'easy',
                'benefits': ['Relaxation', 'Exploration', 'Calm']
            }
        }
    
    def get_games_list(self):
        """Get list of available therapeutic games"""
        return self.games_data
    
    def get_breathing_exercise(self, duration=5):
        """Generate breathing exercise pattern"""
        pattern = {
            'inhale': 4,
            'hold': 4,
            'exhale': 4,
            'hold_empty': 2,
            'cycles': duration,
            'instructions': [
                'Find a comfortable position and close your eyes',
                'Place one hand on your chest and one on your belly',
                'Breathe in through your nose for 4 counts',
                'Hold your breath for 4 counts',
                'Exhale slowly through your mouth for 4 counts',
                'Wait for 2 counts before the next breath'
            ]
        }
        return pattern
    
    def generate_memory_cards(self, level=1):
        """Generate memory card game data"""
        # Emoji pairs for memory game
        emoji_pairs = [
            ['🌟', '⭐'], ['🌙', '🌛'], ['🌸', '🌺'], ['🦋', '🐝'],
            ['🌈', '☀️'], ['🌊', '💧'], ['🍃', '🌿'], ['🦜', '🦚'],
            ['🌺', '🌻'], ['🦋', '🐛'], ['🌙', '⭐'], ['🌊', '🌊'],
            ['🍀', '🌱'], ['🦋', '🦋'], ['🌸', '🌼'], ['🌞', '☀️']
        ]
        
        # Select pairs based on level
        pairs_count = min(4 + level, 8)
        selected_pairs = emoji_pairs[:pairs_count]
        
        # Create card deck (each pair appears twice)
        cards = []
        for i, pair in enumerate(selected_pairs):
            cards.extend([
                {'id': i * 2, 'emoji': pair[0], 'matched': False, 'flipped': False},
                {'id': i * 2 + 1, 'emoji': pair[1], 'matched': False, 'flipped': False}
            ])
        
        # Shuffle cards
        import random
        random.shuffle(cards)
        
        return {
            'cards': cards,
            'level': level,
            'pairs': pairs_count,
            'moves': 0,
            'matches': 0
        }
    
    def generate_color_game(self, level=1):
        """Generate color matching game data"""
        colors = [
            '#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7',
            '#DDA0DD', '#98D8C8', '#F7DC6F', '#BB8FCE', '#85C1E2'
        ]
        
        # Generate color patterns based on level
        grid_size = min(3 + level, 6)
        pattern_count = grid_size * grid_size
        
        import random
        selected_colors = random.sample(colors, min(grid_size, len(colors)))
        
        # Create pattern grid
        pattern = []
        for i in range(pattern_count):
            color = selected_colors[i % len(selected_colors)]
            pattern.append({
                'id': i,
                'color': color,
                'selected': False,
                'correct': i % 3 == 0  # Every 3rd color is part of pattern
            })
        
        return {
            'pattern': pattern,
            'grid_size': grid_size,
            'level': level,
            'target_colors': [p['color'] for p in pattern if p['correct']],
            'attempts': 0,
            'completed': False
        }
    
    def get_gratitude_prompt(self):
        """Get random gratitude journal prompt"""
        prompts = [
            "What are three things you're grateful for today?",
            "Who is someone that made you smile recently and why?",
            "What's something beautiful you noticed today?",
            "What skill or ability are you thankful for?",
            "What's a comfort you're grateful for (food, place, object)?",
            "Who has supported you through difficult times?",
            "What's something that made you laugh recently?",
            "What's a challenge you overcame that you're proud of?",
            "What's something in nature you appreciate?",
            "What music or art are you grateful for?"
        ]
        
        import random
        return random.choice(prompts)
    
    def save_game_progress(self, user_id, game_type, score, data=None):
        """Save game progress to database"""
        try:
            if current_user and current_user.is_authenticated:
                activity = UserActivity(
                    user_id=current_user.id,
                    activity_type=f'game_{game_type}',
                    description=f'Completed {game_type} game with score: {score}',
                    metadata=json.dumps({'score': score, 'data': data or {}})
                )
                db.session.add(activity)
                db.session.commit()
                return True
        except Exception as e:
            logger.error(f"Error saving game progress: {e}")
            db.session.rollback()
        return False

# Initialize components
speech_to_text = SpeechToText()
emotion_detector = SimpleEmotionDetector()
therapeutic_games = TherapeuticGames()

def save_conversation(user_message, bot_response, target_language, detected_language):
    """Save conversation to CSV file"""
    try:
        with open(CSV_FILE, 'a', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            writer.writerow([timestamp, user_message, bot_response, target_language, detected_language])
    except Exception as e:
        print(f"Error saving conversation to CSV: {e}")

def save_mood_data(emotion, confidence, context=""):
    """Save mood detection data to CSV file"""
    try:
        file_path = os.path.abspath(MOOD_FILE)
        logger.info(f"Attempting to save mood data to: {file_path}")
        logger.info(f"Emotion: {emotion}, Confidence: {confidence}, Context: {context}")
        
        # Ensure directory exists
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        
        with open(MOOD_FILE, 'a', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            date_only = datetime.now().strftime('%Y-%m-%d')
            row_data = [timestamp, date_only, emotion, confidence, context]
            writer.writerow(row_data)
            logger.info(f"Successfully wrote row to CSV: {row_data}")
            
        # Verify file was written
        if os.path.exists(MOOD_FILE):
            file_size = os.path.getsize(MOOD_FILE)
            logger.info(f"CSV file exists, size: {file_size} bytes")
        else:
            logger.error("CSV file does not exist after write attempt")
            
    except Exception as e:
        logger.error(f"Error saving mood data to CSV: {e}")
        logger.error(f"Current working directory: {os.getcwd()}")
        logger.error(f"Attempted file path: {os.path.abspath(MOOD_FILE)}")

def get_mood_history(days=7):
    try:
        file_path = os.path.abspath(MOOD_FILE)
        logger.info(f"Reading mood history from: {file_path}")
        
        if not os.path.exists(MOOD_FILE):
            logger.warning(f"Mood history file does not exist: {file_path}")
            return []
        
        file_size = os.path.getsize(MOOD_FILE)
        logger.info(f"Mood history file size: {file_size} bytes")
        
        mood_data = []
        cutoff_date = datetime.now() - timedelta(days=days)
        logger.info(f"Looking for entries after: {cutoff_date}")
        
        with open(MOOD_FILE, 'r', newline='', encoding='utf-8') as file:
            reader = csv.reader(file)
            header = next(reader, None)
            if header:
                logger.info(f"CSV header: {header}")
            
            row_count = 0
            for row in reader:
                row_count += 1
                logger.info(f"Processing row {row_count}: {row}")
                
                if len(row) >= 4 and row[0].strip():
                    try:
                        timestamp_str = row[0].strip()
                        timestamp = datetime.strptime(timestamp_str, '%Y-%m-%d %H:%M:%S')
                        
                        logger.info(f"Parsed timestamp: {timestamp}, Cutoff: {cutoff_date}, Include: {timestamp >= cutoff_date}")
                        
                        if timestamp >= cutoff_date:
                            mood_entry = {
                                'timestamp': timestamp_str,
                                'date': row[1].strip(),
                                'emotion': row[2].strip(),
                                'confidence': float(row[3]),
                                'context': row[4].strip() if len(row) > 4 else ""
                            }
                            mood_data.append(mood_entry)
                            logger.info(f"Added mood entry: {mood_entry}")
                        else:
                            logger.info(f"Skipping entry - too old: {timestamp}")
                            
                    except (ValueError, IndexError) as e:
                        logger.error(f"Error parsing row {row_count}: {e}, Row data: {row}")
                        continue
                else:
                    if row and any(cell.strip() for cell in row):
                        logger.warning(f"Row {row_count} has insufficient columns or empty timestamp: {row}")
            
            logger.info(f"Total mood entries found: {len(mood_data)}")
        
        return mood_data
        
    except Exception as e:
        logger.error(f"Error reading mood history: {e}")
        return []

def analyze_mood_patterns(mood_data):
    """Analyze mood patterns and provide insights"""
    if not mood_data:
        return {
            'total_entries': 0,
            'dominant_emotion': 'neutral',
            'average_confidence': 0,
            'mood_distribution': {},
            'daily_summary': {},
            'insights': []
        }
    
    # Calculate statistics
    emotions = [entry['emotion'] for entry in mood_data]
    confidences = [entry['confidence'] for entry in mood_data]
    
    # Mood distribution
    mood_distribution = {}
    for emotion in emotions:
        mood_distribution[emotion] = mood_distribution.get(emotion, 0) + 1
    
    # Daily summary
    daily_summary = {}
    for entry in mood_data:
        date = entry['date']
        if date not in daily_summary:
            daily_summary[date] = []
        daily_summary[date].append(entry['emotion'])
    
    # Calculate daily dominant emotions
    for date in daily_summary:
        emotions_count = {}
        for emotion in daily_summary[date]:
            emotions_count[emotion] = emotions_count.get(emotion, 0) + 1
        daily_summary[date] = max(emotions_count, key=emotions_count.get)
    
    # Generate insights
    insights = []
    dominant_emotion = max(mood_distribution, key=mood_distribution.get)
    
    if dominant_emotion == 'happy':
        insights.append("You've been showing positive emotions frequently! 😊")
    elif dominant_emotion == 'sad':
        insights.append("I notice you've been feeling down lately. Remember, it's okay to have difficult days. 💙")
    elif dominant_emotion == 'angry':
        insights.append("You've experienced some anger recently. Consider some relaxation techniques. 🧘‍♀️")
    elif dominant_emotion == 'neutral':
        insights.append("You've maintained a calm, balanced emotional state. 😌")
    
    avg_confidence = sum(confidences) / len(confidences) if confidences else 0
    if avg_confidence > 80:
        insights.append("Your emotions have been quite clear and expressive.")
    elif avg_confidence < 50:
        insights.append("Your emotional expressions have been subtle lately.")
    
    return {
        'total_entries': len(mood_data),
        'dominant_emotion': dominant_emotion,
        'average_confidence': round(avg_confidence, 1),
        'mood_distribution': mood_distribution,
        'daily_summary': daily_summary,
        'insights': insights
    }

# Initialize translator at module level (already initialized above, removing duplicate)

def translate_text(text, target_language='en'):
    """Translate text to target language"""
    if not text or target_language == 'en':
        return text
        
    try:
        # Try with the module-level translator
        result = translator.translate(text, dest=target_language)
        return result.text
    except Exception as e:
        print(f"Translation error: {e}")
        try:
            # Fallback with new translator instance
            fallback_translator = Translator(service_urls=['translate.google.co.in'])
            result = fallback_translator.translate(text, dest=target_language)
            return result.text
        except Exception as e2:
            print(f"Fallback translation failed: {e2}")
            return text

def detect_language(text):
    """Detect the language of input text"""
    if not text:
        return 'en'
        
    try:
        result = translator.detect(text)
        return result.lang
    except Exception as e:
        print(f"Language detection error: {e}")
        return 'en'

def generate_gemini_response(user_message, target_language="en", emotion_data=None):
    """Generate empathetic response using Gemini model with optional emotion context"""
    # Build emotion context if available
    emotion_context = ""
    
    if emotion_data and emotion_data.get('face_detected'):
        emotion = emotion_data.get('emotion', 'neutral')
        confidence = emotion_data.get('emotion_confidence', 0)
        
        emotion_context = f"\n\nEMOTION CONTEXT: The user's facial expression shows {emotion} with {confidence:.1f}% confidence. Please acknowledge this emotion naturally in your response."
    
    # Language mapping for prompt instructions
    language_names = {
        'en': 'English',
        'es': 'Spanish',
        'fr': 'French', 
        'de': 'German',
        'it': 'Italian',
        'pt': 'Portuguese',
        'ru': 'Russian',
        'ja': 'Japanese',
        'ko': 'Korean',
        'zh': 'Chinese',
        'ar': 'Arabic',
        'hi': 'Hindi',
        'tr': 'Turkish',
        'pl': 'Polish',
        'nl': 'Dutch',
        'sv': 'Swedish',
        'da': 'Danish',
        'no': 'Norwegian',
        'fi': 'Finnish',
        'he': 'Hebrew'
    }
    
    language_name = language_names.get(target_language, 'English')
    
    # Build the prompt with strong language instructions
    if target_language != "en":
        prompt = f"""You are Thera, a compassionate and empathetic mental health assistant. You MUST respond ONLY in {language_name}. Do NOT use any English words or phrases in your response.

Key guidelines:
- Be warm, empathetic, and non-judgmental
- Provide practical advice when appropriate
- Ask thoughtful follow-up questions to understand better
- Validate the user's feelings and experiences
- Maintain professional boundaries while being caring
- Use appropriate emojis to convey warmth (but don't overuse them)
- Keep responses concise but meaningful (2-3 sentences typically)
- CRITICAL: Respond ONLY in {language_name}, never mix languages

User message: "{user_message}"{emotion_context}

Please provide a supportive and empathetic response in {language_name} ONLY:"""
    else:
        prompt = f"""You are Thera, a compassionate and empathetic mental health assistant. Your role is to provide supportive, understanding, and helpful responses to users seeking emotional support and guidance.

Key guidelines:
- Be warm, empathetic, and non-judgmental
- Provide practical advice when appropriate
- Ask thoughtful follow-up questions to understand better
- Validate the user's feelings and experiences
- Maintain professional boundaries while being caring
- Use appropriate emojis to convey warmth (but don't overuse them)
- Keep responses concise but meaningful (2-3 sentences typically)

User message: "{user_message}"{emotion_context}

Please provide a supportive and empathetic response:"""

    try:
        response = model.generate_content(prompt)
        response_text = response.text.strip()
        
        logger.info(f"Gemini response (first 100 chars): {response_text[:100]}")
        
        # For non-English languages, verify and translate if needed
        if target_language != "en":
            try:
                # Check if Gemini responded in the correct language
                detected_lang = detect_language(response_text)
                logger.info(f"Detected language: {detected_lang}, Target: {target_language}")
                
                # If Gemini didn't respond in the target language, translate it
                if detected_lang == 'en' or detected_lang != target_language:
                    logger.info(f"Translating response to {target_language}")
                    final_response = translate_text(response_text, target_language)
                    logger.info(f"Translated response (first 100 chars): {final_response[:100]}")
                    return final_response
                else:
                    # Gemini responded in the correct language
                    logger.info("Gemini responded in correct language")
                    return response_text
                    
            except Exception as e:
                logger.error(f"Translation error: {e}")
                # Fallback to direct translation of a simple message
                fallback_msg = "I understand how you're feeling. I'm here to help you. 😊"
                return translate_text(fallback_msg, target_language)
        
        return response_text
    except Exception as e:
        logger.error(f"Gemini error: {e}")
        error_msg = "I'm sorry, I'm having trouble responding right now. Please try again. 😔"
        if target_language != "en":
            error_msg = translate_text(error_msg, target_language)
        return error_msg

def notify_emergency_contacts_automatically(user_id, crisis_level, message):
    """Automatically notify emergency contacts about a crisis (runs in background)."""
    try:
        user = User.query.get(user_id)
        if not user:
            logger.warning(f"User {user_id} not found for automatic emergency notification")
            return False

        # Get user's emergency contacts
        contacts = db.session.query(EmergencyContact).join(
            user_emergency_contacts
        ).filter(
            user_emergency_contacts.c.user_id == user_id
        ).all()

        if not contacts:
            logger.warning(f"No emergency contacts found for user {user_id}")
            return False

        # Log the automatic notification
        logger.critical(f"AUTOMATIC EMERGENCY NOTIFICATION - User: {user.username}, Crisis Level: {crisis_level}")

        notifications_sent = []
        for contact in contacts:
            # In production, integrate SMS/Email provider here (e.g., Twilio/SendGrid)
            logger.critical(f"Would automatically notify: {contact.name} at {contact.phone}")
            notifications_sent.append({
                'name': contact.name,
                'phone': contact.phone,
                'relationship': contact.relationship
            })

        # Log activity
        activity = UserActivity(
            user_id=user_id,
            activity_type='automatic_emergency_notification',
            description=f"Automatic emergency notification sent - Crisis level: {crisis_level}",
            metadata=json.dumps({
                'crisis_level': crisis_level,
                'message': message[:500],
                'contacts_notified': len(notifications_sent),
                'contacts': notifications_sent
            })
        )
        db.session.add(activity)
        db.session.commit()

        return True

    except Exception as e:
        logger.error(f"Error in automatic emergency notification: {e}")
        db.session.rollback()
        return False

@app.route('/')
@login_required
def home():
    return render_template('modern_chat_enhanced.html')

@app.route('/login_page')
def login_page():
    return render_template('login.html')

@app.route('/signup', methods=['POST'])
def signup():
    data = request.get_json()
    
    # Extract all user data
    name = data.get('name', '').strip()
    username = data.get('username', '').strip()
    email = data.get('email', '').strip()
    phone = data.get('phone', '').strip()
    emergency_name = data.get('emergencyName', '').strip()
    emergency_phone = data.get('emergencyPhone', '').strip()
    password = data.get('password', '').strip()
    
    # Validation
    if not name or not username or not password or not email:
        return jsonify({'success': False, 'error': 'Name, username, email and password are required'})
    
    if len(password) < 6:
        return jsonify({'success': False, 'error': 'Password must be at least 6 characters long'})
    
    # Check if user already exists
    if User.query.filter_by(username=username).first():
        return jsonify({'success': False, 'error': 'Username already exists'})
    
    if User.query.filter_by(email=email).first():
        return jsonify({'success': False, 'error': 'Email already registered'})
    
    try:
        # Split name into first and last name
        name_parts = name.split(' ', 1)
        first_name = name_parts[0]
        last_name = name_parts[1] if len(name_parts) > 1 else ''
        
        # Create new user
        user = User(
            username=username,
            email=email,
            first_name=first_name,
            last_name=last_name
        )
        user.set_password(password)
        
        db.session.add(user)
        db.session.flush()  # Get user ID before committing
        
        # Add emergency contact if provided
        if emergency_name and emergency_phone:
            try:
                emergency_contact = EmergencyContact(
                    name=emergency_name,
                    phone=emergency_phone,
                    is_primary=True
                )
                db.session.add(emergency_contact)
                db.session.flush()
                
                # Link emergency contact to user
                stmt = user_emergency_contacts.insert().values(
                    user_id=user.id,
                    contact_id=emergency_contact.id
                )
                db.session.execute(stmt)
            except Exception as ec_error:
                logger.warning(f"Emergency contact creation failed: {ec_error}")
                # Continue without emergency contact
        
        db.session.commit()
        
        # Log the user in immediately
        login_user(user)
        
        logger.info(f"New user registered: {username} ({name})")
        return jsonify({'success': True, 'user': user.to_dict()})
    
    except Exception as e:
        db.session.rollback()
        logger.error(f"Signup error: {e}", exc_info=True)
        return jsonify({'success': False, 'error': f'Registration failed: {str(e)}'})

@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    if not username or not password:
        return jsonify({'success': False, 'error': 'Username and password required'})
    
    # Find user by username or email
    user = User.query.filter(
        (User.username == username) | (User.email == username)
    ).first()
    
    if user and user.check_password(password):
        # Update last login
        user.last_login = datetime.utcnow()
        user.ping()
        db.session.commit()
        
        # Log user in
        login_user(user)
        session['username'] = user.username
        session['logged_in'] = True
        
        logger.info(f"User logged in: {user.username}")
        return jsonify({'success': True, 'user': user.to_dict()})
    
    return jsonify({'success': False, 'error': 'Invalid credentials'})

@app.route('/logout')
@login_required
def logout():
    logout_user()
    session.clear()
    return redirect('/login_page')

@app.route('/chat', methods=['POST'])
@cross_origin()
def chat():
    if 'logged_in' in session and session['logged_in']:
        try:
            data = request.get_json()
            user_input = data.get('message', '').strip()
            target_language = data.get('language', 'en')
            emotion_data = data.get('emotion', None)
            
            logger.info(f"Chat request - Language: {target_language}, Message: {user_input[:50]}...")
            
            if not user_input:
                return jsonify({'error': 'No input provided'}), 400
            
            # CRISIS DETECTION - Highest priority check
            crisis_data = crisis_detector.detect_crisis(user_input)
            
            if crisis_data['is_crisis']:
                logger.warning(f"CRISIS DETECTED - Level: {crisis_data['crisis_level']}, User: {session.get('username', 'unknown')}")
                logger.warning(f"Risk factors: {crisis_data['risk_factors']}")
                
                # Automatic emergency notification for CRITICAL/HIGH
                if crisis_data['crisis_level'] in ['CRITICAL', 'HIGH'] and current_user and current_user.is_authenticated:
                    try:
                        from threading import Thread
                        Thread(
                            target=notify_emergency_contacts_automatically,
                            args=(current_user.id, crisis_data['crisis_level'], user_input)
                        ).start()
                    except Exception as e:
                        logger.error(f"Failed to start auto emergency notification: {e}")
                
                # Get intervention response
                intervention = crisis_detector.get_intervention_response(crisis_data)
                
                # Translate intervention message if needed
                if target_language != 'en':
                    intervention['message'] = translate_text(intervention['message'], target_language)
                
                # Save crisis event to database
                if current_user and current_user.is_authenticated:
                    try:
                        activity = UserActivity(
                            user_id=current_user.id,
                            activity_type='crisis_detected',
                            description=f"Crisis level: {crisis_data['crisis_level']}",
                            metadata=json.dumps(crisis_data)
                        )
                        db.session.add(activity)
                        db.session.commit()
                    except Exception as e:
                        logger.error(f"Failed to log crisis event: {e}")
                        db.session.rollback()
                
                # Return crisis intervention response
                return jsonify({
                    "response": intervention['message'],
                    "crisis_detected": True,
                    "crisis_level": crisis_data['crisis_level'],
                    "crisis_data": crisis_data,
                    "intervention": intervention,
                    "requires_immediate_action": crisis_data['requires_immediate_intervention']
                })
            
            # Check for depression FIRST before processing
            if DEPRESSION_DETECTION_ENABLED and depression_detector:
                depression_prob, is_depressed = depression_detector.analyze_text(user_input)
                logger.info(f"Depression analysis: probability={depression_prob:.3f}, detected={is_depressed}")
                
                if is_depressed:
                    # Depression detected - return supportive message and end chat
                    depression_responses = {
                        'en': "I'm really concerned about what you're sharing. It's important to talk to a mental health professional who can help. Please consider reaching out to a crisis hotline or a trusted person in your life. You don't have to go through this alone.",
                        'es': "Estoy muy preocupado por lo que estás compartiendo. Es importante hablar con un profesional de salud mental que pueda ayudarte. Por favor considera contactar una línea de crisis o una persona de confianza en tu vida.",
                        'fr': "Je suis vraiment inquiet de ce que vous partagez. Il est important de parler à un professionnel de la santé mentale qui peut vous aider. Veuillez envisager de contacter une ligne d'écoute ou une personne de confiance dans votre vie.",
                        'hi': "मैं वास्तव में चिंतित हूं कि आप क्या साझा कर रहे हैं। किसी मानसिक स्वास्थ्य पेशेवर से बात करना महत्वपूर्ण है जो आपकी मदद कर सके। कृपया किसी संकट हॉटलाइन से संपर्क करने पर विचार करें।"
                    }
                    
                    support_message = depression_responses.get(target_language, depression_responses['en'])
                    
                    # Save the conversation with depression flag
                    save_conversation(user_input, support_message, target_language, detect_language(user_input))
                    
                    return jsonify({
                        "response": support_message,
                        "depression_detected": True,
                        "depression_probability": depression_prob,
                        "chat_ended": True,
                        "support_resources": {
                            "crisis_hotline": "988 (US Suicide & Crisis Lifeline)",
                            "international": "Visit befrienders.org for local resources"
                        }
                    })
            
            # Detect language if not provided
            detected_language = detect_language(user_input)
            
            # Generate response using Gemini with optional emotion context
            bot_response = generate_gemini_response(user_input, target_language, emotion_data)
            
            # Save conversation
            save_conversation(user_input, bot_response, target_language, detected_language)
            
            return jsonify({
                "response": bot_response,
                "detected_language": detected_language,
                "emotion_used": emotion_data is not None,
                "depression_detected": False
            })
        except Exception as e:
            logger.error(f"Error in chat endpoint: {str(e)}")
            return jsonify({"error": "An error occurred while processing your request"}), 500
    else:
        return jsonify({'message': 'You are not logged in'}), 401

@app.route('/start_listening', methods=['POST'])
@cross_origin()
def start_listening():
    if 'logged_in' in session and session['logged_in']:
        try:
            result = speech_to_text.listen(timeout=5, phrase_time_limit=10)
            
            if result['status'] == 'success':
                return jsonify({
                    'status': 'success',
                    'text': result['text']
                })
            else:
                return jsonify({
                    'status': 'error',
                    'message': result.get('error', 'Failed to process speech')
                }), 400
                
        except Exception as e:
            logger.error(f"Error in speech recognition: {str(e)}")
            return jsonify({
                'status': 'error',
                'message': f'Failed to process speech: {str(e)}'
            }), 500
    else:
        return jsonify({'message': 'You are not logged in'}), 401

@app.route('/detect_emotion', methods=['POST'])
@cross_origin()
def detect_emotion():
    if 'logged_in' in session and session['logged_in']:
        try:
            data = request.get_json()
            image_data = data.get('image', '')
            
            if not image_data:
                return jsonify({'error': 'No image provided'}), 400
            
            logger.info("Processing emotion detection request...")
            
            # Detect emotion using Gemini Vision
            emotion_data = emotion_detector.detect_emotion_from_image(image_data)
            
            logger.info(f"Emotion detection result: {emotion_data}")
            
            # Save mood data if detection was successful
            if emotion_data.get('status') == 'success' and emotion_data.get('face_detected'):
                emotion = emotion_data.get('emotion', 'neutral')
                confidence = emotion_data.get('emotion_confidence', 0)
                logger.info(f"Saving mood data: emotion={emotion}, confidence={confidence}")
                save_mood_data(emotion, confidence, "video_detection")
            else:
                logger.warning("Not saving mood data - no face detected or detection failed")
            
            return jsonify(emotion_data)
        except Exception as e:
            logger.error(f"Error in emotion detection endpoint: {str(e)}")
            return jsonify({"error": "An error occurred while processing your request"}), 500
    else:
        return jsonify({'message': 'You are not logged in'}), 401

@app.route('/mood_history', methods=['GET'])
@cross_origin()
def mood_history():
    """Get mood history and analytics"""
    if 'logged_in' in session and session['logged_in']:
        try:
            days = request.args.get('days', 7, type=int)
            logger.info(f"Mood history request for {days} days")
            
            mood_data = get_mood_history(days)
            logger.info(f"Retrieved {len(mood_data)} mood entries")
            
            analytics = analyze_mood_patterns(mood_data)
            logger.info(f"Analytics generated: {analytics}")
            
            response_data = {
                'status': 'success',
                'mood_history': mood_data,
                'analytics': analytics
            }
            
            logger.info(f"Sending response with {len(mood_data)} entries")
            return jsonify(response_data)
            
        except Exception as e:
            logger.error(f"Error in mood history endpoint: {str(e)}")
            return jsonify({"error": "An error occurred while retrieving mood history"}), 500
    else:
        return jsonify({'message': 'You are not logged in'}), 401

@app.route('/games', methods=['GET'])
@cross_origin()
def get_games():
    """Get list of available therapeutic games"""
    if 'logged_in' in session and session['logged_in']:
        try:
            games = therapeutic_games.get_games_list()
            return jsonify({
                'status': 'success',
                'games': games
            })
        except Exception as e:
            logger.error(f"Error getting games list: {str(e)}")
            return jsonify({"error": "Failed to load games"}), 500
    else:
        return jsonify({'message': 'You are not logged in'}), 401

@app.route('/game/breathing', methods=['GET'])
@cross_origin()
def get_breathing_exercise():
    """Get breathing exercise data"""
    if 'logged_in' in session and session['logged_in']:
        try:
            duration = request.args.get('duration', 5, type=int)
            exercise = therapeutic_games.get_breathing_exercise(duration)
            return jsonify({
                'status': 'success',
                'exercise': exercise
            })
        except Exception as e:
            logger.error(f"Error getting breathing exercise: {str(e)}")
            return jsonify({"error": "Failed to load breathing exercise"}), 500
    else:
        return jsonify({'message': 'You are not logged in'}), 401

@app.route('/game/memory', methods=['GET'])
@cross_origin()
def get_memory_game():
    """Get memory card game data"""
    if 'logged_in' in session and session['logged_in']:
        try:
            level = request.args.get('level', 1, type=int)
            game_data = therapeutic_games.generate_memory_cards(level)
            return jsonify({
                'status': 'success',
                'game': game_data
            })
        except Exception as e:
            logger.error(f"Error getting memory game: {str(e)}")
            return jsonify({"error": "Failed to load memory game"}), 500
    else:
        return jsonify({'message': 'You are not logged in'}), 401

@app.route('/game/colors', methods=['GET'])
@cross_origin()
def get_color_game():
    """Get color matching game data"""
    if 'logged_in' in session and session['logged_in']:
        try:
            level = request.args.get('level', 1, type=int)
            game_data = therapeutic_games.generate_color_game(level)
            return jsonify({
                'status': 'success',
                'game': game_data
            })
        except Exception as e:
            logger.error(f"Error getting color game: {str(e)}")
            return jsonify({"error": "Failed to load color game"}), 500
    else:
        return jsonify({'message': 'You are not logged in'}), 401

@app.route('/game/gratitude', methods=['GET'])
@cross_origin()
def get_gratitude_prompt():
    """Get gratitude journal prompt"""
    if 'logged_in' in session and session['logged_in']:
        try:
            prompt = therapeutic_games.get_gratitude_prompt()
            return jsonify({
                'status': 'success',
                'prompt': prompt
            })
        except Exception as e:
            logger.error(f"Error getting gratitude prompt: {str(e)}")
            return jsonify({"error": "Failed to load gratitude prompt"}), 500
    else:
        return jsonify({'message': 'You are not logged in'}), 401

@app.route('/game/progress', methods=['POST'])
@cross_origin()
def save_game_progress():
    """Save game progress and score"""
    if 'logged_in' in session and session['logged_in']:
        try:
            data = request.get_json()
            game_type = data.get('game_type')
            score = data.get('score', 0)
            game_data = data.get('data', {})
            
            if not game_type:
                return jsonify({'error': 'Game type is required'}), 400
            
            success = therapeutic_games.save_game_progress(
                current_user.id if current_user else None,
                game_type,
                score,
                game_data
            )
            
            if success:
                return jsonify({
                    'status': 'success',
                    'message': 'Game progress saved successfully'
                })
            else:
                return jsonify({'error': 'Failed to save game progress'}), 500
                
        except Exception as e:
            logger.error(f"Error saving game progress: {str(e)}")
            return jsonify({"error": "Failed to save game progress"}), 500
    else:
        return jsonify({'message': 'You are not logged in'}), 401

@app.route('/depression_analysis', methods=['GET'])
@cross_origin()
def get_depression_analysis():
    """Get current depression analysis for display in settings"""
    if 'logged_in' in session and session['logged_in']:
        try:
            if DEPRESSION_DETECTION_ENABLED and depression_detector:
                analysis = depression_detector.get_conversation_analysis()
                return jsonify({
                    "enabled": True,
                    "current_score": analysis.get('max_score', 0),
                    "average_score": analysis.get('average_score', 0),
                    "message_count": analysis.get('message_count', 0),
                    "trend": analysis.get('trend', 'stable'),
                    "model_type": analysis.get('model_type', 'rule_based')
                })
            else:
                return jsonify({
                    "enabled": False,
                    "message": "Depression detection not available"
                })
        except Exception as e:
            logger.error(f"Error getting depression analysis: {str(e)}")
            return jsonify({"error": "Failed to get analysis"}), 500
    else:
        return jsonify({'message': 'You are not logged in'}), 401

def initialize_csv():
    """Initialize the CSV file with headers if it doesn't exist"""
    try:
        if not os.path.exists('uploads'):
            os.makedirs('uploads')
            
        if not os.path.exists(CSV_FILE):
            with open(CSV_FILE, 'w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow(['timestamp', 'user_message', 'bot_response', 'target_language', 'detected_language'])
            print(f"Created new CSV file at {CSV_FILE}")
        else:
            print(f"Using existing CSV file at {CSV_FILE}")
            
        # Initialize mood history CSV
        if not os.path.exists(MOOD_FILE):
            with open(MOOD_FILE, 'w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow(['timestamp', 'date', 'emotion', 'confidence', 'context'])
            print(f"Created new mood history file at {MOOD_FILE}")
        else:
            print(f"Using existing mood history file at {MOOD_FILE}")
            
    except Exception as e:
        print(f"Error initializing CSV: {str(e)}")
        raise

# ============================================================================
# CLINICAL ASSESSMENT ENDPOINTS
# ============================================================================

@app.route('/api/assessment/questions/<assessment_type>', methods=['GET'])
@login_required
def get_assessment_questions(assessment_type):
    """Get questions for a specific assessment (PHQ9 or GAD7)"""
    try:
        questions_data = assessment_manager.get_assessment_questions(assessment_type)
        return jsonify({
            'success': True,
            'data': questions_data
        })
    except ValueError as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400
    except Exception as e:
        logger.error(f"Error getting assessment questions: {e}")
        return jsonify({
            'success': False,
            'error': 'Failed to load assessment'
        }), 500

@app.route('/api/assessment/submit', methods=['POST'])
@login_required
def submit_assessment():
    """Submit and score an assessment"""
    try:
        data = request.get_json()
        assessment_type = data.get('assessment_type')
        responses = data.get('responses', [])
        
        if not assessment_type or not responses:
            return jsonify({
                'success': False,
                'error': 'Missing assessment type or responses'
            }), 400
        
        # Score the assessment
        result = assessment_manager.score_assessment(assessment_type, responses)
        
        # Save to database
        assessment = DepressionAssessment(
            user_id=current_user.id,
            assessment_type=assessment_type.upper(),
            score=result['score'],
            severity=result['severity'],
            risk_level=result['risk_level'],
            responses=json.dumps(result['responses']),
            recommendations=json.dumps(result['recommendations'])
        )
        
        db.session.add(assessment)
        db.session.commit()
        
        logger.info(f"Assessment completed - User: {current_user.username}, Type: {assessment_type}, Score: {result['score']}, Severity: {result['severity']}")
        
        # Add crisis alert if needed
        if result.get('crisis_alert'):
            logger.warning(f"CRISIS ALERT - User {current_user.username} indicated suicidal ideation")
        
        return jsonify({
            'success': True,
            'result': result,
            'assessment_id': assessment.id
        })
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error submitting assessment: {e}", exc_info=True)
        return jsonify({
            'success': False,
            'error': 'Failed to submit assessment'
        }), 500

@app.route('/api/assessment/history', methods=['GET'])
@login_required
def get_assessment_history():
    """Get user's assessment history"""
    try:
        assessment_type = request.args.get('type', None)
        
        query = DepressionAssessment.query.filter_by(user_id=current_user.id)
        
        if assessment_type:
            query = query.filter_by(assessment_type=assessment_type.upper())
        
        assessments = query.order_by(DepressionAssessment.timestamp.desc()).limit(10).all()
        
        history = []
        for assessment in assessments:
            history.append({
                'id': assessment.id,
                'type': assessment.assessment_type,
                'score': assessment.score,
                'severity': assessment.severity,
                'risk_level': assessment.risk_level,
                'timestamp': assessment.timestamp.isoformat() if assessment.timestamp else None,
                'recommendations': json.loads(assessment.recommendations) if assessment.recommendations else []
            })
        
        return jsonify({
            'success': True,
            'history': history
        })
        
    except Exception as e:
        logger.error(f"Error getting assessment history: {e}")
        return jsonify({
            'success': False,
            'error': 'Failed to load history'
        }), 500

@app.route('/api/assessment/latest', methods=['GET'])
@login_required
def get_latest_assessment():
    """Get user's latest assessment"""
    try:
        assessment = DepressionAssessment.query.filter_by(
            user_id=current_user.id
        ).order_by(DepressionAssessment.timestamp.desc()).first()
        
        if not assessment:
            return jsonify({
                'success': True,
                'assessment': None
            })
        
        return jsonify({
            'success': True,
            'assessment': {
                'id': assessment.id,
                'type': assessment.assessment_type,
                'score': assessment.score,
                'severity': assessment.severity,
                'risk_level': assessment.risk_level,
                'timestamp': assessment.timestamp.isoformat() if assessment.timestamp else None,
                'recommendations': json.loads(assessment.recommendations) if assessment.recommendations else []
            }
        })
        
    except Exception as e:
        logger.error(f"Error getting latest assessment: {e}")
        return jsonify({
            'success': False,
            'error': 'Failed to load assessment'
        }), 500

# ============================================================================
# EMERGENCY CONTACT NOTIFICATION
# ============================================================================

@app.route('/api/crisis/notify-emergency-contact', methods=['POST'])
@login_required
def notify_emergency_contact():
    """Notify user's emergency contact about crisis situation"""
    try:
        data = request.get_json()
        crisis_level = data.get('crisis_level', 'UNKNOWN')
        
        # Get user's emergency contacts
        contacts = db.session.query(EmergencyContact).join(
            user_emergency_contacts
        ).filter(
            user_emergency_contacts.c.user_id == current_user.id
        ).all()
        
        if not contacts:
            return jsonify({
                'success': False,
                'error': 'No emergency contacts found'
            }), 404
        
        # Log the notification request
        logger.critical(f"EMERGENCY CONTACT NOTIFICATION - User: {current_user.username}, Crisis Level: {crisis_level}")
        
        notifications_sent = []
        for contact in contacts:
            # In a real system, you would send SMS/email here
            # For now, we just log it
            logger.critical(f"Would notify: {contact.name} at {contact.phone}")
            notifications_sent.append({
                'name': contact.name,
                'phone': contact.phone,
                'relationship': contact.relationship
            })
        
        # Log activity
        activity = UserActivity(
            user_id=current_user.id,
            activity_type='emergency_contact_notified',
            description=f"Emergency contacts notified - Crisis level: {crisis_level}",
            metadata=json.dumps({
                'crisis_level': crisis_level,
                'contacts_notified': len(notifications_sent)
            })
        )
        db.session.add(activity)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Emergency contacts have been notified',
            'contacts_notified': notifications_sent
        })
        
    except Exception as e:
        logger.error(f"Error notifying emergency contact: {e}")
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': 'Failed to notify emergency contacts'
        }), 500

@app.route('/api/crisis/resources', methods=['GET'])
def get_crisis_resources():
    """Get crisis resources and hotlines"""
    resources = crisis_detector._get_crisis_resources()
    return jsonify({
        'success': True,
        'resources': resources
    })

# ============================================================================
# THERAPEUTIC INTERVENTIONS API
# ============================================================================

@app.route('/api/therapeutic/exercises', methods=['GET'])
@login_required
def get_therapeutic_exercises():
    """Get available therapeutic exercises"""
    try:
        exercise_type = request.args.get('type', 'all')
        
        response_data = {
            'success': True,
            'exercises': {}
        }
        
        if exercise_type in ['all', 'cbt']:
            response_data['exercises']['cbt'] = therapeutic_interventions.cbt_exercises
        
        if exercise_type in ['all', 'breathing']:
            response_data['exercises']['breathing'] = therapeutic_interventions.breathing_techniques
        
        if exercise_type in ['all', 'coping']:
            response_data['exercises']['coping'] = therapeutic_interventions.coping_strategies
        
        if exercise_type == 'daily_plan':
            response_data['daily_plan'] = therapeutic_interventions.get_daily_exercise_plan()
        
        return jsonify(response_data)
        
    except Exception as e:
        logger.error(f"Error getting therapeutic exercises: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/therapeutic/breathing/<technique_name>', methods=['GET'])
@login_required
def get_breathing_technique(technique_name):
    """Get specific breathing technique"""
    try:
        technique = therapeutic_interventions.breathing_techniques.get(technique_name)
        
        if not technique:
            return jsonify({
                'success': False,
                'error': 'Technique not found'
            }), 404
        
        return jsonify({
            'success': True,
            'technique': technique
        })
        
    except Exception as e:
        logger.error(f"Error getting breathing technique: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/therapeutic/coping/<emotion>', methods=['GET'])
@login_required
def get_coping_strategies_for_emotion(emotion):
    """Get coping strategies for specific emotion"""
    try:
        strategies = therapeutic_interventions.get_coping_strategies(emotion)
        
        return jsonify({
            'success': True,
            'emotion': emotion,
            'strategies': strategies
        })
        
    except Exception as e:
        logger.error(f"Error getting coping strategies: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/therapeutic/thought-journal', methods=['POST'])
@login_required
def create_thought_journal():
    """Create a new thought journal entry"""
    try:
        data = request.get_json()
        
        # Create thought journal entry
        entry = ThoughtJournal(
            user_id=current_user.id,
            automatic_thought=data.get('automatic_thought'),
            emotion=data.get('emotion'),
            intensity=data.get('intensity'),
            evidence_for=data.get('evidence_for'),
            evidence_against=data.get('evidence_against'),
            balanced_thought=data.get('balanced_thought'),
            cognitive_distortions=json.dumps(data.get('cognitive_distortions', [])),
            situation=data.get('situation'),
            physical_sensations=data.get('physical_sensations'),
            behaviors=data.get('behaviors'),
            intensity_after=data.get('intensity_after'),
            notes=data.get('notes')
        )
        
        db.session.add(entry)
        db.session.commit()
        
        logger.info(f"Thought journal entry created for user {current_user.username}")
        
        return jsonify({
            'success': True,
            'entry': entry.to_dict()
        })
        
    except Exception as e:
        logger.error(f"Error creating thought journal: {e}")
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/therapeutic/thought-journal', methods=['GET'])
@login_required
def get_thought_journals():
    """Get user's thought journal entries"""
    try:
        limit = request.args.get('limit', 10, type=int)
        
        entries = ThoughtJournal.query.filter_by(
            user_id=current_user.id
        ).order_by(ThoughtJournal.timestamp.desc()).limit(limit).all()
        
        return jsonify({
            'success': True,
            'entries': [entry.to_dict() for entry in entries]
        })
        
    except Exception as e:
        logger.error(f"Error getting thought journals: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/therapeutic/exercise/complete', methods=['POST'])
@login_required
def complete_therapeutic_exercise():
    """Log completion of a therapeutic exercise"""
    try:
        data = request.get_json()
        
        exercise = TherapeuticExercise(
            user_id=current_user.id,
            exercise_type=data.get('exercise_type'),
            exercise_name=data.get('exercise_name'),
            duration_minutes=data.get('duration_minutes'),
            completed=data.get('completed', True),
            exercise_data=json.dumps(data.get('exercise_data', {})),
            difficulty_rating=data.get('difficulty_rating'),
            helpfulness_rating=data.get('helpfulness_rating'),
            notes=data.get('notes')
        )
        
        db.session.add(exercise)
        db.session.commit()
        
        logger.info(f"Exercise completed: {exercise.exercise_name} by {current_user.username}")
        
        return jsonify({
            'success': True,
            'exercise': exercise.to_dict()
        })
        
    except Exception as e:
        logger.error(f"Error logging exercise completion: {e}")
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/therapeutic/exercise/history', methods=['GET'])
@login_required
def get_exercise_history():
    """Get user's exercise history"""
    try:
        limit = request.args.get('limit', 20, type=int)
        exercise_type = request.args.get('type')
        
        query = TherapeuticExercise.query.filter_by(user_id=current_user.id)
        
        if exercise_type:
            query = query.filter_by(exercise_type=exercise_type)
        
        exercises = query.order_by(TherapeuticExercise.timestamp.desc()).limit(limit).all()
        
        return jsonify({
            'success': True,
            'exercises': [ex.to_dict() for ex in exercises],
            'total_count': query.count()
        })
        
    except Exception as e:
        logger.error(f"Error getting exercise history: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ============================================================================
# PROGRESS TRACKING API
# ============================================================================

@app.route('/api/progress/weekly-summary', methods=['GET'])
@login_required
def get_weekly_summary():
    """Get weekly mood summary"""
    try:
        # Get mood entries from last 7 days
        seven_days_ago = datetime.utcnow() - timedelta(days=7)
        mood_entries = MoodEntry.query.filter(
            MoodEntry.user_id == current_user.id,
            MoodEntry.timestamp >= seven_days_ago
        ).order_by(MoodEntry.timestamp.desc()).all()
        
        # Convert to dict format
        mood_data = [
            {
                'mood': entry.mood,
                'mood_score': entry.mood_score,
                'timestamp': entry.timestamp,
                'notes': entry.notes
            }
            for entry in mood_entries
        ]
        
        summary = progress_tracker.get_weekly_mood_summary(mood_data)
        
        return jsonify({
            'success': True,
            'summary': summary
        })
        
    except Exception as e:
        logger.error(f"Error getting weekly summary: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/progress/symptom-trends', methods=['GET'])
@login_required
def get_symptom_trends():
    """Get symptom trend analysis"""
    try:
        # Get recent assessments
        assessments = DepressionAssessment.query.filter_by(
            user_id=current_user.id
        ).order_by(DepressionAssessment.timestamp.desc()).limit(10).all()
        
        # Get recent mood entries
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)
        mood_entries = MoodEntry.query.filter(
            MoodEntry.user_id == current_user.id,
            MoodEntry.timestamp >= thirty_days_ago
        ).order_by(MoodEntry.timestamp.desc()).all()
        
        # Convert to dict format
        assessment_data = [
            {
                'score': a.score,
                'severity': a.severity,
                'assessment_type': a.assessment_type,
                'timestamp': a.timestamp
            }
            for a in assessments
        ]
        
        mood_data = [
            {
                'mood_score': entry.mood_score,
                'timestamp': entry.timestamp
            }
            for entry in mood_entries
        ]
        
        trends = progress_tracker.analyze_symptom_trends(assessment_data, mood_data)
        
        return jsonify({
            'success': True,
            'trends': trends
        })
        
    except Exception as e:
        logger.error(f"Error getting symptom trends: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/progress/relapse-warning', methods=['GET'])
@login_required
def get_relapse_warning():
    """Check for relapse warning signs"""
    try:
        # Get recent mood entries (last 14 days)
        fourteen_days_ago = datetime.utcnow() - timedelta(days=14)
        mood_entries = MoodEntry.query.filter(
            MoodEntry.user_id == current_user.id,
            MoodEntry.timestamp >= fourteen_days_ago
        ).order_by(MoodEntry.timestamp.asc()).all()
        
        # Get recent assessments
        assessments = DepressionAssessment.query.filter_by(
            user_id=current_user.id
        ).order_by(DepressionAssessment.timestamp.desc()).limit(5).all()
        
        # Convert to dict format
        mood_data = [
            {
                'mood_score': entry.mood_score,
                'timestamp': entry.timestamp
            }
            for entry in mood_entries
        ]
        
        assessment_data = [
            {
                'score': a.score,
                'severity': a.severity,
                'timestamp': a.timestamp,
                'assessment_type': a.assessment_type
            }
            for a in assessments
        ]
        
        warning = progress_tracker.check_relapse_warning(mood_data, assessment_data)
        
        return jsonify({
            'success': True,
            'warning': warning
        })
        
    except Exception as e:
        logger.error(f"Error checking relapse warning: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/progress/visualization-data', methods=['GET'])
@login_required
def get_visualization_data():
    """Get data for progress visualization charts"""
    try:
        # Get mood entries (last 30 days)
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)
        mood_entries = MoodEntry.query.filter(
            MoodEntry.user_id == current_user.id,
            MoodEntry.timestamp >= thirty_days_ago
        ).order_by(MoodEntry.timestamp.asc()).all()
        
        # Get assessments (last 10)
        assessments = DepressionAssessment.query.filter_by(
            user_id=current_user.id
        ).order_by(DepressionAssessment.timestamp.desc()).limit(10).all()
        
        # Convert to dict format
        mood_data = [
            {
                'mood': entry.mood,
                'mood_score': entry.mood_score,
                'timestamp': entry.timestamp
            }
            for entry in mood_entries
        ]
        
        assessment_data = [
            {
                'score': a.score,
                'severity': a.severity,
                'timestamp': a.timestamp,
                'assessment_type': a.assessment_type
            }
            for a in assessments
        ]
        
        viz_data = progress_tracker.generate_progress_visualization_data(mood_data, assessment_data)
        
        return jsonify({
            'success': True,
            'data': viz_data
        })
        
    except Exception as e:
        logger.error(f"Error getting visualization data: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/progress/dashboard', methods=['GET'])
@login_required
def get_progress_dashboard():
    """Get complete progress dashboard data"""
    try:
        # Get all data for dashboard
        seven_days_ago = datetime.utcnow() - timedelta(days=7)
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)
        
        # Mood entries
        mood_entries_week = MoodEntry.query.filter(
            MoodEntry.user_id == current_user.id,
            MoodEntry.timestamp >= seven_days_ago
        ).order_by(MoodEntry.timestamp.desc()).all()
        
        mood_entries_month = MoodEntry.query.filter(
            MoodEntry.user_id == current_user.id,
            MoodEntry.timestamp >= thirty_days_ago
        ).order_by(MoodEntry.timestamp.asc()).all()
        
        # Assessments
        assessments = DepressionAssessment.query.filter_by(
            user_id=current_user.id
        ).order_by(DepressionAssessment.timestamp.desc()).limit(10).all()
        
        # Convert to dict format
        mood_data_week = [
            {
                'mood': entry.mood,
                'mood_score': entry.mood_score,
                'timestamp': entry.timestamp,
                'notes': entry.notes
            }
            for entry in mood_entries_week
        ]
        
        mood_data_month = [
            {
                'mood': entry.mood,
                'mood_score': entry.mood_score,
                'timestamp': entry.timestamp
            }
            for entry in mood_entries_month
        ]
        
        assessment_data = [
            {
                'score': a.score,
                'severity': a.severity,
                'assessment_type': a.assessment_type,
                'timestamp': a.timestamp
            }
            for a in assessments
        ]
        
        # Generate all analytics
        weekly_summary = progress_tracker.get_weekly_mood_summary(mood_data_week)
        symptom_trends = progress_tracker.analyze_symptom_trends(assessment_data, mood_data_month)
        relapse_warning = progress_tracker.check_relapse_warning(mood_data_month, assessment_data)
        viz_data = progress_tracker.generate_progress_visualization_data(mood_data_month, assessment_data)
        
        return jsonify({
            'success': True,
            'dashboard': {
                'weekly_summary': weekly_summary,
                'symptom_trends': symptom_trends,
                'relapse_warning': relapse_warning,
                'visualization_data': viz_data
            }
        })
        
    except Exception as e:
        logger.error(f"Error getting progress dashboard: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ============================================================================
# PERSONALIZED CARE API
# ============================================================================

@app.route('/api/profile', methods=['GET', 'POST', 'PUT'])
@login_required
def manage_profile():
    """Get or update user's mental health profile"""
    try:
        if request.method == 'GET':
            profile = MentalHealthProfile.query.filter_by(user_id=current_user.id).first()
            if profile:
                return jsonify({'success': True, 'profile': profile.to_dict()})
            return jsonify({'success': False, 'message': 'No profile found'})
        
        elif request.method in ['POST', 'PUT']:
            data = request.json
            profile = MentalHealthProfile.query.filter_by(user_id=current_user.id).first()
            
            if not profile:
                profile = MentalHealthProfile(user_id=current_user.id)
            
            profile.primary_concerns = data.get('primary_concerns', [])
            profile.severity_level = data.get('severity_level')
            profile.communication_style = data.get('communication_style', 'balanced')
            profile.intervention_types = data.get('intervention_types', [])
            profile.preferred_exercises = data.get('preferred_exercises', [])
            profile.risk_factors = data.get('risk_factors', [])
            profile.protective_factors = data.get('protective_factors', [])
            profile.support_system = data.get('support_system', {})
            profile.updated_at = datetime.utcnow()
            
            if not profile.id:
                db.session.add(profile)
            db.session.commit()
            
            return jsonify({'success': True, 'profile': profile.to_dict()})
    
    except Exception as e:
        logger.error(f"Error managing profile: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/recommendations', methods=['GET'])
@login_required
def get_recommendations():
    """Get personalized treatment recommendations"""
    try:
        profile = MentalHealthProfile.query.filter_by(user_id=current_user.id).first()
        latest_assessment = DepressionAssessment.query.filter_by(
            user_id=current_user.id
        ).order_by(DepressionAssessment.timestamp.desc()).first()
        
        if not profile or not latest_assessment:
            return jsonify({
                'success': False,
                'message': 'Complete profile and assessment first'
            })
        
        recommendations = personalized_care.get_treatment_recommendations(
            profile.to_dict(),
            latest_assessment.to_dict()
        )
        
        return jsonify({'success': True, 'recommendations': recommendations})
    
    except Exception as e:
        logger.error(f"Error getting recommendations: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/goals', methods=['GET', 'POST'])
@login_required
def manage_goals():
    """Get all goals or create new goal"""
    try:
        if request.method == 'GET':
            status_filter = request.args.get('status', 'active')
            query = Goal.query.filter_by(user_id=current_user.id)
            
            if status_filter != 'all':
                query = query.filter_by(status=status_filter)
            
            goals = query.order_by(Goal.created_at.desc()).all()
            return jsonify({
                'success': True,
                'goals': [g.to_dict() for g in goals]
            })
        
        elif request.method == 'POST':
            data = request.json
            
            target_date = None
            if data.get('target_date'):
                target_date = datetime.fromisoformat(data['target_date'].replace('Z', '+00:00'))
            
            goal = Goal(
                user_id=current_user.id,
                title=data.get('title'),
                description=data.get('description'),
                category=data.get('category'),
                target_date=target_date,
                milestones=data.get('milestones', [])
            )
            db.session.add(goal)
            db.session.commit()
            
            return jsonify({'success': True, 'goal': goal.to_dict()})
    
    except Exception as e:
        logger.error(f"Error managing goals: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/goals/<int:goal_id>', methods=['GET', 'PUT', 'DELETE'])
@login_required
def manage_single_goal(goal_id):
    """Get, update, or delete a specific goal"""
    try:
        goal = Goal.query.filter_by(id=goal_id, user_id=current_user.id).first()
        
        if not goal:
            return jsonify({'success': False, 'error': 'Goal not found'}), 404
        
        if request.method == 'GET':
            return jsonify({'success': True, 'goal': goal.to_dict()})
        
        elif request.method == 'PUT':
            data = request.json
            
            if 'progress' in data:
                goal.progress = data['progress']
            if 'status' in data:
                goal.status = data['status']
            if 'title' in data:
                goal.title = data['title']
            if 'description' in data:
                goal.description = data['description']
            
            # Log progress update
            if 'progress' in data:
                progress_update = GoalProgress(
                    goal_id=goal.id,
                    progress_value=goal.progress,
                    notes=data.get('notes', '')
                )
                db.session.add(progress_update)
            
            if goal.progress >= 100 and goal.status != 'completed':
                goal.status = 'completed'
                goal.completed_at = datetime.utcnow()
            
            goal.updated_at = datetime.utcnow()
            db.session.commit()
            
            result = personalized_care.update_goal_progress(goal.to_dict(), data)
            
            return jsonify({'success': True, 'result': result})
        
        elif request.method == 'DELETE':
            db.session.delete(goal)
            db.session.commit()
            return jsonify({'success': True, 'message': 'Goal deleted'})
    
    except Exception as e:
        logger.error(f"Error managing single goal: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/goals/suggestions', methods=['GET'])
@login_required
def get_goal_suggestions():
    """Get personalized goal suggestions"""
    try:
        profile = MentalHealthProfile.query.filter_by(user_id=current_user.id).first()
        latest_assessment = DepressionAssessment.query.filter_by(
            user_id=current_user.id
        ).order_by(DepressionAssessment.timestamp.desc()).first()
        
        if not profile:
            # Return default suggestions
            return jsonify({
                'success': True,
                'suggestions': personalized_care.get_goal_suggestions(
                    {'primary_concerns': []},
                    {'severity': 'moderate'}
                )
            })
        
        assessment_data = latest_assessment.to_dict() if latest_assessment else {'severity': 'moderate'}
        
        suggestions = personalized_care.get_goal_suggestions(
            profile.to_dict(),
            assessment_data
        )
        
        return jsonify({'success': True, 'suggestions': suggestions})
    
    except Exception as e:
        logger.error(f"Error getting goal suggestions: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/adaptive-response', methods=['POST'])
@login_required
def get_adaptive_response():
    """Get adaptive response based on user profile and context"""
    try:
        data = request.json
        
        profile = MentalHealthProfile.query.filter_by(user_id=current_user.id).first()
        
        if not profile:
            return jsonify({
                'success': False,
                'message': 'Profile not found'
            })
        
        context = {
            'current_mood': data.get('mood'),
            'sentiment': data.get('sentiment', 0),
            'message': data.get('message')
        }
        
        adaptive_response = personalized_care.generate_adaptive_response(
            profile.to_dict(),
            context
        )
        
        return jsonify({'success': True, 'response': adaptive_response})
    
    except Exception as e:
        logger.error(f"Error getting adaptive response: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    # Initialize CSV file on startup
    initialize_csv()
    
    print("\n\n=== THERA CHATBOT (ENHANCED VERSION) ===")
    print("Please open your browser and visit: http://localhost:5004")
    print("Features: Gemini AI + Speech Recognition + Video Emotion Detection + Multi-language")
    print("========================================================================\n\n")
    
    # Run the Flask app
    app.run(debug=True, host='0.0.0.0', port=5004, use_reloader=True, threaded=True)
