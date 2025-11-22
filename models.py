from datetime import datetime, timedelta
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
import jwt
import json
import hashlib
from flask import current_app

db = SQLAlchemy()

# Association table for many-to-many relationship between users and emergency contacts
user_emergency_contacts = db.Table('user_emergency_contacts',
    db.Column('user_id', db.Integer, db.ForeignKey('users.id'), primary_key=True),
    db.Column('contact_id', db.Integer, db.ForeignKey('emergency_contacts.id'), primary_key=True)
)

class User(UserMixin, db.Model):
    """Enhanced User model with comprehensive user management features"""
    __tablename__ = 'users'
    
    # Basic Information
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    
    # Profile Information
    first_name = db.Column(db.String(50))
    last_name = db.Column(db.String(50))
    date_of_birth = db.Column(db.Date)
    gender = db.Column(db.String(20))
    profile_picture = db.Column(db.String(255))  # URL to profile picture
    bio = db.Column(db.Text)
    
    # Account Status
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    is_verified = db.Column(db.Boolean, default=False, nullable=False)
    is_admin = db.Column(db.Boolean, default=False, nullable=False)
    last_login = db.Column(db.DateTime)
    last_seen = db.Column(db.DateTime, default=datetime.utcnow)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Preferences
    preferred_language = db.Column(db.String(10), default='en')
    theme = db.Column(db.String(20), default='light')  # light/dark/system
    notification_preferences = db.Column(db.JSON, default=dict)
    privacy_settings = db.Column(db.JSON, default=dict)
    
    # Relationships
    mood_entries = db.relationship('MoodEntry', backref='user_ref', lazy='dynamic')
    chat_sessions = db.relationship('ChatSession', backref='user_ref', lazy='dynamic')
    assessments = db.relationship('DepressionAssessment', backref='user_ref', lazy='dynamic')
    
    # Authentication Methods
    def set_password(self, password):
        """Hash and set the user's password"""
        self.password_hash = generate_password_hash(password, method='pbkdf2:sha256:600000')
    
    def check_password(self, password):
        """Verify the provided password against the stored hash"""
        return check_password_hash(self.password_hash, password)
    
    def generate_auth_token(self, expires_in=3600, token_type='access'):
        """Generate a JWT token for authentication"""
        return jwt.encode(
            {
                'user_id': self.id,
                'type': token_type,
                'exp': datetime.utcnow() + timedelta(seconds=expires_in)
            },
            current_app.config['SECRET_KEY'],
            algorithm='HS256'
        )
    
    def generate_email_verification_token(self):
        """Generate a token for email verification"""
        return self.generate_auth_token(
            expires_in=86400,  # 24 hours
            token_type='email_verification'
        )
    
    def generate_password_reset_token(self):
        """Generate a token for password reset"""
        return self.generate_auth_token(
            expires_in=3600,  # 1 hour
            token_type='password_reset'
        )
    
    @staticmethod
    def verify_auth_token(token, token_type='access'):
        """Verify the authentication token and return the user"""
        try:
            data = jwt.decode(
                token,
                current_app.config['SECRET_KEY'],
                algorithms=['HS256']
            )
            if data.get('type') != token_type:
                return None
            return User.query.get(data['user_id'])
        except (jwt.ExpiredSignatureError, jwt.InvalidTokenError):
            return None
    
    # Utility Methods
    def ping(self):
        """Update last seen timestamp"""
        self.last_seen = datetime.utcnow()
        db.session.add(self)
    
    def get_full_name(self):
        """Return user's full name if available, otherwise username"""
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.username
    
    def get_avatar_url(self, size=100):
        """Generate avatar URL (supports Gravatar or custom profile picture)"""
        if self.profile_picture:
            return self.profile_picture
        digest = hashlib.md5(self.email.lower().encode('utf-8')).hexdigest()
        return f'https://www.gravatar.com/avatar/{digest}?d=identicon&s={size}'
    
    def get_recent_mood(self, days=7):
        """Get user's mood entries from the last N days"""
        cutoff = datetime.utcnow() - timedelta(days=days)
        return self.mood_entries.filter(MoodEntry.timestamp >= cutoff)\
                              .order_by(MoodEntry.timestamp.desc())
    
    def get_depression_risk_level(self):
        """Get the most recent depression assessment result"""
        assessment = self.assessments.order_by(DepressionAssessment.timestamp.desc()).first()
        return assessment.risk_level if assessment else None
    
    def get_emergency_contacts(self):
        """Get user's emergency contacts"""
        return db.session.query(EmergencyContact).join(
            user_emergency_contacts
        ).filter(user_emergency_contacts.c.user_id == self.id).all()
    
    def to_dict(self, include_sensitive=False):
        """Convert user object to dictionary"""
        data = {
            'id': self.id,
            'username': self.username,
            'full_name': self.get_full_name(),
            'avatar_url': self.get_avatar_url(),
            'is_admin': self.is_admin,
            'is_verified': self.is_verified,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'preferences': {
                'language': self.preferred_language,
                'theme': self.theme
            }
        }
        
        if include_sensitive:
            data.update({
                'email': self.email,
                'is_active': self.is_active,
                'last_login': self.last_login.isoformat() if self.last_login else None,
                'last_seen': self.last_seen.isoformat() if self.last_seen else None
            })
        
        return data
    
    def __repr__(self):
        return f'<User {self.username}>'

