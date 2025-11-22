# Thera Mental Health Chatbot - Setup Instructions

## Enhanced Features Implemented

### 1. **Advanced User Management**
- Database-backed user authentication (SQLite)
- Secure password hashing with PBKDF2
- User profiles with personal information
- Emergency contact management
- Session management with Flask-Login
- JWT token support for API authentication

### 2. **Enhanced Data Models**
- **User**: Comprehensive user profiles with preferences
- **ChatSession**: Track conversation sessions with metadata
- **ChatMessage**: Store messages with sentiment analysis
- **MoodEntry**: Detailed mood tracking with context
- **DepressionAssessment**: PHQ-9 assessment storage
- **EmergencyContact**: Emergency contact information
- **UserActivity**: Track user activities and engagement

### 3. **Security Features**
- Secure password hashing
- Session-based authentication
- CORS support for API access
- SQL injection protection via SQLAlchemy ORM

## Installation Steps

### 1. Install Dependencies

```bash
cd "/Users/sanketgangani/Downloads/comp/Main mp - Copy"
pip install -r requirements_enhanced.txt
```

### 2. Initialize the Database

```bash
python init_db.py
```

This will create:
- All database tables
- Admin user (username: `admin`, password: `admin123`)
- Test user (username: `testuser`, password: `test123`)

### 3. Run the Application

```bash
python run.py
```

The application will start on `http://localhost:5000`

## Default Login Credentials

**Admin Account:**
- Username: `admin`
- Password: `admin123`

**Test Account:**
- Username: `testuser`
- Password: `test123`

## API Endpoints

### Authentication
- `POST /signup` - Register new user
- `POST /login` - User login
- `GET /logout` - User logout
- `GET /` - Main chat interface (requires login)

### Chat
- `POST /chat` - Send chat message
- `POST /start_listening` - Start speech recognition
- `POST /detect_emotion` - Detect emotion from image

### Mood Tracking
- `GET /mood_history` - Get mood history and analytics
- `GET /get_depression_analysis` - Get depression analysis

## Project Structure

```
Main mp - Copy/
├── app_enhanced.py          # Main Flask application
├── models.py                # Database models
├── config.py                # Configuration settings
├── run.py                   # Application entry point
├── init_db.py              # Database initialization script
├── requirements_enhanced.txt # Python dependencies
├── .env                     # Environment variables
├── templates/
│   ├── login.html          # Login/signup page
│   └── modern_chat_enhanced.html  # Main chat interface
├── static/
│   ├── css/
│   └── js/
└── app.db                   # SQLite database (created on first run)
```

## Environment Variables

Create a `.env` file with:

```env
FLASK_APP=run.py
FLASK_ENV=development
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///app.db
```

## Database Schema

### Users Table
- Basic info: username, email, password_hash
- Profile: first_name, last_name, date_of_birth, gender
- Settings: preferred_language, theme, notification_preferences
- Status: is_active, is_verified, is_admin
- Timestamps: created_at, last_login, last_seen

### Chat Sessions Table
- Links to user
- Session metadata: start/end times, language, mood
- Device and location information
- Risk assessment data

### Chat Messages Table
- Links to session
- Message content and type (user/bot)
- Sentiment analysis results
- Emotion detection data
- Flagging system for concerning content

### Mood Entries Table
- Links to user
- Mood and intensity
- Context and environmental factors
- Sleep and activity tracking

### Depression Assessments Table
- Links to user
- PHQ-9 scores and risk levels
- Individual question answers
- Recommended actions

## Features in Action

### 1. User Registration
```javascript
// POST /signup
{
  "name": "John Doe",
  "username": "johndoe",
  "email": "john@example.com",
  "password": "secure123",
  "emergencyName": "Jane Doe",
  "emergencyPhone": "+1234567890"
}
```

### 2. User Login
```javascript
// POST /login
{
  "username": "johndoe",  // or email
  "password": "secure123"
}
```

### 3. Chat Message
```javascript
// POST /chat
{
  "message": "I'm feeling anxious today",
  "language": "en",
  "emotion": {
    "emotion": "anxious",
    "confidence": 0.85
  }
}
```

## Troubleshooting

### Database Issues
If you encounter database errors:
```bash
rm app.db
python init_db.py
```

### Import Errors
Make sure all dependencies are installed:
```bash
pip install -r requirements_enhanced.txt
```

### Port Already in Use
Change the port in run.py or set PORT environment variable:
```bash
export PORT=5001
python run.py
```

## Next Steps for Further Enhancement

1. **Email Verification**: Implement email verification for new users
2. **Password Reset**: Add password reset functionality
3. **Advanced Analytics**: Create dashboard for mood trends
4. **Professional Integration**: Add therapist dashboard
5. **Mobile App**: Create React Native mobile app
6. **Real-time Chat**: Implement WebSockets for real-time updates
7. **AI Improvements**: Fine-tune Gemini prompts for better responses
8. **Crisis Detection**: Implement automatic crisis detection and intervention

## Support

For issues or questions, check the logs in the console output or create an issue in the project repository.
