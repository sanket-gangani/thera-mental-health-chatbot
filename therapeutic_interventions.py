"""
Therapeutic Interventions Module
Provides CBT exercises, breathing techniques, thought journals, and coping strategies
"""

import json
from datetime import datetime
from typing import Dict, List, Any

class TherapeuticInterventions:
    """Manages therapeutic interventions and exercises"""
    
    def __init__(self):
        self.cbt_exercises = self._load_cbt_exercises()
        self.breathing_techniques = self._load_breathing_techniques()
        self.coping_strategies = self._load_coping_strategies()
    
    def _load_cbt_exercises(self) -> Dict[str, Any]:
        """Load CBT (Cognitive Behavioral Therapy) exercises"""
        return {
            'thought_challenging': {
                'name': 'Thought Challenging',
                'description': 'Identify and challenge negative automatic thoughts',
                'steps': [
                    'Identify the negative thought',
                    'What evidence supports this thought?',
                    'What evidence contradicts this thought?',
                    'Is there an alternative explanation?',
                    'What would you tell a friend in this situation?',
                    'Create a more balanced thought'
                ],
                'prompts': [
                    'What am I thinking right now?',
                    'Is this thought based on facts or feelings?',
                    'Am I jumping to conclusions?',
                    'Am I thinking in all-or-nothing terms?',
                    'What is a more realistic way to look at this?'
                ],
                'duration_minutes': 10
            },
            'behavioral_activation': {
                'name': 'Behavioral Activation',
                'description': 'Plan activities that bring joy and accomplishment',
                'steps': [
                    'List activities you used to enjoy',
                    'Rate each activity (1-10) for pleasure and achievement',
                    'Choose one activity to do today',
                    'Schedule a specific time',
                    'Do the activity',
                    'Reflect on how you felt'
                ],
                'activity_categories': [
                    'Social (connecting with others)',
                    'Physical (exercise, movement)',
                    'Creative (art, music, writing)',
                    'Learning (reading, courses)',
                    'Self-care (grooming, relaxation)',
                    'Achievement (completing tasks)'
                ],
                'duration_minutes': 15
            },
            'cognitive_restructuring': {
                'name': 'Cognitive Restructuring',
                'description': 'Reframe negative thinking patterns',
                'common_distortions': {
                    'all_or_nothing': {
                        'name': 'All-or-Nothing Thinking',
                        'description': 'Seeing things in black and white',
                        'example': 'If I\'m not perfect, I\'m a failure',
                        'challenge': 'Look for shades of gray and partial successes'
                    },
                    'overgeneralization': {
                        'name': 'Overgeneralization',
                        'description': 'Drawing broad conclusions from single events',
                        'example': 'I failed once, so I always fail',
                        'challenge': 'Look for exceptions and specific circumstances'
                    },
                    'mental_filter': {
                        'name': 'Mental Filter',
                        'description': 'Focusing only on negatives',
                        'example': 'Ignoring compliments but dwelling on criticism',
                        'challenge': 'Actively look for positives and balance'
                    },
                    'catastrophizing': {
                        'name': 'Catastrophizing',
                        'description': 'Expecting the worst outcome',
                        'example': 'This headache must be a brain tumor',
                        'challenge': 'What is the most likely outcome?'
                    },
                    'emotional_reasoning': {
                        'name': 'Emotional Reasoning',
                        'description': 'Believing feelings are facts',
                        'example': 'I feel stupid, so I must be stupid',
                        'challenge': 'Separate feelings from facts'
                    }
                },
                'duration_minutes': 15
            },
            'gratitude_practice': {
                'name': 'Gratitude Practice',
                'description': 'Focus on positive aspects of life',
                'steps': [
                    'List 3 things you\'re grateful for today',
                    'Why are you grateful for each one?',
                    'How did each make you feel?',
                    'Can you express gratitude to someone?'
                ],
                'prompts': [
                    'What made me smile today?',
                    'Who helped me recently?',
                    'What am I taking for granted?',
                    'What challenge taught me something?',
                    'What do I have that others might wish for?'
                ],
                'duration_minutes': 5
            },
            'problem_solving': {
                'name': 'Problem Solving',
                'description': 'Structured approach to solving problems',
                'steps': [
                    'Define the problem clearly',
                    'Brainstorm possible solutions (no judgment)',
                    'Evaluate pros and cons of each solution',
                    'Choose the best solution',
                    'Make an action plan',
                    'Try it out',
                    'Review the results'
                ],
                'duration_minutes': 20
            }
        }
    
    def _load_breathing_techniques(self) -> Dict[str, Any]:
        """Load breathing and relaxation techniques"""
        return {
            'box_breathing': {
                'name': 'Box Breathing (4-4-4-4)',
                'description': 'Equal breathing pattern for calm and focus',
                'steps': [
                    'Breathe in for 4 counts',
                    'Hold for 4 counts',
                    'Breathe out for 4 counts',
                    'Hold for 4 counts',
                    'Repeat for 5 minutes'
                ],
                'benefits': ['Reduces stress', 'Improves focus', 'Calms nervous system'],
                'duration_minutes': 5,
                'difficulty': 'beginner',
                'animation_pattern': [4, 4, 4, 4]  # in, hold, out, hold
            },
            'deep_breathing': {
                'name': 'Deep Belly Breathing',
                'description': 'Diaphragmatic breathing for relaxation',
                'steps': [
                    'Sit or lie down comfortably',
                    'Place one hand on your chest, one on your belly',
                    'Breathe in slowly through your nose (belly rises)',
                    'Breathe out slowly through your mouth (belly falls)',
                    'Continue for 5-10 minutes'
                ],
                'benefits': ['Deep relaxation', 'Reduces anxiety', 'Lowers blood pressure'],
                'duration_minutes': 10,
                'difficulty': 'beginner',
                'animation_pattern': [4, 0, 6, 0]
            },
            '478_breathing': {
                'name': '4-7-8 Breathing',
                'description': 'Natural tranquilizer for the nervous system',
                'steps': [
                    'Breathe in through nose for 4 counts',
                    'Hold breath for 7 counts',
                    'Exhale completely through mouth for 8 counts',
                    'Repeat 4 times'
                ],
                'benefits': ['Promotes sleep', 'Reduces anxiety', 'Manages cravings'],
                'duration_minutes': 3,
                'difficulty': 'intermediate',
                'animation_pattern': [4, 7, 8, 0]
            },
            'alternate_nostril': {
                'name': 'Alternate Nostril Breathing',
                'description': 'Balancing breath for mental clarity',
                'steps': [
                    'Close right nostril with thumb',
                    'Breathe in through left nostril',
                    'Close left nostril with ring finger',
                    'Release right nostril and breathe out',
                    'Breathe in through right nostril',
                    'Switch and breathe out through left',
                    'Repeat for 5 minutes'
                ],
                'benefits': ['Balances energy', 'Improves focus', 'Reduces stress'],
                'duration_minutes': 5,
                'difficulty': 'intermediate',
                'animation_pattern': [4, 0, 4, 0]
            },
            'resonant_breathing': {
                'name': 'Resonant Breathing (5-5)',
                'description': 'Optimal breathing rate for heart rate variability',
                'steps': [
                    'Breathe in for 5 counts',
                    'Breathe out for 5 counts',
                    'Continue at this pace for 10 minutes',
                    'Aim for about 6 breaths per minute'
                ],
                'benefits': ['Maximizes HRV', 'Reduces stress', 'Improves emotional regulation'],
                'duration_minutes': 10,
                'difficulty': 'beginner',
                'animation_pattern': [5, 0, 5, 0]
            }
        }
    
    def _load_coping_strategies(self) -> Dict[str, Any]:
        """Load coping strategies for different situations"""
        return {
            'anxiety': {
                'name': 'Anxiety Coping Strategies',
                'immediate_strategies': [
                    '5-4-3-2-1 Grounding: Name 5 things you see, 4 you hear, 3 you touch, 2 you smell, 1 you taste',
                    'Progressive muscle relaxation: Tense and release each muscle group',
                    'Cold water on face or ice cube in hand',
                    'Call a trusted friend or family member',
                    'Go for a walk or do light exercise'
                ],
                'long_term_strategies': [
                    'Regular exercise routine',
                    'Consistent sleep schedule',
                    'Limit caffeine and alcohol',
                    'Practice mindfulness daily',
                    'Challenge anxious thoughts with CBT'
                ],
                'emergency_resources': [
                    'Crisis Text Line: Text HOME to 741741',
                    'NAMI Helpline: 1-800-950-NAMI'
                ]
            },
            'depression': {
                'name': 'Depression Coping Strategies',
                'immediate_strategies': [
                    'Get outside for 10 minutes of sunlight',
                    'Do one small task (make bed, wash dishes)',
                    'Listen to uplifting music',
                    'Reach out to someone you trust',
                    'Practice self-compassion: treat yourself like a friend'
                ],
                'long_term_strategies': [
                    'Behavioral activation: schedule pleasant activities',
                    'Regular exercise (even 10 minutes helps)',
                    'Social connection: reach out regularly',
                    'Sleep hygiene: consistent schedule',
                    'Consider therapy or medication with professional'
                ],
                'emergency_resources': [
                    '988 Suicide & Crisis Lifeline',
                    'Crisis Text Line: Text HOME to 741741'
                ]
            },
            'stress': {
                'name': 'Stress Management Strategies',
                'immediate_strategies': [
                    'Take 10 deep breaths',
                    'Step away from the stressor for 5 minutes',
                    'Do a quick body scan for tension',
                    'Write down what\'s stressing you',
                    'Use positive self-talk'
                ],
                'long_term_strategies': [
                    'Time management and prioritization',
                    'Set healthy boundaries',
                    'Regular relaxation practice',
                    'Maintain work-life balance',
                    'Build a support network'
                ],
                'prevention': [
                    'Regular exercise',
                    'Adequate sleep',
                    'Healthy diet',
                    'Mindfulness practice',
                    'Hobbies and leisure time'
                ]
            },
            'anger': {
                'name': 'Anger Management Strategies',
                'immediate_strategies': [
                    'Take a timeout: leave the situation',
                    'Count to 10 (or 100) slowly',
                    'Use "I" statements instead of "you" statements',
                    'Physical release: exercise or punch a pillow',
                    'Deep breathing or progressive relaxation'
                ],
                'long_term_strategies': [
                    'Identify anger triggers',
                    'Practice assertive communication',
                    'Problem-solving skills',
                    'Forgiveness practice',
                    'Anger management therapy if needed'
                ],
                'warning_signs': [
                    'Clenched jaw or fists',
                    'Rapid heartbeat',
                    'Feeling hot or flushed',
                    'Pacing or restlessness',
                    'Raised voice'
                ]
            },
            'panic': {
                'name': 'Panic Attack Coping Strategies',
                'immediate_strategies': [
                    'Remind yourself: "This is temporary and will pass"',
                    'Focus on slow, deep breathing',
                    'Ground yourself: feel your feet on the floor',
                    'Use cold water or ice',
                    'Count backwards from 100 by 7s'
                ],
                'during_attack': [
                    'Don\'t fight it - accept and observe',
                    'Stay where you are if safe',
                    'Focus on one object in detail',
                    'Use calming self-talk',
                    'Remember: panic attacks can\'t harm you'
                ],
                'prevention': [
                    'Regular breathing exercises',
                    'Identify and avoid triggers when possible',
                    'Reduce caffeine',
                    'Regular sleep schedule',
                    'Consider CBT for panic disorder'
                ]
            }
        }
    
    def get_cbt_exercise(self, exercise_type: str = None) -> Dict[str, Any]:
        """Get a specific CBT exercise or random one"""
        if exercise_type and exercise_type in self.cbt_exercises:
            return self.cbt_exercises[exercise_type]
        # Return thought challenging as default
        return self.cbt_exercises['thought_challenging']
    
    def get_breathing_technique(self, difficulty: str = 'beginner') -> Dict[str, Any]:
        """Get breathing technique by difficulty level"""
        techniques = [t for t in self.breathing_techniques.values() 
                     if t['difficulty'] == difficulty]
        return techniques[0] if techniques else self.breathing_techniques['box_breathing']
    
    def get_coping_strategies(self, emotion: str) -> Dict[str, Any]:
        """Get coping strategies for specific emotion"""
        emotion_lower = emotion.lower()
        if emotion_lower in self.coping_strategies:
            return self.coping_strategies[emotion_lower]
        # Default to stress management
        return self.coping_strategies['stress']
    
    def create_thought_journal_entry(self, user_id: int, thought: str, 
                                    emotion: str, intensity: int,
                                    evidence_for: str = None,
                                    evidence_against: str = None,
                                    balanced_thought: str = None) -> Dict[str, Any]:
        """Create a thought journal entry"""
        entry = {
            'user_id': user_id,
            'timestamp': datetime.utcnow().isoformat(),
            'automatic_thought': thought,
            'emotion': emotion,
            'intensity': intensity,  # 1-10 scale
            'evidence_for': evidence_for,
            'evidence_against': evidence_against,
            'balanced_thought': balanced_thought,
            'cognitive_distortions': self._identify_distortions(thought)
        }
        return entry
    
    def _identify_distortions(self, thought: str) -> List[str]:
        """Identify potential cognitive distortions in thought"""
        distortions = []
        thought_lower = thought.lower()
        
        # Simple keyword-based detection
        if any(word in thought_lower for word in ['always', 'never', 'everyone', 'no one']):
            distortions.append('overgeneralization')
        
        if any(word in thought_lower for word in ['should', 'must', 'have to']):
            distortions.append('should_statements')
        
        if any(word in thought_lower for word in ['terrible', 'awful', 'disaster', 'worst']):
            distortions.append('catastrophizing')
        
        if any(word in thought_lower for word in ['all', 'nothing', 'completely', 'totally']):
            distortions.append('all_or_nothing')
        
        return distortions
    
    def get_daily_exercise_plan(self) -> Dict[str, Any]:
        """Get a recommended daily therapeutic exercise plan"""
        return {
            'morning': {
                'exercise': 'Gratitude Practice',
                'duration': 5,
                'description': 'Start your day with gratitude'
            },
            'midday': {
                'exercise': 'Box Breathing',
                'duration': 5,
                'description': 'Reset and refocus during the day'
            },
            'evening': {
                'exercise': 'Thought Journal',
                'duration': 10,
                'description': 'Reflect on your day and challenge negative thoughts'
            },
            'before_bed': {
                'exercise': '4-7-8 Breathing',
                'duration': 3,
                'description': 'Prepare for restful sleep'
            }
        }

# Initialize the therapeutic interventions module
therapeutic_interventions = TherapeuticInterventions()
