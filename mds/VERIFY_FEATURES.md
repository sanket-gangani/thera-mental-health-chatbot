# 🔍 How to Verify All Features Are Working

## ✅ Current Status

**Database**: ✓ Running (56 KB SQLite database)
**Tables**: ✓ 8 tables created
**Users**: ✓ 2 users (admin + testuser)
**Server**: ✓ Running on http://localhost:5004

---

## 1. 🗄️ Check Database (SQLite)

### Quick Check:
```bash
cd "/Users/sanketgangani/Downloads/comp/Main mp - Copy"
python3 check_database.py
```

### Manual Database Access:
```bash
sqlite3 instance/app.db
```

Then try these SQL commands:
```sql
-- List all tables
.tables

-- See table structure
.schema users

-- View all users
SELECT * FROM users;

-- Count records in each table
SELECT 'users' as table_name, COUNT(*) as count FROM users
UNION ALL
SELECT 'chat_sessions', COUNT(*) FROM chat_sessions
UNION ALL
SELECT 'chat_messages', COUNT(*) FROM chat_messages
UNION ALL
SELECT 'mood_entries', COUNT(*) FROM mood_entries;

-- Exit
.quit
```

### Database Location:
```
/Users/sanketgangani/Downloads/comp/Main mp - Copy/instance/app.db
```

---

## 2. 👤 Test User Authentication

### A. Login Test
1. Go to: http://localhost:5004
2. Try logging in with:
   - **Admin**: `admin` / `admin123`
   - **Test User**: `testuser` / `test123`
3. ✅ Should redirect to chat interface

### B. Registration Test
1. Go to: http://localhost:5004/login_page
2. Click "Sign Up"
3. Fill in the form:
   - Name: Your Name
   - Username: newuser
   - Email: test@test.com
   - Password: test123
   - Emergency Contact (optional)
4. Click "Sign Up"
5. ✅ Should auto-login and redirect to chat

### C. Verify in Database:
```bash
python3 check_database.py
```
You should see your new user!

---

## 3. 💬 Test Chat Features

### A. Basic Chat
1. Login to the app
2. Type a message: "Hello, how are you?"
3. ✅ Should get AI response from Gemini

### B. Language Translation
1. Click settings icon (⚙️)
2. Select a language (e.g., Spanish)
3. Click "Save Settings"
4. ✅ Should see green confirmation message
5. Send a message
6. ✅ Response should be in selected language

### C. Check Chat Data in Database:
```bash
python3 check_database.py
```
Look for:
- Chat Sessions count increased
- Chat Messages count increased

---

## 4. 😊 Test Mood Tracking

### A. Enable Mood Tracking
1. Click settings icon (⚙️)
2. Toggle "Enable Mood Tracking"
3. Allow camera access when prompted
4. ✅ Should see mood status indicator

### B. Check Mood Data:
```bash
python3 check_database.py
```
Look for mood entries in the database.

---

## 5. 🔐 Test Security Features

### A. Password Hashing
Check that passwords are hashed:
```bash
sqlite3 instance/app.db "SELECT username, password_hash FROM users LIMIT 2;"
```
✅ Should see long hashed strings (not plain text)

### B. Session Management
1. Login to the app
2. Open browser DevTools (F12)
3. Go to Application → Cookies
4. ✅ Should see session cookie

### C. Login Required
1. Try accessing: http://localhost:5004/
2. Without logging in
3. ✅ Should redirect to login page

---

## 6. 📊 View Real-Time Logs

### Server Logs (Terminal):
Watch the terminal where you ran `python3 run.py`

You should see:
```
INFO:app_enhanced:Chat request - Language: en, Message: Hello...
INFO:app_enhanced:Gemini response (first 100 chars): ...
INFO:app_enhanced:Detected language: en, Target: en
```

### Browser Console Logs:
1. Open DevTools (F12)
2. Go to Console tab
3. Send a chat message
4. ✅ Should see: `Sending message with language: en`

---

## 7. 🔧 Test API Endpoints

### Using curl:

