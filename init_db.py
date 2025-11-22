"""
Database initialization script
Creates all tables and optionally adds sample data
"""
import os
import sys
from app_enhanced import app, db
from models import User, ChatSession, ChatMessage, MoodEntry, DepressionAssessment, EmergencyContact, UserActivity

def init_database():
    """Initialize the database with tables"""
    with app.app_context():
        # Drop all tables (be careful in production!)
        print("Dropping existing tables...")
        db.drop_all()
        
        # Create all tables
        print("Creating database tables...")
        db.create_all()
        print("✓ Database tables created successfully!")
        
        # Create a default admin user
        print("\nCreating default admin user...")
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            admin = User(
                username='admin',
                email='admin@thera.com',
                first_name='Admin',
                last_name='User',
                is_admin=True,
                is_verified=True,
                is_active=True
            )
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print(f"✓ Admin user created: username='admin', password='admin123'")
        else:
            print("✓ Admin user already exists")
        
        # Create a test user
        print("\nCreating test user...")
        test_user = User.query.filter_by(username='testuser').first()
        if not test_user:
            test_user = User(
                username='testuser',
                email='test@example.com',
                first_name='Test',
                last_name='User',
                is_verified=True,
                is_active=True
            )
            test_user.set_password('test123')
            db.session.add(test_user)
            db.session.commit()
            print(f"✓ Test user created: username='testuser', password='test123'")
        else:
            print("✓ Test user already exists")
        
        print("\n" + "="*50)
        print("Database initialization complete!")
        print("="*50)
        print("\nYou can now run the application with:")
        print("  python run.py")
        print("\nDefault login credentials:")
        print("  Admin: username='admin', password='admin123'")
        print("  Test:  username='testuser', password='test123'")

if __name__ == '__main__':
    try:
        init_database()
    except Exception as e:
        print(f"\n❌ Error initializing database: {e}")
        sys.exit(1)
