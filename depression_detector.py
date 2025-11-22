import numpy as np
import pickle
import os
from datetime import datetime
from typing import Tuple, Dict, Any, List
import re

class DepressionDetector:
    def __init__(self, model_path: str = None, tokenizer_path: str = None):
        """
        Initialize the depression detection model using LSTM trained on DAIC-WOZ dataset.
        
        Args:
            model_path: Path to the saved LSTM model (.h5 or .pkl file)
            tokenizer_path: Path to the saved tokenizer (.pkl file)
        """
        self.model = None
        self.tokenizer = None
        self.model_loaded = False
        
        # Track conversation history and depression scores
        self.conversation_history = []
        self.depression_scores = []
        self.depression_threshold = 0.5  # Threshold for DAIC-WOZ trained model
        
        # DAIC-WOZ based depression indicators (linguistic features)
        self.depression_indicators = {
            'negative_words': ['sad', 'depressed', 'hopeless', 'worthless', 'empty', 'lonely', 
                             'tired', 'exhausted', 'numb', 'dark', 'heavy', 'burden'],
            'suicidal_ideation': ['suicide', 'kill myself', 'end it all', 'want to die', 
                                'better off dead', 'end my life', 'hurt myself'],
            'cognitive_patterns': ['nothing matters', 'no point', 'can\'t think', 'confused', 
                                 'can\'t concentrate', 'memory problems', 'forget everything'],
            'social_withdrawal': ['alone', 'isolated', 'no friends', 'nobody cares', 
                                'avoid people', 'stay home', 'don\'t go out'],
            'sleep_issues': ['can\'t sleep', 'insomnia', 'sleep too much', 'tired all the time',
                           'wake up early', 'nightmares', 'restless'],
            'appetite_changes': ['no appetite', 'don\'t eat', 'eat too much', 'lost weight',
                               'gained weight', 'food tastes bad']
        }
        
        # Try to load the model if paths are provided
        if model_path and tokenizer_path:
            self.load_model(model_path, tokenizer_path)
        else:
            print("No model paths provided. Using rule-based depression detection.")
    
    def load_model(self, model_path: str, tokenizer_path: str):
        """Load the trained LSTM model and tokenizer."""
        try:
            # Try to load TensorFlow/Keras model
            try:
                import tensorflow as tf
                self.model = tf.keras.models.load_model(model_path)
                print(f"Loaded Keras model from {model_path}")
            except:
                # Try to load pickle model
                with open(model_path, 'rb') as f:
                    self.model = pickle.load(f)
                print(f"Loaded pickle model from {model_path}")
            
            # Load tokenizer
            with open(tokenizer_path, 'rb') as f:
                self.tokenizer = pickle.load(f)
            
            self.model_loaded = True
            print("DAIC-WOZ depression detection model loaded successfully")
            
        except Exception as e:
            print(f"Warning: Could not load DAIC-WOZ model: {e}")
            print("Falling back to rule-based detection")
            self.model_loaded = False
    
    def preprocess_text(self, text: str) -> np.ndarray:
        """Preprocess text for the LSTM model."""
        if not self.tokenizer:
            return None
            
        # Clean and tokenize text
        text = text.lower().strip()
        text = re.sub(r'[^\w\s]', '', text)
        
        # Convert to sequence using tokenizer
        if hasattr(self.tokenizer, 'texts_to_sequences'):
            # Keras tokenizer
            sequence = self.tokenizer.texts_to_sequences([text])
            # Pad sequence to expected length (adjust based on your model)
            from tensorflow.keras.preprocessing.sequence import pad_sequences
            sequence = pad_sequences(sequence, maxlen=100)  # Adjust maxlen as needed
        else:
            # Custom tokenizer - implement based on your training setup
            words = text.split()
            sequence = np.array([self.tokenizer.get(word, 0) for word in words])
            sequence = sequence.reshape(1, -1)
        
        return sequence
    
    def rule_based_detection(self, text: str) -> float:
        """Rule-based depression detection using DAIC-WOZ patterns."""
        text_lower = text.lower()
        score = 0.0
        total_indicators = 0
        
        for category, indicators in self.depression_indicators.items():
            category_score = 0
            for indicator in indicators:
                if indicator in text_lower:
                    if category == 'suicidal_ideation':
                        category_score += 0.3  # Higher weight for suicidal thoughts
                    else:
                        category_score += 0.1
            
            # Normalize category score
            if len(indicators) > 0:
                category_score = min(category_score, 0.3)  # Cap at 0.3 per category
                score += category_score
                total_indicators += 1
        
        # Additional patterns from DAIC-WOZ research
        # Short responses (potential withdrawal)
        if len(text.split()) <= 3:
            score += 0.05
        
        # Negative sentiment words
        negative_patterns = ['no', 'not', 'never', 'nothing', 'nobody', 'nowhere']
        negative_count = sum(1 for pattern in negative_patterns if pattern in text_lower)
        score += min(negative_count * 0.02, 0.1)
        
        # Normalize final score
        return min(score, 1.0)
    
    def analyze_text(self, text: str) -> Tuple[float, bool]:
        """
        Analyze text for signs of depression using DAIC-WOZ trained model.
        Returns a tuple of (depression_probability, is_depressed)
        """
        depression_prob = 0.0
        
        if self.model_loaded and self.model is not None:
            try:
                # Use trained LSTM model
                processed_text = self.preprocess_text(text)
                if processed_text is not None:
                    prediction = self.model.predict(processed_text, verbose=0)
                    depression_prob = float(prediction[0][0]) if len(prediction.shape) > 1 else float(prediction[0])
            except Exception as e:
                print(f"Error using LSTM model: {e}")
                # Fall back to rule-based
                depression_prob = self.rule_based_detection(text)
        else:
            # Use rule-based detection
            depression_prob = self.rule_based_detection(text)
        
        # Update conversation history and scores
        self.conversation_history.append({
            'text': text,
            'depression_prob': depression_prob,
            'timestamp': datetime.now().isoformat(),
            'method': 'lstm' if self.model_loaded else 'rule_based'
        })
        self.depression_scores.append(depression_prob)
        
        # Check if depression is detected
        is_depressed = depression_prob >= self.depression_threshold
        
        return depression_prob, is_depressed
    
    def get_conversation_analysis(self) -> Dict[str, Any]:
        """Get analysis of the entire conversation."""
        if not self.depression_scores:
            return {
                'average_score': 0,
                'max_score': 0,
                'depression_detected': False,
                'message_count': 0,
                'trend': 'stable'
            }
        
        avg_score = np.mean(self.depression_scores)
        max_score = max(self.depression_scores)
        
        # Analyze trend (last 3 messages vs first 3 messages)
        trend = 'stable'
        if len(self.depression_scores) >= 6:
            early_avg = np.mean(self.depression_scores[:3])
            recent_avg = np.mean(self.depression_scores[-3:])
            if recent_avg > early_avg + 0.1:
                trend = 'worsening'
            elif recent_avg < early_avg - 0.1:
                trend = 'improving'
        
        return {
            'average_score': avg_score,
            'max_score': max_score,
            'depression_detected': max_score >= self.depression_threshold,
            'message_count': len(self.depression_scores),
            'trend': trend,
            'model_type': 'lstm' if self.model_loaded else 'rule_based'
        }
    
    def set_model_paths(self, model_path: str, tokenizer_path: str):
        """Set paths to your trained LSTM model and tokenizer."""
        if os.path.exists(model_path) and os.path.exists(tokenizer_path):
            self.load_model(model_path, tokenizer_path)
        else:
            print(f"Model files not found: {model_path}, {tokenizer_path}")
            print("Please ensure your DAIC-WOZ trained model files are in the correct location.")
