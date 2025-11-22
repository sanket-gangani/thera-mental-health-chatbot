# 🔧 Signup Troubleshooting Guide

## Issue: "Registration failed. Please try again."

### ✅ Fixes Applied

1. **Added missing import** for `user_emergency_contacts` table
2. **Improved error handling** with detailed error messages
3. **Made emergency contact optional** - won't fail if it errors
4. **Added detailed logging** to see exact error

---

## 🧪 How to Test Signup Now

### Method 1: Browser (Recommended)

1. **Restart the server** (Flask should auto-reload, but to be sure):
   ```bash
   # Press Ctrl+C in the terminal running the server
   # Then restart:
   python3 run.py
   ```

2. **Open browser**: http://localhost:5004/login_page

3. **Click "Sign Up"**

4. **Fill in the form**:
   - Name: `John Doe`
   - Username: `johndoe`
   - Email: `john@example.com`
   - Password: `test123`
   - Emergency fields: Leave blank for now

5. **Click "Sign Up"**

6. **Check the terminal** for detailed error logs if it fails

---

### Method 2: Test Script

Run the test script:
```bash
python3 test_signup.py
```

This will show you the exact error message.

---

## 🔍 Check Server Logs

After trying to signup, check the terminal where `python3 run.py` is running.

**Look for:**
```
INFO:app_enhanced:New user registered: johndoe (John Doe)
```
✅ = Success!

**Or:**
```
ERROR:app_enhanced:Signup error: [error details]
```
❌ = Failed - read the error message

---

## 🐛 Common Issues & Solutions

### Issue 1: "Username already exists"
**Solution:** Try a different username

### Issue 2: "Email already registered"
**Solution:** Try a different email

### Issue 3: Database locked
**Solution:**
```bash
# Stop the server (Ctrl+C)
# Check for locked processes
lsof instance/app.db
# Restart
python3 run.py
```

### Issue 4: Import error
**Solution:** Server should auto-reload. If not:
```bash
# Restart the server
# Press Ctrl+C
python3 run.py
```

---

## 📊 Verify Signup Worked

After successful signup:

```bash
python3 check_database.py
```

Look for your new user in the "👤 USER ACCOUNTS" section.

---

## 🔧 Manual Database Check

```bash
sqlite3 instance/app.db "SELECT username, email FROM users ORDER BY id DESC LIMIT 3;"
```

You should see your new user at the top!

---

## 🚨 If Still Failing

### Get Detailed Error:

1. **Check browser console** (F12 → Console tab)
   - Look for red errors
   - Copy the error message

2. **Check server terminal**
   - Look for the full error traceback
   - Copy the error message

3. **Try with minimal data**:
   - Name: `Test`
   - Username: `test123`
   - Email: `test@test.com`
   - Password: `test123`
   - Leave emergency fields blank

---

## 🎯 Quick Fix Checklist

- [ ] Server is running (`python3 run.py`)
- [ ] No other process on port 5004 (`lsof -i :5004`)
- [ ] Database exists (`ls -lh instance/app.db`)
- [ ] Using unique username
- [ ] Using unique email
- [ ] Password is at least 6 characters
- [ ] Name, username, email, password all filled in

---

## 💡 What Changed

**Before:**
- Missing import caused error
- Generic error message
- Emergency contact failure broke signup

**After:**
- ✅ Import added
- ✅ Detailed error messages
- ✅ Emergency contact is optional
- ✅ Better logging

---

## 🧪 Test Different Scenarios

### Test 1: Basic Signup (No Emergency Contact)
```json
{
  "name": "Test User",
  "username": "testuser123",
  "email": "test123@example.com",
  "password": "test123"
}
```

### Test 2: With Emergency Contact
```json
{
  "name": "Test User",
  "username": "testuser456",
  "email": "test456@example.com",
  "password": "test123",
  "emergencyName": "Jane Doe",
  "emergencyPhone": "+1234567890"
}
```

---

## 📞 Next Steps

1. **Try signing up again** with the fixes
2. **Check the server logs** for specific error
3. **Run** `python3 check_database.py` to verify
4. **If still failing**, share the exact error message from the terminal

The error message will now be much more specific and tell you exactly what went wrong! 🎯
