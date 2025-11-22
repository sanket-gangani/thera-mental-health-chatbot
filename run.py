import os
import logging
from app_enhanced import app
from models import db, User, ChatSession, ChatMessage, MoodEntry, DepressionAssessment, EmergencyContact, UserActivity

@app.shell_context_processor
def make_shell_context():
    return {
        'db': db,
        'User': User,
        'ChatSession': ChatSession,
        'ChatMessage': ChatMessage,
        'MoodEntry': MoodEntry,
        'DepressionAssessment': DepressionAssessment,
        'EmergencyContact': EmergencyContact,
        'UserActivity': UserActivity
    }

if __name__ == '__main__':
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    logger = logging.getLogger(__name__)
    
    try:
        logger.info("Starting Thera Mental Health Chatbot...")
        logger.info(f"Environment: {os.environ.get('FLASK_ENV', 'development')}")
        
        port = int(os.environ.get('PORT', 5004))
        
        # Create database tables if they don't exist
        with app.app_context():
            db.create_all()
            logger.info("Database tables verified/created")
        
        logger.info(f"Server starting on http://localhost:{port}")
        app.run(host='0.0.0.0', port=port, debug=True)
        
    except Exception as e:
        logger.error(f"Failed to start the application: {str(e)}")
        raise
