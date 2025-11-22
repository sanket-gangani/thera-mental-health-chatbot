#!/usr/bin/env python3
"""
Migration script to update depression_assessments table
Adds new columns for multi-assessment support (PHQ9, GAD7, etc.)
"""

import sqlite3
import os

DB_PATH = 'instance/app.db'

def migrate_database():
    """Add new columns to depression_assessments table"""
    
    if not os.path.exists(DB_PATH):
        print(f"❌ Database not found at {DB_PATH}")
        return False
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        print("🔄 Migrating depression_assessments table...")
        
        # Check if new columns already exist
        cursor.execute("PRAGMA table_info(depression_assessments)")
        columns = [col[1] for col in cursor.fetchall()]
        
        # Add new columns if they don't exist
        new_columns = [
            ("assessment_type", "VARCHAR(20)"),
            ("score", "INTEGER"),
            ("severity", "VARCHAR(50)"),
            ("responses", "JSON"),
            ("recommendations", "JSON")
        ]
        
        for col_name, col_type in new_columns:
            if col_name not in columns:
                print(f"  Adding column: {col_name}")
                cursor.execute(f"ALTER TABLE depression_assessments ADD COLUMN {col_name} {col_type}")
            else:
                print(f"  ✓ Column already exists: {col_name}")
        
        conn.commit()
        print("✅ Migration completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Migration failed: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()

if __name__ == "__main__":
    print("\n" + "="*60)
    print("DATABASE MIGRATION - Assessment Table Update")
    print("="*60 + "\n")
    
    success = migrate_database()
    
    if success:
        print("\n✅ Database is ready for clinical assessments!")
        print("   You can now use PHQ-9 and GAD-7 assessments.\n")
    else:
        print("\n❌ Migration failed. Please check the error above.\n")
