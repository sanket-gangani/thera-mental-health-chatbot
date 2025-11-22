#!/usr/bin/env python3
"""
Database Inspection Tool
Shows all tables, data, and statistics from the SQLite database
"""

import sqlite3
import os
from datetime import datetime
from tabulate import tabulate

DB_PATH = 'instance/app.db'

def get_db_info():
    """Get basic database information"""
    if not os.path.exists(DB_PATH):
        print(f"❌ Database not found at: {DB_PATH}")
        return False
    
    size = os.path.getsize(DB_PATH)
    modified = datetime.fromtimestamp(os.path.getmtime(DB_PATH))
    
    print("=" * 70)
    print("📊 DATABASE INFORMATION")
    print("=" * 70)
    print(f"📁 Location: {os.path.abspath(DB_PATH)}")
    print(f"💾 Size: {size:,} bytes ({size/1024:.2f} KB)")
    print(f"🕐 Last Modified: {modified.strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    return True

def get_tables(conn):
    """Get all tables in the database"""
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;")
    tables = [row[0] for row in cursor.fetchall()]
    return tables

def get_table_info(conn, table_name):
    """Get column information for a table"""
    cursor = conn.cursor()
    cursor.execute(f"PRAGMA table_info({table_name});")
    columns = cursor.fetchall()
    return columns

def get_row_count(conn, table_name):
    """Get number of rows in a table"""
    cursor = conn.cursor()
    cursor.execute(f"SELECT COUNT(*) FROM {table_name};")
    return cursor.fetchone()[0]

def show_table_structure():
    """Show all tables and their structures"""
    if not os.path.exists(DB_PATH):
        return
    
    conn = sqlite3.connect(DB_PATH)
    tables = get_tables(conn)
    
    print("=" * 70)
    print("📋 DATABASE TABLES")
    print("=" * 70)
    
    for table in tables:
        row_count = get_row_count(conn, table)
        columns = get_table_info(conn, table)
        
        print(f"\n🗂️  Table: {table.upper()}")
        print(f"   Rows: {row_count}")
        print(f"   Columns: {len(columns)}")
        print()
        
        # Format column information
        col_data = []
        for col in columns:
            col_data.append([
                col[1],  # name
                col[2],  # type
                "✓" if col[3] else "",  # not null
                "✓" if col[5] else "",  # primary key
                col[4] if col[4] else ""  # default value
            ])
        
        print(tabulate(col_data, 
                      headers=['Column', 'Type', 'Not Null', 'Primary', 'Default'],
                      tablefmt='simple'))
    
    conn.close()

def show_users():
    """Show all users in the database"""
    if not os.path.exists(DB_PATH):
        return
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print("\n" + "=" * 70)
    print("👥 USERS")
    print("=" * 70)
    
    cursor.execute("""
        SELECT id, username, email, first_name, last_name, 
               is_active, is_verified, is_admin, created_at, last_login
        FROM users
        ORDER BY id
    """)
    
    users = cursor.fetchall()
    
    if not users:
        print("No users found.")
    else:
        user_data = []
        for user in users:
            user_data.append([
                user[0],  # id
                user[1],  # username
                user[2],  # email
                f"{user[3]} {user[4]}",  # full name
                "✓" if user[5] else "✗",  # active
                "✓" if user[6] else "✗",  # verified
                "✓" if user[7] else "✗",  # admin
                user[8][:10] if user[8] else "N/A",  # created
                user[9][:10] if user[9] else "Never"  # last login
            ])
        
        print(tabulate(user_data,
                      headers=['ID', 'Username', 'Email', 'Name', 'Active', 'Verified', 'Admin', 'Created', 'Last Login'],
                      tablefmt='grid'))
    
    conn.close()

def show_chat_sessions():
    """Show chat sessions"""
    if not os.path.exists(DB_PATH):
        return
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print("\n" + "=" * 70)
    print("💬 CHAT SESSIONS")
    print("=" * 70)
    
    cursor.execute("""
        SELECT cs.id, u.username, cs.session_start, cs.mood_start, cs.language,
               COUNT(cm.id) as message_count
        FROM chat_sessions cs
        JOIN users u ON cs.user_id = u.id
        LEFT JOIN chat_messages cm ON cs.id = cm.session_id
        GROUP BY cs.id
        ORDER BY cs.session_start DESC
        LIMIT 10
    """)
    
    sessions = cursor.fetchall()
    
    if not sessions:
        print("No chat sessions found.")
    else:
        session_data = []
        for session in sessions:
            session_data.append([
                session[0],  # id
                session[1],  # username
                session[2][:19] if session[2] else "N/A",  # start time
                session[3] or "N/A",  # mood
                session[4] or "en",  # language
                session[5]  # message count
            ])
        
        print(tabulate(session_data,
                      headers=['ID', 'User', 'Started', 'Mood', 'Lang', 'Messages'],
                      tablefmt='grid'))
    
    conn.close()

def show_mood_entries():
    """Show mood entries"""
    if not os.path.exists(DB_PATH):
        return
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print("\n" + "=" * 70)
    print("😊 MOOD ENTRIES")
    print("=" * 70)
    
    cursor.execute("""
        SELECT me.id, u.username, me.mood, me.intensity, me.timestamp, me.context
        FROM mood_entries me
        JOIN users u ON me.user_id = u.id
        ORDER BY me.timestamp DESC
        LIMIT 10
    """)
    
    moods = cursor.fetchall()
    
    if not moods:
        print("No mood entries found.")
    else:
        mood_data = []
        for mood in moods:
            context = mood[5][:30] + "..." if mood[5] and len(mood[5]) > 30 else (mood[5] or "N/A")
            mood_data.append([
                mood[0],  # id
                mood[1],  # username
                mood[2],  # mood
                mood[3] or "N/A",  # intensity
                mood[4][:19] if mood[4] else "N/A",  # timestamp
                context  # context
            ])
        
        print(tabulate(mood_data,
                      headers=['ID', 'User', 'Mood', 'Intensity', 'Timestamp', 'Context'],
                      tablefmt='grid'))
    
    conn.close()

def show_statistics():
    """Show database statistics"""
    if not os.path.exists(DB_PATH):
        return
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print("\n" + "=" * 70)
    print("📈 STATISTICS")
    print("=" * 70)
    
    stats = []
    
    # Total users
    cursor.execute("SELECT COUNT(*) FROM users")
    stats.append(["Total Users", cursor.fetchone()[0]])
    
    # Active users
    cursor.execute("SELECT COUNT(*) FROM users WHERE is_active = 1")
    stats.append(["Active Users", cursor.fetchone()[0]])
    
    # Admin users
    cursor.execute("SELECT COUNT(*) FROM users WHERE is_admin = 1")
    stats.append(["Admin Users", cursor.fetchone()[0]])
    
    # Total chat sessions
    cursor.execute("SELECT COUNT(*) FROM chat_sessions")
    stats.append(["Total Chat Sessions", cursor.fetchone()[0]])
    
    # Total messages
    cursor.execute("SELECT COUNT(*) FROM chat_messages")
    stats.append(["Total Messages", cursor.fetchone()[0]])
    
    # Total mood entries
    cursor.execute("SELECT COUNT(*) FROM mood_entries")
    stats.append(["Total Mood Entries", cursor.fetchone()[0]])
    
    # Total depression assessments
    cursor.execute("SELECT COUNT(*) FROM depression_assessments")
    stats.append(["Depression Assessments", cursor.fetchone()[0]])
    
    # Emergency contacts
    cursor.execute("SELECT COUNT(*) FROM emergency_contacts")
    stats.append(["Emergency Contacts", cursor.fetchone()[0]])
    
    print(tabulate(stats, headers=['Metric', 'Count'], tablefmt='grid'))
    
    conn.close()

def main():
    """Main function"""
    print("\n🔍 THERA CHATBOT - DATABASE INSPECTOR")
    print()
    
    if not get_db_info():
        return
    
    try:
        show_table_structure()
        show_statistics()
        show_users()
        show_chat_sessions()
        show_mood_entries()
        
        print("\n" + "=" * 70)
        print("✅ Inspection Complete!")
        print("=" * 70)
        print("\nTo query the database manually:")
        print(f"  sqlite3 '{DB_PATH}'")
        print("\nUseful SQLite commands:")
        print("  .tables              - List all tables")
        print("  .schema users        - Show table structure")
        print("  SELECT * FROM users; - Query data")
        print("  .quit                - Exit SQLite")
        print()
        
    except Exception as e:
        print(f"\n❌ Error: {e}")

if __name__ == "__main__":
    main()
