#!/usr/bin/env python3
"""
Simple Database Checker - Shows what's in your database
"""

import sqlite3
import os
from datetime import datetime

DB_PATH = 'instance/app.db'

print("\n" + "="*70)
print("🔍 THERA CHATBOT - DATABASE CHECKER")
print("="*70 + "\n")

# Check if database exists
if not os.path.exists(DB_PATH):
    print(f"❌ Database not found at: {DB_PATH}")
    print("   Run the app first to create the database!")
    exit(1)

# Get database info
size = os.path.getsize(DB_PATH)
modified = datetime.fromtimestamp(os.path.getmtime(DB_PATH))

print("📁 DATABASE FILE")
print(f"   Location: {os.path.abspath(DB_PATH)}")
print(f"   Size: {size:,} bytes ({size/1024:.2f} KB)")
print(f"   Last Modified: {modified.strftime('%Y-%m-%d %H:%M:%S')}")
print()

# Connect to database
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Get all tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;")
tables = [row[0] for row in cursor.fetchall()]

print("="*70)
print("📋 TABLES IN DATABASE")
print("="*70)

for table in tables:
    cursor.execute(f"SELECT COUNT(*) FROM {table}")
    count = cursor.fetchone()[0]
    print(f"  ✓ {table:<30} ({count} rows)")

print()

# Show detailed statistics
print("="*70)
print("📊 STATISTICS")
print("="*70)

# Users
cursor.execute("SELECT COUNT(*) FROM users")
total_users = cursor.fetchone()[0]
cursor.execute("SELECT COUNT(*) FROM users WHERE is_active = 1")
active_users = cursor.fetchone()[0]
cursor.execute("SELECT COUNT(*) FROM users WHERE is_admin = 1")
admin_users = cursor.fetchone()[0]

print(f"\n👥 USERS:")
print(f"   Total Users: {total_users}")
print(f"   Active Users: {active_users}")
print(f"   Admin Users: {admin_users}")

# Chat data
cursor.execute("SELECT COUNT(*) FROM chat_sessions")
sessions = cursor.fetchone()[0]
cursor.execute("SELECT COUNT(*) FROM chat_messages")
messages = cursor.fetchone()[0]

print(f"\n💬 CHAT DATA:")
print(f"   Total Sessions: {sessions}")
print(f"   Total Messages: {messages}")
if sessions > 0:
    print(f"   Avg Messages/Session: {messages/sessions:.1f}")

# Mood data
cursor.execute("SELECT COUNT(*) FROM mood_entries")
moods = cursor.fetchone()[0]
print(f"\n😊 MOOD TRACKING:")
print(f"   Total Mood Entries: {moods}")

# Depression assessments
cursor.execute("SELECT COUNT(*) FROM depression_assessments")
assessments = cursor.fetchone()[0]
print(f"\n🏥 ASSESSMENTS:")
print(f"   Depression Assessments: {assessments}")

# Emergency contacts
cursor.execute("SELECT COUNT(*) FROM emergency_contacts")
contacts = cursor.fetchone()[0]
print(f"\n🚨 EMERGENCY CONTACTS:")
print(f"   Total Contacts: {contacts}")

# Therapeutic data
cursor.execute("SELECT COUNT(*) FROM thought_journals")
journals = cursor.fetchone()[0]
cursor.execute("SELECT COUNT(*) FROM therapeutic_exercises")
exercises = cursor.fetchone()[0]
print(f"\n🧘 THERAPEUTIC TOOLS:")
print(f"   Thought Journals: {journals}")
print(f"   Exercise Completions: {exercises}")

# Personalized care data
cursor.execute("SELECT COUNT(*) FROM mental_health_profiles")
profiles = cursor.fetchone()[0]
cursor.execute("SELECT COUNT(*) FROM goals")
goals = cursor.fetchone()[0]
cursor.execute("SELECT COUNT(*) FROM treatment_recommendations")
recommendations = cursor.fetchone()[0]
print(f"\n👨‍⚕️ PERSONALIZED CARE:")
print(f"   Mental Health Profiles: {profiles}")
print(f"   Active Goals: {goals}")
print(f"   Treatment Recommendations: {recommendations}")

# Show actual users
print("\n" + "="*70)
print("👤 USER ACCOUNTS")
print("="*70)

cursor.execute("""
    SELECT id, username, email, first_name, last_name, 
           is_active, is_verified, is_admin, created_at
    FROM users
    ORDER BY id
""")

users = cursor.fetchall()

if users:
    for user in users:
        print(f"\n  User #{user[0]}")
        print(f"    Username: {user[1]}")
        print(f"    Email: {user[2]}")
        print(f"    Name: {user[3]} {user[4]}")
        print(f"    Status: {'✓ Active' if user[5] else '✗ Inactive'} | {'✓ Verified' if user[6] else '✗ Unverified'} | {'👑 Admin' if user[7] else '👤 User'}")
        print(f"    Created: {user[8][:10] if user[8] else 'N/A'}")
