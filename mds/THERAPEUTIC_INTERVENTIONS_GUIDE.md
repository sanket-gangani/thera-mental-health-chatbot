# Therapeutic Interventions Guide

## Overview
Priority 3 feature implementing CBT exercises, breathing techniques, thought journals, and coping strategies for mental health support.

## Features Implemented

### 1. CBT (Cognitive Behavioral Therapy) Exercises

#### Available Exercises:
- **Thought Challenging**: Identify and challenge negative automatic thoughts
- **Behavioral Activation**: Plan activities that bring joy and accomplishment
- **Cognitive Restructuring**: Reframe negative thinking patterns
- **Gratitude Practice**: Focus on positive aspects of life
- **Problem Solving**: Structured approach to solving problems

#### Cognitive Distortions Identified:
- All-or-Nothing Thinking
- Overgeneralization
- Mental Filter
- Catastrophizing
- Emotional Reasoning

### 2. Breathing Techniques

#### Available Techniques:
1. **Box Breathing (4-4-4-4)** - Beginner
   - Equal breathing pattern for calm and focus
   - Duration: 5 minutes
   
2. **Deep Belly Breathing** - Beginner
   - Diaphragmatic breathing for relaxation
   - Duration: 10 minutes
   
3. **4-7-8 Breathing** - Intermediate
   - Natural tranquilizer for the nervous system
   - Duration: 3 minutes
   
4. **Alternate Nostril Breathing** - Intermediate
   - Balancing breath for mental clarity
   - Duration: 5 minutes
   
5. **Resonant Breathing (5-5)** - Beginner
   - Optimal breathing rate for heart rate variability
   - Duration: 10 minutes

### 3. Thought Journal

#### Features:
- Record automatic negative thoughts
- Identify emotions and intensity (1-10 scale)
- Document evidence for and against thoughts
- Create balanced alternative thoughts
- Automatic cognitive distortion detection
- Track intensity before and after reframing

#### Fields:
- Automatic thought
- Emotion
- Intensity (1-10)
- Evidence for the thought
- Evidence against the thought
- Balanced thought
- Cognitive distortions
- Situation/context
- Physical sensations
- Behaviors
- Intensity after reframing
- Notes

### 4. Coping Strategies

#### By Emotion Type:

**Anxiety:**
- Immediate: 5-4-3-2-1 grounding, progressive muscle relaxation, cold water
- Long-term: Regular exercise, sleep schedule, limit caffeine, mindfulness

**Depression:**
- Immediate: Sunlight exposure, small tasks, music, social connection
- Long-term: Behavioral activation, exercise, social connection, sleep hygiene

**Stress:**
- Immediate: Deep breathing, step away, body scan, journaling
- Long-term: Time management, boundaries, relaxation practice

**Anger:**
- Immediate: Timeout, counting, "I" statements, physical release
- Long-term: Identify triggers, assertive communication, problem-solving

**Panic:**
- Immediate: Remind "this will pass", slow breathing, grounding
- During attack: Don't fight it, stay present, calming self-talk
- Prevention: Regular breathing exercises, avoid triggers, reduce caffeine

## Database Models

### ThoughtJournal Table
```sql
- id (Primary Key)
- user_id (Foreign Key)
- timestamp
- automatic_thought (Text)
- emotion (String)
- intensity (Integer 1-10)
- evidence_for (Text)
- evidence_against (Text)
- balanced_thought (Text)
- cognitive_distortions (JSON)
- situation (Text)
- physical_sensations (Text)
- behaviors (Text)
- intensity_after (Integer 1-10)
- notes (Text)
```

### TherapeuticExercise Table
```sql
- id (Primary Key)
- user_id (Foreign Key)
- timestamp
- exercise_type (String: 'cbt', 'breathing', 'gratitude', etc.)
- exercise_name (String)
- duration_minutes (Integer)
- completed (Boolean)
- exercise_data (JSON)
- difficulty_rating (Integer 1-5)
- helpfulness_rating (Integer 1-5)
- notes (Text)
```

## API Endpoints

### Get All Exercises
```
GET /api/therapeutic/exercises?type=all
GET /api/therapeutic/exercises?type=cbt
GET /api/therapeutic/exercises?type=breathing
GET /api/therapeutic/exercises?type=coping
GET /api/therapeutic/exercises?type=daily_plan
```

**Response:**
```json
{
  "success": true,
  "exercises": {
    "cbt": {...},
    "breathing": {...},
    "coping": {...}
  }
}
```

### Get Specific Breathing Technique
```
GET /api/therapeutic/breathing/<technique_name>
```

**Example:**
```
GET /api/therapeutic/breathing/box_breathing
```

**Response:**
```json
{
  "success": true,
  "technique": {
    "name": "Box Breathing (4-4-4-4)",
    "description": "Equal breathing pattern for calm and focus",
    "steps": [...],
    "benefits": [...],
    "duration_minutes": 5,
    "difficulty": "beginner",
    "animation_pattern": [4, 4, 4, 4]
  }
}
```

### Get Coping Strategies
```
GET /api/therapeutic/coping/<emotion>
```

**Example:**
```
GET /api/therapeutic/coping/anxiety
```

**Response:**
```json
{
  "success": true,
  "emotion": "anxiety",
  "strategies": {
    "name": "Anxiety Coping Strategies",
    "immediate_strategies": [...],
    "long_term_strategies": [...],
    "emergency_resources": [...]
  }
}
```

