# Quick Start: Therapeutic Interventions

## ⚡ 30-Second Setup

```bash
cd "Main mp - Copy"
python3 migrate_therapeutic_tables.py  # Already done ✅
python3 app_enhanced.py                # Start server
```

## 🎯 Quick Test (Copy & Paste)

### 1. Get All Exercises
```bash
curl http://localhost:5003/api/therapeutic/exercises?type=all
```

### 2. Get Box Breathing
```bash
curl http://localhost:5003/api/therapeutic/breathing/box_breathing
```

### 3. Get Anxiety Coping
```bash
curl http://localhost:5003/api/therapeutic/coping/anxiety
```

## 📊 What You Have

### CBT Exercises (5)
- Thought Challenging
- Behavioral Activation  
- Cognitive Restructuring
- Gratitude Practice
- Problem Solving

### Breathing (5)
- Box Breathing (4-4-4-4)
- Deep Belly Breathing
- 4-7-8 Breathing
- Alternate Nostril
- Resonant Breathing (5-5)

### Coping Strategies (5)
- Anxiety
- Depression
- Stress
- Anger
- Panic

## 🔗 API Endpoints

| Endpoint | What It Does |
|----------|--------------|
| `GET /api/therapeutic/exercises?type=all` | Get everything |
| `GET /api/therapeutic/breathing/<name>` | Get breathing technique |
| `GET /api/therapeutic/coping/<emotion>` | Get coping strategies |
| `POST /api/therapeutic/thought-journal` | Save thought journal |
| `GET /api/therapeutic/thought-journal` | Get journal entries |
| `POST /api/therapeutic/exercise/complete` | Log exercise done |
| `GET /api/therapeutic/exercise/history` | Get exercise history |

## 📝 Example: Create Thought Journal

```bash
curl -X POST http://localhost:5003/api/therapeutic/thought-journal \
  -H "Content-Type: application/json" \
  -d '{
    "automatic_thought": "I am going to fail",
    "emotion": "anxious",
    "intensity": 8,
    "balanced_thought": "I can do my best",
    "intensity_after": 4
  }'
```

## 📝 Example: Log Exercise

```bash
curl -X POST http://localhost:5003/api/therapeutic/exercise/complete \
  -H "Content-Type: application/json" \
  -d '{
    "exercise_type": "breathing",
    "exercise_name": "Box Breathing",
    "duration_minutes": 5,
    "helpfulness_rating": 5
  }'
```

## ✅ Verify It Works

```bash
python3 test_therapeutic_api.py
```

Should see:
```
✓ ALL TESTS PASSED - SYSTEM READY!
```

## 📚 Full Documentation

- `THERAPEUTIC_INTERVENTIONS_GUIDE.md` - Complete API docs
- `PRIORITY_3_COMPLETE.md` - Implementation summary

## 🎯 Daily Plan

| Time | Exercise | Duration |
|------|----------|----------|
| Morning | Gratitude | 5 min |
| Midday | Box Breathing | 5 min |
| Evening | Thought Journal | 10 min |
| Before Bed | 4-7-8 Breathing | 3 min |

**Total: 23 min/day**

## 🚀 Status

✅ Backend: 100% Complete  
✅ Database: Migrated  
✅ Tests: All Passing  
✅ Ready: Production

**You're all set!** 🎉
