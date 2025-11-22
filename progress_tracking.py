"""
Progress Tracking Module
Provides mood summaries, trend analysis, visualizations, and relapse warnings
"""

from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from collections import defaultdict
import statistics

class ProgressTracker:
    """Manages progress tracking and analytics"""
    
    def __init__(self):
        self.relapse_thresholds = {
            'mood_decline': 2.0,  # Drop of 2+ points in average mood
            'consecutive_low_days': 3,  # 3+ days of low mood
            'symptom_increase': 30,  # 30% increase in symptoms
            'assessment_score_increase': 5  # 5+ point increase in PHQ-9/GAD-7
        }
    
    def get_weekly_mood_summary(self, mood_entries: List[Dict]) -> Dict[str, Any]:
        """Generate weekly mood summary from mood entries"""
        if not mood_entries:
            return {
                'period': 'Last 7 days',
                'total_entries': 0,
                'average_mood': None,
                'mood_trend': 'insufficient_data',
                'most_common_mood': None,
                'mood_distribution': {},
                'insights': ['Not enough data to generate summary. Start tracking your mood daily!']
            }
        
        # Calculate statistics
        moods = [entry.get('mood_score', 5) for entry in mood_entries if entry.get('mood_score')]
        mood_labels = [entry.get('mood', 'neutral') for entry in mood_entries if entry.get('mood')]
        
        avg_mood = statistics.mean(moods) if moods else 5
        
        # Determine trend
        if len(moods) >= 3:
            first_half = moods[:len(moods)//2]
            second_half = moods[len(moods)//2:]
            first_avg = statistics.mean(first_half)
            second_avg = statistics.mean(second_half)
            
            if second_avg > first_avg + 0.5:
                trend = 'improving'
            elif second_avg < first_avg - 0.5:
                trend = 'declining'
            else:
                trend = 'stable'
        else:
            trend = 'insufficient_data'
        
        # Mood distribution
        mood_counts = defaultdict(int)
        for mood in mood_labels:
            mood_counts[mood] += 1
        
        most_common = max(mood_counts.items(), key=lambda x: x[1])[0] if mood_counts else None
        
        # Generate insights
        insights = self._generate_mood_insights(avg_mood, trend, mood_counts, len(mood_entries))
        
        return {
            'period': 'Last 7 days',
            'total_entries': len(mood_entries),
            'average_mood': round(avg_mood, 1),
            'mood_trend': trend,
            'most_common_mood': most_common,
            'mood_distribution': dict(mood_counts),
            'daily_scores': [
                {
                    'date': entry.get('timestamp', datetime.now()).strftime('%Y-%m-%d') if isinstance(entry.get('timestamp'), datetime) else entry.get('timestamp'),
                    'score': entry.get('mood_score', 5),
                    'mood': entry.get('mood', 'neutral')
                }
                for entry in mood_entries
            ],
            'insights': insights
        }
    
    def analyze_symptom_trends(self, assessments: List[Dict], mood_entries: List[Dict]) -> Dict[str, Any]:
        """Analyze symptom trends from assessments and mood data"""
        if not assessments:
            return {
                'trend': 'no_data',
                'severity_change': None,
                'score_change': None,
                'insights': ['Complete an assessment to start tracking symptom trends.']
            }
        
        # Sort by timestamp
        sorted_assessments = sorted(assessments, key=lambda x: x.get('timestamp', datetime.min))
        
        if len(sorted_assessments) < 2:
            latest = sorted_assessments[0]
            return {
                'trend': 'baseline',
                'current_score': latest.get('score'),
                'current_severity': latest.get('severity'),
                'assessment_type': latest.get('assessment_type'),
                'insights': ['This is your baseline assessment. Complete another assessment to track trends.']
            }
        
        # Compare latest two assessments
        latest = sorted_assessments[-1]
        previous = sorted_assessments[-2]
        
        score_change = latest.get('score', 0) - previous.get('score', 0)
        
        if score_change > 5:
            trend = 'worsening'
        elif score_change < -5:
            trend = 'improving'
        else:
            trend = 'stable'
        
        # Calculate percentage change
        if previous.get('score', 0) > 0:
            percent_change = (score_change / previous.get('score')) * 100
        else:
            percent_change = 0
        
        insights = self._generate_symptom_insights(trend, score_change, latest, previous)
        
        return {
            'trend': trend,
            'current_score': latest.get('score'),
            'previous_score': previous.get('score'),
            'score_change': score_change,
            'percent_change': round(percent_change, 1),
            'current_severity': latest.get('severity'),
            'previous_severity': previous.get('severity'),
            'assessment_type': latest.get('assessment_type'),
            'assessment_history': [
                {
                    'date': a.get('timestamp').strftime('%Y-%m-%d') if isinstance(a.get('timestamp'), datetime) else a.get('timestamp'),
                    'score': a.get('score'),
                    'severity': a.get('severity')
                }
                for a in sorted_assessments[-5:]  # Last 5 assessments
            ],
            'insights': insights
        }
    
    def check_relapse_warning(self, mood_entries: List[Dict], assessments: List[Dict]) -> Dict[str, Any]:
        """Check for relapse warning signs"""
        warnings = []
        risk_level = 'low'
        risk_score = 0
        
        # Check mood decline
        if len(mood_entries) >= 7:
            recent_moods = [e.get('mood_score', 5) for e in mood_entries[-7:]]
            older_moods = [e.get('mood_score', 5) for e in mood_entries[-14:-7]] if len(mood_entries) >= 14 else recent_moods
            
            recent_avg = statistics.mean(recent_moods)
            older_avg = statistics.mean(older_moods)
            
            if older_avg - recent_avg >= self.relapse_thresholds['mood_decline']:
                warnings.append({
                    'type': 'mood_decline',
                    'severity': 'high',
                    'message': f'Your average mood has dropped by {round(older_avg - recent_avg, 1)} points in the past week.',
                    'recommendation': 'Consider reaching out to your support system or therapist.'
                })
                risk_score += 3
        
        # Check consecutive low mood days
        if len(mood_entries) >= 3:
            recent_moods = [e.get('mood_score', 5) for e in mood_entries[-3:]]
            if all(mood < 4 for mood in recent_moods):
                warnings.append({
                    'type': 'consecutive_low_days',
                    'severity': 'medium',
                    'message': 'You\'ve had 3+ consecutive days of low mood.',
                    'recommendation': 'Try a coping strategy or therapeutic exercise from the tools section.'
                })
                risk_score += 2
        
        # Check assessment score increase
        if len(assessments) >= 2:
            sorted_assessments = sorted(assessments, key=lambda x: x.get('timestamp', datetime.min))
            latest = sorted_assessments[-1]
            previous = sorted_assessments[-2]
            
            score_increase = latest.get('score', 0) - previous.get('score', 0)
            
            if score_increase >= self.relapse_thresholds['assessment_score_increase']:
                warnings.append({
                    'type': 'assessment_increase',
                    'severity': 'high',
                    'message': f'Your {latest.get("assessment_type", "assessment")} score increased by {score_increase} points.',
                    'recommendation': 'This may indicate worsening symptoms. Consider consulting with a mental health professional.'
                })
                risk_score += 3
        
        # Determine overall risk level
        if risk_score >= 5:
            risk_level = 'high'
        elif risk_score >= 3:
            risk_level = 'medium'
        else:
            risk_level = 'low'
        
        return {
            'has_warnings': len(warnings) > 0,
            'risk_level': risk_level,
            'risk_score': risk_score,
            'warnings': warnings,
            'recommendations': self._get_relapse_recommendations(risk_level),
            'emergency_resources': self._get_emergency_resources() if risk_level == 'high' else []
        }
    
    def generate_progress_visualization_data(self, mood_entries: List[Dict], assessments: List[Dict]) -> Dict[str, Any]:
        """Generate data for progress visualization charts"""
        
        # Mood over time (last 30 days)
        mood_chart_data = {
            'labels': [],
            'scores': [],
            'colors': []
        }
        
        for entry in mood_entries[-30:]:
            date = entry.get('timestamp')
            if isinstance(date, datetime):
                mood_chart_data['labels'].append(date.strftime('%m/%d'))
            else:
                mood_chart_data['labels'].append(date)
            
            score = entry.get('mood_score', 5)
            mood_chart_data['scores'].append(score)
            
            # Color based on mood
            if score >= 7:
                mood_chart_data['colors'].append('#48bb78')  # Green
            elif score >= 5:
                mood_chart_data['colors'].append('#ed8936')  # Orange
            else:
                mood_chart_data['colors'].append('#f56565')  # Red
        
        # Assessment scores over time
        assessment_chart_data = {
            'labels': [],
            'scores': [],
            'severity_levels': []
        }
        
        for assessment in assessments[-10:]:
            date = assessment.get('timestamp')
            if isinstance(date, datetime):
                assessment_chart_data['labels'].append(date.strftime('%m/%d'))
            else:
                assessment_chart_data['labels'].append(date)
            
            assessment_chart_data['scores'].append(assessment.get('score', 0))
            assessment_chart_data['severity_levels'].append(assessment.get('severity', 'unknown'))
        
        # Mood distribution pie chart
        mood_distribution = defaultdict(int)
        for entry in mood_entries:
            mood = entry.get('mood', 'neutral')
            mood_distribution[mood] += 1
        
        return {
            'mood_over_time': mood_chart_data,
            'assessment_scores': assessment_chart_data,
            'mood_distribution': {
                'labels': list(mood_distribution.keys()),
                'values': list(mood_distribution.values())
            },
            'statistics': {
                'total_mood_entries': len(mood_entries),
                'total_assessments': len(assessments),
                'average_mood': round(statistics.mean([e.get('mood_score', 5) for e in mood_entries]), 1) if mood_entries else 0,
                'mood_range': {
                    'min': min([e.get('mood_score', 5) for e in mood_entries]) if mood_entries else 0,
                    'max': max([e.get('mood_score', 5) for e in mood_entries]) if mood_entries else 0
                }
            }
        }
    
    def _generate_mood_insights(self, avg_mood: float, trend: str, mood_counts: Dict, total_entries: int) -> List[str]:
        """Generate insights from mood data"""
        insights = []
        
        if avg_mood >= 7:
            insights.append('✅ Your mood has been generally positive this week!')
        elif avg_mood >= 5:
            insights.append('😊 Your mood has been moderate this week.')
        else:
            insights.append('💙 Your mood has been low this week. Remember to use coping strategies.')
        
        if trend == 'improving':
            insights.append('📈 Great news! Your mood is trending upward.')
        elif trend == 'declining':
            insights.append('📉 Your mood has been declining. Consider reaching out for support.')
        elif trend == 'stable':
            insights.append('➡️ Your mood has been stable this week.')
        
        if total_entries >= 7:
            insights.append(f'🎯 Excellent! You tracked your mood {total_entries} times this week.')
        elif total_entries >= 4:
            insights.append(f'👍 Good job tracking your mood {total_entries} times. Try for daily tracking!')
        else:
            insights.append(f'📝 You tracked your mood {total_entries} times. Daily tracking provides better insights.')
        
        return insights
    
    def _generate_symptom_insights(self, trend: str, score_change: int, latest: Dict, previous: Dict) -> List[str]:
        """Generate insights from symptom trends"""
        insights = []
        
        if trend == 'improving':
            insights.append(f'✅ Your symptoms have improved by {abs(score_change)} points!')
            insights.append('Keep up the good work with your current strategies.')
        elif trend == 'worsening':
            insights.append(f'⚠️ Your symptoms have increased by {score_change} points.')
            insights.append('Consider discussing this with a mental health professional.')
        else:
            insights.append('➡️ Your symptoms have remained relatively stable.')
        
        current_severity = latest.get('severity', '')
        if current_severity in ['Moderate', 'Moderately Severe', 'Severe']:
            insights.append('💙 Your current severity level suggests you may benefit from professional support.')
        
        return insights
    
    def _get_relapse_recommendations(self, risk_level: str) -> List[str]:
        """Get recommendations based on risk level"""
        if risk_level == 'high':
            return [
                'Contact your therapist or mental health provider immediately',
                'Reach out to your support system (friends, family)',
                'Use crisis resources if you\'re in immediate distress',
                'Practice self-care and coping strategies daily',
                'Avoid isolation - stay connected with others'
            ]
        elif risk_level == 'medium':
            return [
                'Schedule an appointment with your therapist',
                'Increase use of therapeutic tools and coping strategies',
                'Maintain regular sleep schedule and healthy habits',
                'Connect with supportive friends or family',
                'Monitor your mood daily'
            ]
        else:
            return [
                'Continue your current self-care routine',
                'Keep tracking your mood regularly',
                'Practice therapeutic exercises weekly',
                'Maintain healthy lifestyle habits'
            ]
    
    def _get_emergency_resources(self) -> List[Dict[str, str]]:
        """Get emergency mental health resources"""
        return [
            {
                'name': 'National Suicide Prevention Lifeline',
                'phone': '988',
                'description': '24/7 crisis support'
            },
            {
                'name': 'Crisis Text Line',
                'phone': 'Text HOME to 741741',
                'description': 'Text-based crisis support'
            },
            {
                'name': 'Emergency Services',
                'phone': '911',
                'description': 'For immediate emergencies'
            }
        ]

# Create global instance
progress_tracker = ProgressTracker()
