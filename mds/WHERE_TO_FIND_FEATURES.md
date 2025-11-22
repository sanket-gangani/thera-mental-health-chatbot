# 📍 Where to Find & Verify Each Feature

## 🎯 Quick Access Guide

### 🌐 Web Interfaces

| Feature | URL | Credentials |
|---------|-----|-------------|
| **Main App** | http://localhost:5004 | admin/admin123 |
| **Login Page** | http://localhost:5004/login_page | - |
| **Database Viewer** | Open `view_database.html` in browser | - |

### 💻 Command Line Tools

| Tool | Command | What It Shows |
|------|---------|---------------|
| **Database Checker** | `python3 check_database.py` | All database contents |
| **Database Init** | `python3 init_db.py` | Creates fresh database |
| **Run App** | `python3 run.py` | Starts the server |
| **SQLite CLI** | `sqlite3 instance/app.db` | Direct database access |

---

## 📂 File Locations

### Database Files
```
📁 instance/
  └── app.db (56 KB) - Your SQLite database
```

### Configuration Files
```
📄 config.py - App configuration (dev/test/prod)
📄 .env - Environment variables
📄 requirements_enhanced.txt - Python dependencies
```

### Core Application Files
```
📄 run.py - Application entry point
📄 app_enhanced.py - Main Flask application (912 lines)
📄 models.py - Database models (321 lines)
```

### Documentation
```
📄 SETUP_INSTRUCTIONS.md - Setup guide
📄 VERIFY_FEATURES.md - Feature verification guide
📄 LANGUAGE_FIX_SUMMARY.md - Translation debugging
📄 WHERE_TO_FIND_FEATURES.md - This file
```

### Tools
```
📄 check_database.py - Database inspection tool
📄 init_db.py - Database initialization
📄 view_database.html - Visual database viewer
```

---

## 🔍 How to See Each Feature

### 1. ✅ SQLite Database Running

**Visual Check:**
```bash
ls -lh instance/app.db
```
Output: `-rw-r--r-- 1 user staff 56K Oct 29 21:36 instance/app.db`

**Detailed Check:**
```bash
python3 check_database.py
```

**Direct Access:**
```bash
sqlite3 instance/app.db
.tables
```

**Location on Disk:**
```
/Users/sanketgangani/Downloads/comp/Main mp - Copy/instance/app.db
```

---

### 2. 👥 User Management System

**See Users in Database:**
```bash
python3 check_database.py
```
Look for "👤 USER ACCOUNTS" section

**SQL Query:**
```bash
sqlite3 instance/app.db "SELECT id, username, email, is_admin FROM users;"
```

**In Browser:**
1. Open `view_database.html`
2. See "User Accounts" table

**Test Registration:**
1. Go to http://localhost:5004/login_page
2. Click "Sign Up"
3. Create new user
4. Run `python3 check_database.py` again
5. See new user added!

---

### 3. 🔐 Password Hashing

**See Hashed Passwords:**
```bash
sqlite3 instance/app.db "SELECT username, password_hash FROM users LIMIT 2;"
```

Output will show:
```
admin|pbkdf2:sha256:600000$65Uvn2hjS9vDkjee$15ecdfcdfec092f8b01aa0aa767b2e0dd8e5303ae0e373da18dfcce8cb86a068
```

**Verify:**
- ✅ Password is NOT plain text
- ✅ Starts with `pbkdf2:sha256:600000`
- ✅ Long random string

---

### 4. 💬 Chat Sessions & Messages

**See Chat Data:**
```bash
python3 check_database.py
```
Look for "💬 CHAT DATA" section

**After Chatting:**
1. Login to http://localhost:5004
2. Send some messages
3. Run `python3 check_database.py`
4. See:
   - Total Sessions: 1 (or more)
   - Total Messages: 2+ (user + bot)

**SQL Query:**
```bash
sqlite3 instance/app.db "SELECT * FROM chat_sessions;"
sqlite3 instance/app.db "SELECT * FROM chat_messages;"
```

---

### 5. 😊 Mood Tracking

**See Mood Entries:**
```bash
python3 check_database.py
```
Look for "😊 MOOD ENTRIES" section

**After Mood Tracking:**
1. Login to app
2. Enable mood tracking in settings
3. Allow camera
4. Chat with emotion detection
5. Run `python3 check_database.py`
6. See mood entries!

**SQL Query:**
```bash
sqlite3 instance/app.db "SELECT * FROM mood_entries;"
```

---

### 6. 🚨 Emergency Contacts

**See Emergency Contacts:**
```bash
sqlite3 instance/app.db "SELECT * FROM emergency_contacts;"
```

