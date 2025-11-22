"""
Migration script to add therapeutic intervention tables
Run this to add ThoughtJournal and TherapeuticExercise tables
"""

from app_enhanced import app, db
from models import ThoughtJournal, TherapeuticExercise

def migrate_therapeutic_tables():
    """Add therapeutic intervention tables to database"""
    with app.app_context():
        print("Creating therapeutic intervention tables...")
        
        try:
            # Create tables
            db.create_all()
            print("✓ Tables created successfully!")
            
            # Verify tables exist
            inspector = db.inspect(db.engine)
            tables = inspector.get_table_names()
            
            if 'thought_journals' in tables:
                print("✓ thought_journals table created")
            else:
                print("✗ thought_journals table NOT created")
            
            if 'therapeutic_exercises' in tables:
                print("✓ therapeutic_exercises table created")
            else:
                print("✗ therapeutic_exercises table NOT created")
            
            print("\nMigration complete!")
            
        except Exception as e:
            print(f"Error during migration: {e}")
            raise

if __name__ == '__main__':
    migrate_therapeutic_tables()