**Login:**
```bash
curl -X POST http://localhost:5004/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'
```

**Chat (after login):**
```bash
curl -X POST http://localhost:5004/chat \
  -H "Content-Type: application/json" \
  -b cookies.txt \
  -d '{"message":"Hello","language":"en"}'
```

---

## 8. 📈 View Database Statistics

Run the checker script anytime:
```bash
python3 check_database.py
```

You'll see:
- ✅ Total users
- ✅ Active users  
- ✅ Admin users
- ✅ Chat sessions
- ✅ Total messages
- ✅ Mood entries
- ✅ Depression assessments
- ✅ Emergency contacts

---

## 9. 🎯 Feature Checklist

Use this checklist to verify each feature:

### Database Features:
- [ ] SQLite database exists at `instance/app.db`
- [ ] 8 tables created (users, chat_sessions, chat_messages, etc.)
- [ ] Can query database with `sqlite3` command
- [ ] Data persists after server restart

### Authentication:
- [ ] Can login with username
- [ ] Can login with email
- [ ] Can register new user
- [ ] Passwords are hashed (not plain text)
- [ ] Session persists across page refreshes
- [ ] Logout clears session

### Chat Features:
- [ ] Can send messages
- [ ] Receives AI responses from Gemini
- [ ] Language translation works
- [ ] Messages saved to database
- [ ] Chat history persists

### Mood Tracking:
- [ ] Can enable/disable mood tracking
- [ ] Camera permission requested
- [ ] Mood data saved to database
- [ ] Can view mood history

### User Profile:
- [ ] User has first name, last name
- [ ] Email stored
- [ ] Created date tracked
- [ ] Last login tracked
- [ ] Admin role works

### Emergency Contacts:
- [ ] Can add during registration
- [ ] Stored in database
- [ ] Linked to user

---

## 10. 🐛 Troubleshooting

### Database not found?
```bash
# Check if it exists
ls -la instance/app.db

# If not, run:
python3 init_db.py
```

### Can't see new data?
```bash
# Refresh the database check
python3 check_database.py
```

### Server not responding?
```bash
# Check if server is running
lsof -i :5004

# Restart server
python3 run.py
```

### Database locked?
```bash
# Close all connections and restart
pkill -f "python3 run.py"
python3 run.py
```

---

## 11. 🎨 Visual Verification

### In the Browser:

**Login Page:**
- ✅ Beautiful glass morphism design
- ✅ Animated background
- ✅ Login and Sign Up forms

**Chat Interface:**
- ✅ Modern chat bubbles
- ✅ Settings icon (⚙️)
- ✅ Language selector
- ✅ Mood tracking toggle
- ✅ Logout button

**Settings Modal:**
- ✅ Language dropdown (20+ languages)
- ✅ Mood tracking toggle
- ✅ Depression score toggle
- ✅ Save/Cancel buttons
- ✅ Green confirmation on save

---

## 12. 📱 Quick Test Workflow

**5-Minute Full Test:**

1. **Check Database** (30 sec)
   ```bash
   python3 check_database.py
   ```

2. **Login** (30 sec)
   - Go to http://localhost:5004
   - Login as admin/admin123

3. **Send Chat** (1 min)
   - Send: "Hello"
   - Verify AI response

4. **Change Language** (1 min)
   - Open settings
   - Select Spanish
   - Save
   - Send message
   - Verify Spanish response

5. **Check Database Again** (30 sec)
   ```bash
   python3 check_database.py
   ```
   - Verify chat_sessions increased
   - Verify chat_messages increased

6. **Register New User** (1 min)
   - Logout
   - Sign up as newuser
   - Verify auto-login

7. **Final Database Check** (30 sec)
   ```bash
   python3 check_database.py
   ```
   - Verify 3 users now

✅ **All features working if all steps pass!**

---

## 📞 Need Help?

Run the database checker anytime:
```bash
python3 check_database.py
```

Check server logs in the terminal where you ran `python3 run.py`

Check browser console (F12) for frontend errors