### Create Thought Journal Entry
```
POST /api/therapeutic/thought-journal
```

**Request Body:**
```json
{
  "automatic_thought": "I'm going to fail this exam",
  "emotion": "anxious",
  "intensity": 8,
  "evidence_for": "I haven't studied enough",
  "evidence_against": "I've passed exams before, I know most of the material",
  "balanced_thought": "While I'm nervous, I have prepared and can do my best",
  "situation": "Studying for final exam",
  "intensity_after": 4
}
```

**Response:**
```json
{
  "success": true,
  "entry": {
    "id": 1,
    "timestamp": "2025-01-30T00:00:00",
    "automatic_thought": "I'm going to fail this exam",
    "emotion": "anxious",
    "intensity": 8,
    "cognitive_distortions": ["catastrophizing"],
    ...
  }
}
```

### Get Thought Journal Entries
```
GET /api/therapeutic/thought-journal?limit=10
```

**Response:**
```json
{
  "success": true,
  "entries": [...]
}
```

### Log Exercise Completion
```
POST /api/therapeutic/exercise/complete
```

**Request Body:**
```json
{
  "exercise_type": "breathing",
  "exercise_name": "Box Breathing",
  "duration_minutes": 5,
  "completed": true,
  "helpfulness_rating": 5,
  "difficulty_rating": 2,
  "notes": "Felt very calming"
}
```

**Response:**
```json
{
  "success": true,
  "exercise": {
    "id": 1,
    "timestamp": "2025-01-30T00:00:00",
    "exercise_type": "breathing",
    "exercise_name": "Box Breathing",
    ...
  }
}
```

### Get Exercise History
```
GET /api/therapeutic/exercise/history?limit=20
GET /api/therapeutic/exercise/history?type=breathing&limit=10
```

**Response:**
```json
{
  "success": true,
  "exercises": [...],
  "total_count": 45
}
```

## Setup Instructions

### 1. Run Database Migration
```bash
cd "Main mp - Copy"
python3 migrate_therapeutic_tables.py
```

This will create the `thought_journals` and `therapeutic_exercises` tables.

### 2. Verify Installation
The therapeutic interventions module is automatically imported in `app_enhanced.py`:
```python
from therapeutic_interventions import therapeutic_interventions
```

### 3. Test API Endpoints
Start the server and test:
```bash
python3 app_enhanced.py
```

Then use curl or Postman to test endpoints:
```bash
# Get all exercises
curl http://localhost:5003/api/therapeutic/exercises?type=all

# Get breathing technique
curl http://localhost:5003/api/therapeutic/breathing/box_breathing

# Get coping strategies
curl http://localhost:5003/api/therapeutic/coping/anxiety
```

## Daily Exercise Plan

The system provides a recommended daily plan:

- **Morning**: Gratitude Practice (5 min)
- **Midday**: Box Breathing (5 min)
- **Evening**: Thought Journal (10 min)
- **Before Bed**: 4-7-8 Breathing (3 min)

Access via:
```
GET /api/therapeutic/exercises?type=daily_plan
```

## Integration with Chat

The therapeutic interventions can be integrated into the chat flow:

1. **Emotion Detection**: When user expresses anxiety/stress/depression
2. **Suggest Exercises**: Recommend appropriate breathing technique or coping strategy
3. **Guide Through Exercise**: Provide step-by-step instructions
4. **Log Completion**: Save exercise completion to database
5. **Track Progress**: Show user their exercise history and improvements

## Future Enhancements

1. **Guided Audio**: Add audio guides for breathing exercises
2. **Visual Animations**: Breathing circle animations
3. **Reminders**: Daily exercise reminders
4. **Progress Tracking**: Charts showing mood improvements
5. **Personalization**: AI-recommended exercises based on user patterns
6. **Gamification**: Streaks, badges, achievements
7. **Social Features**: Share progress with therapist
8. **Export**: PDF reports of thought journals

## Files Created/Modified

### New Files:
- `therapeutic_interventions.py` - Core module with all exercises
- `migrate_therapeutic_tables.py` - Database migration script
- `THERAPEUTIC_INTERVENTIONS_GUIDE.md` - This documentation

### Modified Files:
- `models.py` - Added ThoughtJournal and TherapeuticExercise models
- `app_enhanced.py` - Added API endpoints and imports

## Testing Checklist

- [ ] Database migration runs successfully
- [ ] All API endpoints return correct data
- [ ] Thought journal entries save to database
- [ ] Exercise completion logs to database
- [ ] Cognitive distortion detection works
- [ ] All breathing techniques have correct patterns
- [ ] Coping strategies return for all emotions
- [ ] User authentication required for endpoints
- [ ] Error handling works properly

## Support

For issues or questions:
1. Check server logs for errors
2. Verify database tables exist
3. Ensure user is authenticated
4. Check API request format matches documentation

## Summary

Priority 3 (Therapeutic Interventions) is now fully implemented with:
- ✅ 5 CBT exercises with detailed steps
- ✅ 5 breathing techniques with animations
- ✅ Thought journal with cognitive distortion detection
- ✅ Coping strategies for 5 emotion types
- ✅ Complete API for all features
- ✅ Database models and migration
- ✅ Exercise tracking and history

The system is ready for frontend integration and user testing.
