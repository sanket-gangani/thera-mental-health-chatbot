# 🗄️ Database Guide - How to View Your Data

## 3 Easy Ways to See Your Database

### ✅ Method 1: Python Script (Recommended)

**Run this command:**
```bash
cd "Main mp - Copy"
python3 check_database.py
```

**What you'll see:**
```
======================================================================
🔍 THERA CHATBOT - DATABASE CHECKER
======================================================================

📁 DATABASE FILE
   Location: /Users/.../instance/app.db
   Size: 245,760 bytes (240.00 KB)
   Last Modified: 2025-10-30 02:41:22

======================================================================
📋 TABLES IN DATABASE
======================================================================
  ✓ chat_messages                (15 rows)
  ✓ chat_sessions                (3 rows)
  ✓ depression_assessments       (2 rows)
  ✓ emergency_contacts           (0 rows)
  ✓ goals                        (5 rows)
  ✓ mental_health_profiles       (1 rows)
  ✓ mood_entries                 (10 rows)
  ✓ therapeutic_exercises        (8 rows)
  ✓ thought_journals             (4 rows)
  ✓ treatment_recommendations    (0 rows)
  ✓ users                        (2 rows)

======================================================================
📊 STATISTICS
======================================================================

👥 USERS:
   Total Users: 2
   Active Users: 2
   Admin Users: 1

💬 CHAT DATA:
   Total Sessions: 3
   Total Messages: 15
   Avg Messages/Session: 5.0

😊 MOOD TRACKING:
   Total Mood Entries: 10

🏥 ASSESSMENTS:
   Depression Assessments: 2

🧘 THERAPEUTIC TOOLS:
   Thought Journals: 4
   Exercise Completions: 8

👨‍⚕️ PERSONALIZED CARE:
   Mental Health Profiles: 1
   Active Goals: 5
   Treatment Recommendations: 0
```

---

### ✅ Method 2: SQLite Browser (Visual)

**Step 1: Install DB Browser**
```bash
# Mac
brew install --cask db-browser-for-sqlite

# Or download from: https://sqlitebrowser.org/
```

**Step 2: Open Database**
1. Launch DB Browser for SQLite
2. Click "Open Database"
3. Navigate to: `Main mp - Copy/instance/app.db`
4. Browse tables visually!

**What you can do:**
- ✅ View all tables in tabs
- ✅ Sort and filter data
- ✅ Run custom SQL queries
- ✅ Export data to CSV/JSON
- ✅ See table schemas

---

### ✅ Method 3: Command Line (SQLite)

**Open database:**
```bash
cd "Main mp - Copy"
sqlite3 instance/app.db
```

**Useful commands:**
```sql
-- List all tables
.tables

-- See table structure
.schema users

-- View all users
SELECT * FROM users;

-- View mental health profiles
SELECT u.username, mhp.primary_concerns, mhp.severity_level
FROM mental_health_profiles mhp
JOIN users u ON mhp.user_id = u.id;

-- View goals with progress
SELECT u.username, g.title, g.progress, g.status
FROM goals g
JOIN users u ON g.user_id = u.id
ORDER BY g.created_at DESC;

-- View recent assessments
SELECT u.username, da.assessment_type, da.score, da.severity
FROM depression_assessments da
JOIN users u ON da.user_id = u.id
ORDER BY da.timestamp DESC;

-- View mood entries
SELECT u.username, me.mood, me.intensity, me.timestamp
FROM mood_entries me
JOIN users u ON me.user_id = u.id
ORDER BY me.timestamp DESC
LIMIT 10;

-- View therapeutic exercises
SELECT u.username, te.exercise_type, te.exercise_name, te.completed
FROM therapeutic_exercises te
JOIN users u ON te.user_id = u.id
ORDER BY te.timestamp DESC;

-- Exit
.quit
```

---

## 📊 Database Tables Explained

### Core Tables

#### 1. **users**
Stores user accounts
```
- id, username, email, password_hash
- first_name, last_name, date_of_birth
- is_active, is_verified, is_admin
- created_at, updated_at
```

#### 2. **chat_sessions**
Tracks conversation sessions
```
- id, user_id, session_start, session_end
- mood_start, mood_end, language
- sentiment_score, crisis_detected
```

#### 3. **chat_messages**
Individual messages
```
- id, session_id, user_id
- message_text, is_user_message
- sentiment, emotion, timestamp
```

#### 4. **mood_entries**
Mood tracking data
```
- id, user_id, mood, intensity
- notes, tags, timestamp
```

### Assessment Tables

#### 5. **depression_assessments**
PHQ-9 and GAD-7 results
```
- id, user_id, assessment_type
- score, severity, risk_level
- responses, recommendations
- timestamp
```

### Therapeutic Tables

#### 6. **thought_journals**
CBT thought records
```
- id, user_id, situation
- automatic_thought, emotion
- cognitive_distortion
- rational_response
- intensity_before, intensity_after
```

#### 7. **therapeutic_exercises**
Exercise completion tracking
```
- id, user_id, exercise_type
- exercise_name, duration_minutes
- completed, helpfulness_rating
- timestamp
```

### Personalized Care Tables (Priority 5)

#### 8. **mental_health_profiles**
User mental health profiles
```
- id, user_id
- primary_concerns (JSON)
- severity_level
- treatment_history (JSON)
- communication_style
- preferred_exercises (JSON)
- risk_factors (JSON)
- protective_factors (JSON)
- support_system (JSON)
```

#### 9. **goals**
Mental health goals
```
- id, user_id, title, description
- category (routine/physical/social/cognitive/coping)
- target_date, milestones (JSON)
- progress (0-100), status
- created_at, updated_at, completed_at
```