class EmergencyContact(db.Model):
    """Emergency contact information for users"""
    __tablename__ = 'emergency_contacts'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    relationship = db.Column(db.String(50))
    phone = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(120))
    is_primary = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Many-to-many relationship with users
    users = db.relationship('User', secondary=user_emergency_contacts, 
                          backref=db.backref('emergency_contacts', lazy=True))

class ChatSession(db.Model):
    """Tracks chat sessions with enhanced metadata"""
    __tablename__ = 'chat_sessions'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    session_start = db.Column(db.DateTime, default=datetime.utcnow)
    session_end = db.Column(db.DateTime)
    mood_start = db.Column(db.String(32))
    mood_end = db.Column(db.String(32))
    mood_confidence = db.Column(db.Float)
    language = db.Column(db.String(10), default='en')
    device_info = db.Column(db.JSON)
    location = db.Column(db.String(200))
    risk_assessment = db.Column(db.JSON)  # Store risk assessment data
    
    # Relationships
    messages = db.relationship('ChatMessage', backref='chat_session', lazy=True, 
                             order_by='ChatMessage.timestamp')
    activities = db.relationship('UserActivity', backref='session', lazy=True)
    
    def duration(self):
        """Calculate session duration in minutes"""
        if self.session_end:
            return (self.session_end - self.session_start).total_seconds() / 60
        return None

class ChatMessage(db.Model):
    """Enhanced chat message model with additional metadata"""
    __tablename__ = 'chat_messages'
    
    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.Integer, db.ForeignKey('chat_sessions.id'), nullable=False)
    message_type = db.Column(db.String(10), nullable=False)  # 'user' or 'bot'
    content = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    # Sentiment and emotion analysis
    sentiment_score = db.Column(db.Float)  # -1.0 to 1.0
    sentiment_label = db.Column(db.String(20))  # 'positive', 'negative', 'neutral'
    emotion = db.Column(db.String(32))  # 'happy', 'sad', 'angry', etc.
    emotion_confidence = db.Column(db.Float)
    
    # Additional metadata
    is_flagged = db.Column(db.Boolean, default=False)
    flags = db.Column(db.JSON)  # Store reasons for flagging
    context = db.Column(db.JSON)  # Additional context data
    
    # For bot responses
    response_quality = db.Column(db.Integer)  # 1-5 rating
    suggested_responses = db.Column(db.JSON)  # Alternative responses considered
    
    def to_dict(self):
        return {
            'id': self.id,
            'type': self.message_type,
            'content': self.content,
            'timestamp': self.timestamp.isoformat(),
            'sentiment': {
                'score': self.sentiment_score,
                'label': self.sentiment_label
            },
            'emotion': self.emotion,
            'emotion_confidence': self.emotion_confidence,
            'is_flagged': self.is_flagged
        }

class UserActivity(db.Model):
    """Tracks user activity during chat sessions"""
    __tablename__ = 'user_activities'
    
    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.Integer, db.ForeignKey('chat_sessions.id'), nullable=False)
    activity_type = db.Column(db.String(50), nullable=False)  # 'mood_check', 'exercise', 'meditation', etc.
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    duration = db.Column(db.Integer)  # Duration in seconds
    details = db.Column(db.JSON)  # Additional activity-specific data
    
    def to_dict(self):
        return {
            'id': self.id,
            'type': self.activity_type,
            'timestamp': self.timestamp.isoformat(),
            'duration': self.duration,
            'details': self.details
        }