**Add Emergency Contact:**
1. Register new user
2. Fill in emergency contact fields
3. Check database:
```bash
python3 check_database.py
```

---

### 7. 🏥 Depression Assessments

**See Assessments:**
```bash
sqlite3 instance/app.db "SELECT * FROM depression_assessments;"
```

**Location in Code:**
- File: `models.py`
- Lines: 280-321
- Class: `DepressionAssessment`

---

### 8. 📊 All Database Tables

**List All Tables:**
```bash
sqlite3 instance/app.db ".tables"
```

Output:
```
chat_messages              mood_entries
chat_sessions              user_activities
depression_assessments     user_emergency_contacts
emergency_contacts         users
```

**See Table Structure:**
```bash
sqlite3 instance/app.db ".schema users"
```

---

### 9. 🌍 Language Translation

**Test Translation:**
1. Login to http://localhost:5004
2. Click settings (⚙️)
3. Select "Spanish"
4. Click "Save Settings"
5. Send message: "Hello"
6. Response should be in Spanish!

**Check Logs:**
- Terminal: See translation logs
- Browser Console (F12): See language being sent

---

### 10. 🔒 Security Features

**Session Management:**
```bash
# Browser DevTools (F12)
# Application → Cookies
# See session cookie
```

**CSRF Protection:**
- File: `config.py`
- Line: 47
- `WTF_CSRF_ENABLED = False` (for testing)

**SQL Injection Protection:**
- Using SQLAlchemy ORM
- All queries parameterized
- No raw SQL strings

---

## 📈 Real-Time Monitoring

### Server Logs
Watch terminal where you ran `python3 run.py`:
```
INFO:app_enhanced:Chat request - Language: en
INFO:app_enhanced:Gemini response (first 100 chars): ...
INFO:sqlalchemy.engine.Engine:INSERT INTO chat_messages...
```

### Browser Console
Press F12 → Console tab:
```javascript
Sending message with language: en
```

### Database Changes
Run repeatedly to see changes:
```bash
watch -n 2 "python3 check_database.py"
```

---

## 🎨 Visual Tools

### 1. Database Viewer (HTML)
```bash
open view_database.html
```
- Beautiful visual interface
- Shows all tables
- User-friendly display

### 2. Database Checker (CLI)
```bash
python3 check_database.py
```
- Detailed statistics
- Recent data
- Table counts

### 3. SQLite Browser (Optional)
Download: https://sqlitebrowser.org/
```bash
# Open with:
open -a "DB Browser for SQLite" instance/app.db
```

---

## 🧪 Testing Workflow

### Quick 2-Minute Test:

```bash
# 1. Check database
python3 check_database.py

# 2. Open app in browser
open http://localhost:5004

# 3. Login
# Username: admin
# Password: admin123

# 4. Send a message
# Type: "Hello"

# 5. Check database again
python3 check_database.py

# You should see:
# - Chat Sessions: 1
# - Chat Messages: 2
```

---

## 📱 Mobile Testing

### On Same Network:
1. Find your IP: `ifconfig | grep inet`
2. Open on phone: `http://YOUR_IP:5004`
3. Test all features!

---

## 🔧 Troubleshooting

### Can't find database?
```bash
find . -name "*.db" -type f
```

### Database locked?
```bash
lsof instance/app.db
# Kill processes if needed
```

### Want fresh start?
```bash
rm instance/app.db
python3 init_db.py
```

---

## 📞 Quick Reference

| What You Want | Command |
|---------------|---------|
| See all data | `python3 check_database.py` |
| See users | `sqlite3 instance/app.db "SELECT * FROM users;"` |
| See chats | `sqlite3 instance/app.db "SELECT * FROM chat_messages;"` |
| Reset database | `rm instance/app.db && python3 init_db.py` |
| Check if running | `lsof -i :5004` |
| View in browser | `open view_database.html` |

---

## ✅ Feature Verification Checklist

Run these commands in order:

```bash
# 1. Database exists?
ls -lh instance/app.db
# ✓ Should show ~56KB file

# 2. Tables created?
sqlite3 instance/app.db ".tables"
# ✓ Should show 8 tables

# 3. Users exist?
python3 check_database.py
# ✓ Should show 2 users (admin + testuser)

# 4. Server running?
lsof -i :5004
# ✓ Should show python3 process

# 5. Can access app?
curl -I http://localhost:5004
# ✓ Should return HTTP 302 (redirect to login)

# 6. Can login?
# Open browser: http://localhost:5004
# Login with: admin/admin123
# ✓ Should see chat interface

# 7. Can chat?
# Send message in browser
# ✓ Should get AI response

# 8. Data saved?
python3 check_database.py
# ✓ Should show increased message count
```

**All ✓ = Everything Working! 🎉**
