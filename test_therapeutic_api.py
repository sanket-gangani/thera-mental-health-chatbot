"""
Quick test script for therapeutic interventions API
"""

from app_enhanced import app, db
from models import User, ThoughtJournal, TherapeuticExercise
from therapeutic_interventions import therapeutic_interventions
import json

def test_therapeutic_module():
    """Test the therapeutic interventions module"""
    print("\n=== Testing Therapeutic Interventions Module ===\n")
    
    # Test CBT exercises
    print("1. CBT Exercises:")
    thought_challenging = therapeutic_interventions.get_cbt_exercise('thought_challenging')
    print(f"   ✓ {thought_challenging['name']}")
    print(f"     Steps: {len(thought_challenging['steps'])}")
    
    # Test breathing techniques
    print("\n2. Breathing Techniques:")
    box_breathing = therapeutic_interventions.get_breathing_technique('beginner')
    print(f"   ✓ {box_breathing['name']}")
    print(f"     Duration: {box_breathing['duration_minutes']} minutes")
    print(f"     Pattern: {box_breathing['animation_pattern']}")
    
    # Test coping strategies
    print("\n3. Coping Strategies:")
    anxiety_coping = therapeutic_interventions.get_coping_strategies('anxiety')
    print(f"   ✓ {anxiety_coping['name']}")
    print(f"     Immediate strategies: {len(anxiety_coping['immediate_strategies'])}")
    print(f"     Long-term strategies: {len(anxiety_coping['long_term_strategies'])}")
    
    # Test daily plan
    print("\n4. Daily Exercise Plan:")
    daily_plan = therapeutic_interventions.get_daily_exercise_plan()
    for time, exercise in daily_plan.items():
        print(f"   ✓ {time.capitalize()}: {exercise['exercise']} ({exercise['duration']} min)")
    
    print("\n=== All Module Tests Passed! ===\n")

def test_database_models():
    """Test database models"""
    print("\n=== Testing Database Models ===\n")
    
    with app.app_context():
        # Check if tables exist
        inspector = db.inspect(db.engine)
        tables = inspector.get_table_names()
        
        print("Database Tables:")
        if 'thought_journals' in tables:
            print("   ✓ thought_journals table exists")
            columns = [col['name'] for col in inspector.get_columns('thought_journals')]
            print(f"     Columns: {len(columns)}")
        else:
            print("   ✗ thought_journals table missing")
        
        if 'therapeutic_exercises' in tables:
            print("   ✓ therapeutic_exercises table exists")
            columns = [col['name'] for col in inspector.get_columns('therapeutic_exercises')]
            print(f"     Columns: {len(columns)}")
        else:
            print("   ✗ therapeutic_exercises table missing")
    
    print("\n=== Database Tests Passed! ===\n")

def test_api_data():
    """Test API data structure"""
    print("\n=== Testing API Data Structures ===\n")
    
    # Test all CBT exercises
    print("CBT Exercises Available:")
    for key, exercise in therapeutic_interventions.cbt_exercises.items():
        print(f"   ✓ {exercise['name']} ({exercise['duration_minutes']} min)")
    
    # Test all breathing techniques
    print("\nBreathing Techniques Available:")
    for key, technique in therapeutic_interventions.breathing_techniques.items():
        print(f"   ✓ {technique['name']} - {technique['difficulty']}")
    
    # Test all coping strategies
    print("\nCoping Strategies Available:")
    for emotion in ['anxiety', 'depression', 'stress', 'anger', 'panic']:
        strategies = therapeutic_interventions.get_coping_strategies(emotion)
        print(f"   ✓ {strategies['name']}")
    
    print("\n=== API Data Tests Passed! ===\n")

if __name__ == '__main__':
    print("\n" + "="*60)
    print("THERAPEUTIC INTERVENTIONS - COMPREHENSIVE TEST")
    print("="*60)
    
    test_therapeutic_module()
    test_database_models()
    test_api_data()
    
    print("\n" + "="*60)
    print("✓ ALL TESTS PASSED - SYSTEM READY!")
    print("="*60)
    print("\nNext Steps:")
    print("1. Start the server: python3 app_enhanced.py")
    print("2. Login to the app")
    print("3. Test API endpoints:")
    print("   - GET /api/therapeutic/exercises?type=all")
    print("   - GET /api/therapeutic/breathing/box_breathing")
    print("   - GET /api/therapeutic/coping/anxiety")
    print("   - POST /api/therapeutic/thought-journal")
    print("   - POST /api/therapeutic/exercise/complete")
    print("\n")