class MoodEntry(db.Model):
    """Tracks user mood over time with additional context"""
    __tablename__ = 'mood_entries'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    mood = db.Column(db.String(32), nullable=False)
    intensity = db.Column(db.Integer)  # 1-10 scale
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    context = db.Column(db.Text)  # What were they doing/thinking about?
    location = db.Column(db.String(200))
    weather = db.Column(db.JSON)  # Weather data at time of entry
    physical_activity = db.Column(db.String(100))  # Recent physical activity
    sleep_hours = db.Column(db.Float)  # Hours of sleep the night before
    notes = db.Column(db.Text)  # Additional user notes
    tags = db.Column(db.JSON)  # Custom tags for categorization
    
    def to_dict(self):
        return {
            'id': self.id,
            'mood': self.mood,
            'intensity': self.intensity,
            'timestamp': self.timestamp.isoformat(),
            'context': self.context,
            'location': self.location,
            'notes': self.notes,
            'tags': self.tags or []
        }

class DepressionAssessment(db.Model):
    """Stores PHQ-9, GAD-7, and other clinical assessment results"""
    __tablename__ = 'depression_assessments'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    assessment_type = db.Column(db.String(20))  # 'PHQ9', 'GAD7', etc.
    score = db.Column(db.Integer)  # Total score
    severity = db.Column(db.String(50))  # 'Minimal', 'Mild', 'Moderate', 'Moderately Severe', 'Severe'
    risk_level = db.Column(db.String(20))  # 'none', 'low', 'medium', 'high', 'critical'
    responses = db.Column(db.JSON)  # Store individual question responses
    recommendations = db.Column(db.JSON)  # List of recommended actions
    notes = db.Column(db.Text)
    follow_up_date = db.Column(db.DateTime)  # Suggested next assessment date
    
    # Legacy fields for backward compatibility
    phq9_score = db.Column(db.Integer)  # Deprecated, use 'score' instead
    answers = db.Column(db.JSON)  # Deprecated, use 'responses' instead
    recommended_actions = db.Column(db.JSON)  # Deprecated, use 'recommendations' instead
    
    def to_dict(self):
        return {
            'id': self.id,
            'timestamp': self.timestamp.isoformat(),
            'assessment_type': self.assessment_type,
            'score': self.score,
            'severity': self.severity,
            'risk_level': self.risk_level,
            'recommendations': self.recommendations or []
        }

class ThoughtJournal(db.Model):
    """Stores CBT thought journal entries"""
    __tablename__ = 'thought_journals'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Core thought journal fields
    automatic_thought = db.Column(db.Text, nullable=False)  # The negative thought
    emotion = db.Column(db.String(50))  # Primary emotion (sad, anxious, angry, etc.)
    intensity = db.Column(db.Integer)  # 1-10 scale
    
    # CBT analysis fields
    evidence_for = db.Column(db.Text)  # Evidence supporting the thought
    evidence_against = db.Column(db.Text)  # Evidence contradicting the thought
    balanced_thought = db.Column(db.Text)  # More balanced alternative thought
    cognitive_distortions = db.Column(db.JSON)  # List of identified distortions
    
    # Context
    situation = db.Column(db.Text)  # What was happening when the thought occurred
    physical_sensations = db.Column(db.Text)  # Body sensations
    behaviors = db.Column(db.Text)  # What you did in response
    
    # Follow-up
    intensity_after = db.Column(db.Integer)  # Intensity after reframing (1-10)
    notes = db.Column(db.Text)  # Additional notes
    
    def to_dict(self):
        return {
            'id': self.id,
            'timestamp': self.timestamp.isoformat(),
            'automatic_thought': self.automatic_thought,
            'emotion': self.emotion,
            'intensity': self.intensity,
            'evidence_for': self.evidence_for,
            'evidence_against': self.evidence_against,
            'balanced_thought': self.balanced_thought,
            'cognitive_distortions': self.cognitive_distortions or [],
            'situation': self.situation,
            'intensity_after': self.intensity_after
        }

