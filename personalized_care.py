"""
Personalized Care Module
Provides user mental health profiles, adaptive responses, goal tracking, and treatment recommendations
"""

from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import json

class PersonalizedCare:
    """Manages personalized mental health care features"""
    
    def __init__(self):
        self.treatment_recommendations = self._load_treatment_recommendations()
        self.goal_templates = self._load_goal_templates()
        self.response_adaptations = self._load_response_adaptations()
    
    def create_mental_health_profile(self, user_data: Dict) -> Dict[str, Any]:
        """Create or update user's mental health profile"""
        profile = {
            'user_id': user_data.get('user_id'),
            'primary_concerns': user_data.get('primary_concerns', []),
            'severity_level': user_data.get('severity_level', 'unknown'),
            'treatment_history': user_data.get('treatment_history', []),
            'preferences': {
                'communication_style': user_data.get('communication_style', 'balanced'),
                'intervention_types': user_data.get('intervention_types', []),
                'reminder_frequency': user_data.get('reminder_frequency', 'daily'),
                'preferred_exercises': user_data.get('preferred_exercises', [])
            },
            'risk_factors': user_data.get('risk_factors', []),
            'protective_factors': user_data.get('protective_factors', []),
            'support_system': user_data.get('support_system', {}),
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        
        return profile
    
    def generate_adaptive_response(self, user_profile: Dict, context: Dict) -> Dict[str, Any]:
        """Generate adaptive response based on user profile and context"""
        
        # Determine response style
        comm_style = user_profile.get('preferences', {}).get('communication_style', 'balanced')
        severity = user_profile.get('severity_level', 'moderate')
        mood = context.get('current_mood', 'neutral')
        sentiment = context.get('sentiment', 0)
        
        # Select appropriate response template
        response_template = self._select_response_template(comm_style, severity, mood, sentiment)
        
        # Personalize response
        personalized_response = {
            'message': response_template['message'],
            'tone': response_template['tone'],
            'suggestions': self._get_personalized_suggestions(user_profile, context),
            'check_ins': self._get_check_in_questions(user_profile, context),
            'resources': self._get_relevant_resources(user_profile, context)
        }
        
        return personalized_response
    
    def get_treatment_recommendations(self, user_profile: Dict, assessment_data: Dict) -> List[Dict]:
        """Generate personalized treatment recommendations"""
        recommendations = []
        
        primary_concerns = user_profile.get('primary_concerns', [])
        severity = assessment_data.get('severity', 'moderate')
        score = assessment_data.get('score', 0)
        
        # Professional help recommendation
        if severity in ['Moderately Severe', 'Severe'] or score >= 15:
            recommendations.append({
                'type': 'professional_help',
                'priority': 'high',
                'title': 'Professional Mental Health Support',
                'description': 'Based on your assessment, we strongly recommend consulting with a mental health professional.',
                'options': [
                    'Licensed therapist or counselor',
                    'Psychiatrist for medication evaluation',
                    'Clinical psychologist',
                    'Mental health clinic or community center'
                ],
                'urgency': 'immediate' if severity == 'Severe' else 'soon'
            })
        
        # Therapy recommendations
        if 'depression' in primary_concerns or 'anxiety' in primary_concerns:
            recommendations.append({
                'type': 'therapy',
                'priority': 'high',
                'title': 'Evidence-Based Therapy',
                'description': 'These therapeutic approaches have proven effective for your concerns.',
                'options': [
                    {
                        'name': 'Cognitive Behavioral Therapy (CBT)',
                        'description': 'Helps identify and change negative thought patterns',
                        'best_for': ['depression', 'anxiety', 'stress']
                    },
                    {
                        'name': 'Acceptance and Commitment Therapy (ACT)',
                        'description': 'Focuses on accepting emotions and committing to values',
                        'best_for': ['anxiety', 'chronic_stress']
                    },
                    {
                        'name': 'Interpersonal Therapy (IPT)',
                        'description': 'Addresses relationship issues and social functioning',
                        'best_for': ['depression', 'grief']
                    }
                ]
            })
        
        # Self-care recommendations
        recommendations.append({
            'type': 'self_care',
            'priority': 'medium',
            'title': 'Daily Self-Care Practices',
            'description': 'Incorporate these evidence-based practices into your routine.',
            'practices': [
                {
                    'name': 'Sleep Hygiene',
                    'description': '7-9 hours of quality sleep',
                    'tips': ['Consistent sleep schedule', 'Dark, cool room', 'No screens 1hr before bed']
                },
                {
                    'name': 'Physical Activity',
                    'description': '30 minutes of moderate exercise daily',
                    'tips': ['Walking', 'Yoga', 'Swimming', 'Dancing']
                },
                {
                    'name': 'Nutrition',
                    'description': 'Balanced diet with regular meals',
                    'tips': ['Omega-3 fatty acids', 'Whole grains', 'Fruits and vegetables', 'Limit caffeine/alcohol']
                },
                {
                    'name': 'Social Connection',
                    'description': 'Regular interaction with supportive people',
                    'tips': ['Schedule calls/meetups', 'Join support groups', 'Volunteer']
                }
            ]
        })
        
        # Digital tools recommendations
        recommendations.append({
            'type': 'digital_tools',
            'priority': 'medium',
            'title': 'Therapeutic Tools & Exercises',
            'description': 'Use these tools available in the app.',
            'tools': [
                {
                    'name': 'Breathing Exercises',
                    'frequency': 'Daily (2-3 times)',
                    'duration': '5-10 minutes'
                },
                {
                    'name': 'Thought Journal',
                    'frequency': 'When experiencing negative thoughts',
                    'duration': '10-15 minutes'
                },
                {
                    'name': 'CBT Exercises',
                    'frequency': 'Weekly',
                    'duration': '15-20 minutes'
                },
                {
                    'name': 'Mood Tracking',
                    'frequency': 'Daily',
                    'duration': '2-3 minutes'
                }
            ]
        })
        
        # Medication consideration
        if severity in ['Moderately Severe', 'Severe']:
            recommendations.append({
                'type': 'medication',
                'priority': 'medium',
                'title': 'Medication Evaluation',
                'description': 'Consider discussing medication options with a psychiatrist.',
                'note': 'Medication can be effective, especially when combined with therapy.',
                'common_options': [
                    'SSRIs (Selective Serotonin Reuptake Inhibitors)',
                    'SNRIs (Serotonin-Norepinephrine Reuptake Inhibitors)',
                    'Benzodiazepines (short-term for anxiety)',
                    'Other antidepressants'
                ],
                'important': 'Always consult with a qualified psychiatrist before starting medication.'
            })
        
        return recommendations
    
    def create_goal(self, user_id: int, goal_data: Dict) -> Dict[str, Any]:
        """Create a new mental health goal"""
        goal = {
            'user_id': user_id,
            'title': goal_data.get('title'),
            'description': goal_data.get('description'),
            'category': goal_data.get('category', 'general'),
            'target_date': goal_data.get('target_date'),
            'milestones': goal_data.get('milestones', []),
            'progress': 0,
            'status': 'active',
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        
        return goal
    
    def update_goal_progress(self, goal: Dict, progress_data: Dict) -> Dict[str, Any]:
        """Update progress on a goal"""
        goal['progress'] = progress_data.get('progress', goal['progress'])
        goal['notes'] = progress_data.get('notes', '')
        goal['updated_at'] = datetime.utcnow()
        
        # Check if goal is completed
        if goal['progress'] >= 100:
            goal['status'] = 'completed'
            goal['completed_at'] = datetime.utcnow()
        
        # Generate encouragement
        encouragement = self._generate_goal_encouragement(goal)
        
        return {
            'goal': goal,
            'encouragement': encouragement,
            'next_steps': self._get_next_steps(goal)
        }
    
    def get_goal_suggestions(self, user_profile: Dict, assessment_data: Dict) -> List[Dict]:
        """Suggest goals based on user profile and assessments"""
        suggestions = []
        
        primary_concerns = user_profile.get('primary_concerns', [])
        severity = assessment_data.get('severity', 'moderate')
        
        # Depression-related goals
        if 'depression' in primary_concerns:
            suggestions.extend([
                {
                    'title': 'Establish Daily Routine',
                    'description': 'Create and maintain a consistent daily schedule',
                    'category': 'routine',
                    'milestones': [
                        'Set consistent wake/sleep times',
                        'Plan 3 daily activities',
                        'Maintain routine for 1 week',
                        'Maintain routine for 1 month'
                    ],
                    'duration_weeks': 4
                },
                {
                    'title': 'Increase Physical Activity',
                    'description': 'Build up to 30 minutes of exercise daily',
                    'category': 'physical',
                    'milestones': [
                        '10 minutes of walking 3x/week',
                        '20 minutes of activity 4x/week',
                        '30 minutes of activity 5x/week',
                        'Maintain for 1 month'
                    ],
                    'duration_weeks': 6
                },
                {
                    'title': 'Social Connection',
                    'description': 'Reconnect with friends and family',
                    'category': 'social',
                    'milestones': [
                        'Reach out to 1 person this week',
                        'Have 1 meaningful conversation',
                        'Plan 1 social activity',
                        'Attend 1 social event'
                    ],
                    'duration_weeks': 4
                }
            ])
        
        # Anxiety-related goals
        if 'anxiety' in primary_concerns:
            suggestions.extend([
                {
                    'title': 'Master Relaxation Techniques',
                    'description': 'Learn and practice daily relaxation exercises',
                    'category': 'coping',
                    'milestones': [
                        'Learn 2 breathing techniques',
                        'Practice daily for 1 week',
                        'Use during anxious moments',
                        'Teach technique to someone else'
                    ],
                    'duration_weeks': 4
                },
                {
                    'title': 'Challenge Anxious Thoughts',
                    'description': 'Use CBT techniques to manage anxiety',
                    'category': 'cognitive',
                    'milestones': [
                        'Complete 3 thought journals',
                        'Identify 5 cognitive distortions',
                        'Challenge 10 negative thoughts',
                        'Notice reduced anxiety'
                    ],
                    'duration_weeks': 6
                }
            ])
        
        # General wellness goals
        suggestions.extend([
            {
                'title': 'Improve Sleep Quality',
                'description': 'Establish healthy sleep habits',
                'category': 'sleep',
                'milestones': [
                    'Set consistent bedtime',
                    'Create bedtime routine',
                    'Reduce screen time before bed',
                    'Track sleep for 2 weeks'
                ],
                'duration_weeks': 4
            },
            {
                'title': 'Practice Gratitude',
                'description': 'Daily gratitude journaling',
                'category': 'mindfulness',
                'milestones': [
                    'Write 3 things daily for 1 week',
                    'Continue for 2 weeks',
                    'Continue for 1 month',
                    'Notice positive changes'
                ],
                'duration_weeks': 4
            }
        ])
        
        return suggestions[:5]  # Return top 5 suggestions
    
    def _load_treatment_recommendations(self) -> Dict:
        """Load treatment recommendation templates"""
        return {
            'depression': {
                'mild': ['CBT', 'Exercise', 'Sleep hygiene', 'Social support'],
                'moderate': ['CBT', 'Therapy', 'Exercise', 'Medication consideration'],
                'severe': ['Immediate professional help', 'Medication', 'Intensive therapy', 'Crisis support']
            },
            'anxiety': {
                'mild': ['Breathing exercises', 'CBT', 'Mindfulness', 'Exercise'],
                'moderate': ['CBT', 'Therapy', 'Relaxation techniques', 'Medication consideration'],
                'severe': ['Professional help', 'Medication', 'Intensive therapy', 'Crisis support']
            }
        }
    
    def _load_goal_templates(self) -> Dict:
        """Load goal templates"""
        return {
            'routine': ['Daily schedule', 'Sleep routine', 'Meal planning'],
            'physical': ['Exercise', 'Yoga', 'Walking', 'Sports'],
            'social': ['Connect with friends', 'Join groups', 'Volunteer'],
            'cognitive': ['Thought challenging', 'Journaling', 'CBT exercises'],
            'coping': ['Breathing', 'Meditation', 'Relaxation']
        }
    
    def _load_response_adaptations(self) -> Dict:
        """Load response adaptation templates"""
        return {
            'supportive': {
                'tone': 'warm and encouraging',
                'style': 'empathetic with validation'
            },
            'direct': {
                'tone': 'clear and actionable',
                'style': 'solution-focused'
            },
            'balanced': {
                'tone': 'professional yet caring',
                'style': 'mix of empathy and guidance'
            }
        }
    
    def _select_response_template(self, comm_style: str, severity: str, mood: str, sentiment: float) -> Dict:
        """Select appropriate response template"""
        
        if sentiment < -0.5 or mood in ['sad', 'anxious', 'depressed']:
            return {
                'message': 'I hear that you\'re going through a difficult time. Your feelings are valid.',
                'tone': 'empathetic',
                'focus': 'validation and support'
            }
        elif sentiment > 0.5 or mood in ['happy', 'content']:
            return {
                'message': 'It\'s wonderful to hear you\'re doing well! Let\'s build on this positive momentum.',
                'tone': 'encouraging',
                'focus': 'reinforcement and growth'
            }
        else:
            return {
                'message': 'Thank you for sharing. Let\'s work together on your mental health journey.',
                'tone': 'balanced',
                'focus': 'collaborative support'
            }
    
    def _get_personalized_suggestions(self, user_profile: Dict, context: Dict) -> List[str]:
        """Get personalized suggestions based on profile and context"""
        suggestions = []
        
        preferred_exercises = user_profile.get('preferences', {}).get('preferred_exercises', [])
        
        if 'breathing' in preferred_exercises:
            suggestions.append('Try a 5-minute breathing exercise')
        
        if 'journaling' in preferred_exercises:
            suggestions.append('Write in your thought journal')
        
        if context.get('current_mood') in ['sad', 'anxious']:
            suggestions.append('Use a coping strategy from your toolkit')
        
        suggestions.append('Track your mood today')
        
        return suggestions
    
    def _get_check_in_questions(self, user_profile: Dict, context: Dict) -> List[str]:
        """Get personalized check-in questions"""
        questions = [
            'How are you feeling right now?',
            'Have you practiced any self-care today?',
            'Is there anything specific troubling you?'
        ]
        
        return questions
    
    def _get_relevant_resources(self, user_profile: Dict, context: Dict) -> List[Dict]:
        """Get relevant resources based on profile"""
        resources = []
        
        primary_concerns = user_profile.get('primary_concerns', [])
        
        if 'depression' in primary_concerns:
            resources.append({
                'title': 'Understanding Depression',
                'type': 'article',
                'url': '#'
            })
        
        if 'anxiety' in primary_concerns:
            resources.append({
                'title': 'Managing Anxiety',
                'type': 'guide',
                'url': '#'
            })
        
        return resources
    
    def _generate_goal_encouragement(self, goal: Dict) -> str:
        """Generate encouragement message for goal progress"""
        progress = goal.get('progress', 0)
        
        if progress >= 100:
            return '🎉 Congratulations! You\'ve completed this goal! That\'s a significant achievement.'
        elif progress >= 75:
            return '🌟 Amazing progress! You\'re almost there. Keep up the great work!'
        elif progress >= 50:
            return '💪 You\'re halfway there! Your dedication is paying off.'
        elif progress >= 25:
            return '✨ Great start! Every step forward counts.'
        else:
            return '🌱 You\'ve taken the first step. That takes courage!'
    
    def _get_next_steps(self, goal: Dict) -> List[str]:
        """Get next steps for goal"""
        progress = goal.get('progress', 0)
        milestones = goal.get('milestones', [])
        
        if progress >= 100:
            return ['Celebrate your achievement!', 'Set a new goal', 'Reflect on what you learned']
        
        # Find next incomplete milestone
        completed_count = int((progress / 100) * len(milestones))
        if completed_count < len(milestones):
            next_milestone = milestones[completed_count]
            return [f'Work on: {next_milestone}', 'Track your progress daily', 'Ask for support if needed']
        
        return ['Continue your great work!']

# Create global instance
personalized_care = PersonalizedCare()