else:
    print("  No users found")

# Show recent chat sessions
print("\n" + "="*70)
print("💬 RECENT CHAT SESSIONS")
print("="*70)

cursor.execute("""
    SELECT cs.id, u.username, cs.session_start, cs.mood_start, cs.language,
           (SELECT COUNT(*) FROM chat_messages WHERE session_id = cs.id) as msg_count
    FROM chat_sessions cs
    JOIN users u ON cs.user_id = u.id
    ORDER BY cs.session_start DESC
    LIMIT 5
""")

sessions = cursor.fetchall()

if sessions:
    for session in sessions:
        print(f"\n  Session #{session[0]}")
        print(f"    User: {session[1]}")
        print(f"    Started: {session[2][:19] if session[2] else 'N/A'}")
        print(f"    Mood: {session[3] or 'Not recorded'}")
        print(f"    Language: {session[4] or 'en'}")
        print(f"    Messages: {session[5]}")
else:
    print("  No chat sessions yet")

# Show recent moods
print("\n" + "="*70)
print("😊 RECENT MOOD ENTRIES")
print("="*70)

cursor.execute("""
    SELECT me.id, u.username, me.mood, me.intensity, me.timestamp
    FROM mood_entries me
    JOIN users u ON me.user_id = u.id
    ORDER BY me.timestamp DESC
    LIMIT 5
""")

moods = cursor.fetchall()

if moods:
    for mood in moods:
        print(f"\n  Mood #{mood[0]}")
        print(f"    User: {mood[1]}")
        print(f"    Mood: {mood[2]}")
        print(f"    Intensity: {mood[3] or 'N/A'}/10")
        print(f"    Time: {mood[4][:19] if mood[4] else 'N/A'}")
else:
    print("  No mood entries yet")

# Show mental health profiles
print("\n" + "="*70)
print("👨‍⚕️ MENTAL HEALTH PROFILES")
print("="*70)

cursor.execute("""
    SELECT mhp.id, u.username, mhp.primary_concerns, mhp.severity_level, 
           mhp.communication_style, mhp.created_at
    FROM mental_health_profiles mhp
    JOIN users u ON mhp.user_id = u.id
    ORDER BY mhp.created_at DESC
    LIMIT 5
""")

profiles = cursor.fetchall()

if profiles:
    for profile in profiles:
        print(f"\n  Profile #{profile[0]}")
        print(f"    User: {profile[1]}")
        print(f"    Concerns: {profile[2] or 'None set'}")
        print(f"    Severity: {profile[3] or 'Not assessed'}")
        print(f"    Style: {profile[4] or 'balanced'}")
        print(f"    Created: {profile[5][:10] if profile[5] else 'N/A'}")
else:
    print("  No profiles yet - users can create them in My Care Plan")

# Show goals
print("\n" + "="*70)
print("🎯 USER GOALS")
print("="*70)

cursor.execute("""
    SELECT g.id, u.username, g.title, g.progress, g.status, g.category
    FROM goals g
    JOIN users u ON g.user_id = u.id
    ORDER BY g.created_at DESC
    LIMIT 5
""")

goals = cursor.fetchall()

if goals:
    for goal in goals:
        status_icon = '✅' if goal[4] == 'completed' else '🎯'
        print(f"\n  {status_icon} Goal #{goal[0]}")
        print(f"    User: {goal[1]}")
        print(f"    Title: {goal[2]}")
        print(f"    Progress: {goal[3]}%")
        print(f"    Status: {goal[4]}")
        print(f"    Category: {goal[5]}")
else:
    print("  No goals yet - users can create them in My Care Plan")

# Show recent assessments
print("\n" + "="*70)
print("📋 RECENT ASSESSMENTS")
print("="*70)

cursor.execute("""
    SELECT da.id, u.username, da.assessment_type, da.score, da.severity, da.timestamp
    FROM depression_assessments da
    JOIN users u ON da.user_id = u.id
    ORDER BY da.timestamp DESC
    LIMIT 5
""")

assessments = cursor.fetchall()

if assessments:
    for assessment in assessments:
        print(f"\n  Assessment #{assessment[0]}")
        print(f"    User: {assessment[1]}")
        print(f"    Type: {assessment[2]}")
        print(f"    Score: {assessment[3]}")
        print(f"    Severity: {assessment[4]}")
        print(f"    Date: {assessment[5][:10] if assessment[5] else 'N/A'}")
else:
    print("  No assessments yet - users can take PHQ-9 or GAD-7")

conn.close()

print("\n" + "="*70)
print("✅ DATABASE IS WORKING!")
print("="*70)

print("\n💡 HOW TO USE:")
print("   1. All data is stored in SQLite database (not CSV)")
print("   2. Login at http://localhost:5004")
print("   3. Start chatting to see data populate")
print("   4. Run this script anytime to check database")

print("\n🔧 MANUAL DATABASE ACCESS:")
print(f"   sqlite3 '{DB_PATH}'")
print("   Then try: SELECT * FROM users;")

print()