#### 10. **goal_progress**
Goal progress history
```
- id, goal_id
- progress_value (0-100)
- notes, timestamp
```

#### 11. **treatment_recommendations**
Personalized recommendations
```
- id, user_id
- recommendation_type
- priority (high/medium/low)
- title, description
- details (JSON)
- status (pending/in_progress/completed/dismissed)
```

### Other Tables

#### 12. **emergency_contacts**
Emergency contact info
```
- id, name, relationship
- phone_number, email
```

#### 13. **user_activities**
Activity logging
```
- id, user_id, session_id
- activity_type, timestamp
- details (JSON)
```

---

## 🔍 Common Queries

### See All User Data
```sql
SELECT 
    u.username,
    COUNT(DISTINCT cs.id) as sessions,
    COUNT(DISTINCT cm.id) as messages,
    COUNT(DISTINCT me.id) as moods,
    COUNT(DISTINCT da.id) as assessments,
    COUNT(DISTINCT g.id) as goals
FROM users u
LEFT JOIN chat_sessions cs ON u.id = cs.user_id
LEFT JOIN chat_messages cm ON u.id = cm.user_id
LEFT JOIN mood_entries me ON u.id = me.user_id
LEFT JOIN depression_assessments da ON u.id = da.user_id
LEFT JOIN goals g ON u.id = g.user_id
GROUP BY u.id;
```

### View User's Complete Profile
```sql
SELECT 
    u.username,
    mhp.primary_concerns,
    mhp.severity_level,
    mhp.communication_style,
    mhp.preferred_exercises
FROM users u
LEFT JOIN mental_health_profiles mhp ON u.id = mhp.user_id
WHERE u.username = 'admin';
```

### Track Goal Progress
```sql
SELECT 
    g.title,
    g.progress,
    g.status,
    COUNT(gp.id) as updates,
    MAX(gp.timestamp) as last_update
FROM goals g
LEFT JOIN goal_progress gp ON g.id = gp.goal_id
WHERE g.user_id = 1
GROUP BY g.id
ORDER BY g.created_at DESC;
```

### Mood Trends
```sql
SELECT 
    DATE(timestamp) as date,
    AVG(intensity) as avg_mood,
    COUNT(*) as entries
FROM mood_entries
WHERE user_id = 1
GROUP BY DATE(timestamp)
ORDER BY date DESC
LIMIT 30;
```

### Assessment History
```sql
SELECT 
    assessment_type,
    score,
    severity,
    DATE(timestamp) as date
FROM depression_assessments
WHERE user_id = 1
ORDER BY timestamp DESC;
```

---

## 📈 How Data Flows

### When User Chats:
1. **chat_sessions** - New session created
2. **chat_messages** - Each message stored
3. **mood_entries** - Mood detected and saved
4. **user_activities** - Activity logged

### When User Takes Assessment:
1. **depression_assessments** - Scores saved
2. **mental_health_profiles** - Severity updated
3. **treatment_recommendations** - Generated based on score

### When User Creates Goal:
1. **goals** - Goal created
2. **goal_progress** - Initial progress logged

### When User Updates Goal:
1. **goals** - Progress updated
2. **goal_progress** - New entry added
3. If 100%: **goals.status** → 'completed'

### When User Uses Therapeutic Tools:
1. **thought_journals** - CBT entries saved
2. **therapeutic_exercises** - Completions tracked

---

## 🛠️ Database Maintenance

### Backup Database
```bash
# Create backup
cp instance/app.db instance/app_backup_$(date +%Y%m%d).db

# Or with timestamp
sqlite3 instance/app.db ".backup 'backup_$(date +%Y%m%d_%H%M%S).db'"
```

### Check Database Size
```bash
ls -lh instance/app.db
```

### Vacuum (Optimize)
```bash
sqlite3 instance/app.db "VACUUM;"
```

### Export to CSV
```bash
sqlite3 instance/app.db <<EOF
.headers on
.mode csv
.output users.csv
SELECT * FROM users;
.output goals.csv
SELECT * FROM goals;
.quit
EOF
```

---

## 🔐 Database Location

**Default path:**
```
Main mp - Copy/instance/app.db
```

**Absolute path:**
```bash
# Find it
find . -name "app.db"

# Or
ls -la instance/app.db
```

---

## ✅ Quick Checks

### Is database working?
```bash
python3 check_database.py
```

### How many users?
```bash
sqlite3 instance/app.db "SELECT COUNT(*) FROM users;"
```

### Latest activity?
```bash
sqlite3 instance/app.db "SELECT MAX(timestamp) FROM chat_messages;"
```

### Database size?
```bash
du -h instance/app.db
```

---

## 🎯 What to Look For

### Healthy Database Signs:
- ✅ Users have profiles
- ✅ Chat sessions have messages
- ✅ Assessments have scores
- ✅ Goals show progress updates
- ✅ Timestamps are recent

### Issues to Check:
- ❌ Empty tables after using app
- ❌ Duplicate entries
- ❌ Missing foreign key relationships
- ❌ Very old timestamps

---

## 📝 Summary

**3 Ways to View Data:**
1. **Python script** - `python3 check_database.py` (easiest)
2. **DB Browser** - Visual GUI tool
3. **SQLite CLI** - Command line queries

**Database has 13 tables:**
- 4 core tables (users, sessions, messages, moods)
- 2 assessment tables
- 2 therapeutic tables
- 4 personalized care tables
- 1 emergency contacts table

**All data is stored in:**
```
instance/app.db
```

**Run this to see everything:**
```bash
python3 check_database.py
```

That's it! Your database is working and storing all user data properly. 🎉