class TherapeuticExercise(db.Model):
    """Tracks completion of therapeutic exercises"""
    __tablename__ = 'therapeutic_exercises'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    exercise_type = db.Column(db.String(50), nullable=False)  # 'cbt', 'breathing', 'gratitude', etc.
    exercise_name = db.Column(db.String(100), nullable=False)  # Specific exercise name
    duration_minutes = db.Column(db.Integer)  # How long they practiced
    completed = db.Column(db.Boolean, default=True)
    
    # Exercise-specific data
    exercise_data = db.Column(db.JSON)  # Store exercise-specific information
    
    # Feedback
    difficulty_rating = db.Column(db.Integer)  # 1-5 scale
    helpfulness_rating = db.Column(db.Integer)  # 1-5 scale
    notes = db.Column(db.Text)
    
    def to_dict(self):
        return {
            'id': self.id,
            'timestamp': self.timestamp.isoformat(),
            'exercise_type': self.exercise_type,
            'exercise_name': self.exercise_name,
            'duration_minutes': self.duration_minutes,
            'completed': self.completed,
            'helpfulness_rating': self.helpfulness_rating
        }

class MentalHealthProfile(db.Model):
    """User's mental health profile for personalized care"""
    __tablename__ = 'mental_health_profiles'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, unique=True)
    primary_concerns = db.Column(db.JSON)  # ['depression', 'anxiety', etc.]
    severity_level = db.Column(db.String(50))  # mild, moderate, severe
    treatment_history = db.Column(db.JSON)  # Previous treatments
    communication_style = db.Column(db.String(50), default='balanced')  # supportive, direct, balanced
    intervention_types = db.Column(db.JSON)  # Preferred intervention types
    reminder_frequency = db.Column(db.String(50), default='daily')
    preferred_exercises = db.Column(db.JSON)  # Preferred therapeutic exercises
    risk_factors = db.Column(db.JSON)  # Risk factors
    protective_factors = db.Column(db.JSON)  # Protective factors
    support_system = db.Column(db.JSON)  # Support system details
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship
    user = db.relationship('User', backref=db.backref('mental_health_profile', uselist=False))
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'primary_concerns': self.primary_concerns or [],
            'severity_level': self.severity_level,
            'treatment_history': self.treatment_history or [],
            'communication_style': self.communication_style,
            'intervention_types': self.intervention_types or [],
            'reminder_frequency': self.reminder_frequency,
            'preferred_exercises': self.preferred_exercises or [],
            'risk_factors': self.risk_factors or [],
            'protective_factors': self.protective_factors or [],
            'support_system': self.support_system or {},
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class Goal(db.Model):
    """User goals for mental health improvement"""
    __tablename__ = 'goals'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    category = db.Column(db.String(50))  # routine, physical, social, cognitive, coping
    target_date = db.Column(db.DateTime)
    milestones = db.Column(db.JSON)  # List of milestone descriptions
    progress = db.Column(db.Integer, default=0)  # 0-100
    status = db.Column(db.String(50), default='active')  # active, completed, paused, abandoned
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = db.Column(db.DateTime)
    
    # Relationship
    user = db.relationship('User', backref=db.backref('goals', lazy=True))
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'title': self.title,
            'description': self.description,
            'category': self.category,
            'target_date': self.target_date.isoformat() if self.target_date else None,
            'milestones': self.milestones or [],
            'progress': self.progress,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None
        }

class GoalProgress(db.Model):
    """Tracks progress updates on goals"""
    __tablename__ = 'goal_progress'
    
    id = db.Column(db.Integer, primary_key=True)
    goal_id = db.Column(db.Integer, db.ForeignKey('goals.id'), nullable=False)
    progress_value = db.Column(db.Integer, nullable=False)  # 0-100
    notes = db.Column(db.Text)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship
    goal = db.relationship('Goal', backref=db.backref('progress_updates', lazy=True))
    
    def to_dict(self):
        return {
            'id': self.id,
            'goal_id': self.goal_id,
            'progress_value': self.progress_value,
            'notes': self.notes,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None
        }

class TreatmentRecommendation(db.Model):
    """Stores personalized treatment recommendations"""
    __tablename__ = 'treatment_recommendations'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    recommendation_type = db.Column(db.String(100))  # professional_help, therapy, self_care, etc.
    priority = db.Column(db.String(50))  # high, medium, low
    title = db.Column(db.String(200))
    description = db.Column(db.Text)
    details = db.Column(db.JSON)  # Additional recommendation details
    status = db.Column(db.String(50), default='pending')  # pending, in_progress, completed, dismissed
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship
    user = db.relationship('User', backref=db.backref('treatment_recommendations', lazy=True))
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'recommendation_type': self.recommendation_type,
            'priority': self.priority,
            'title': self.title,
            'description': self.description,
            'details': self.details or {},
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }