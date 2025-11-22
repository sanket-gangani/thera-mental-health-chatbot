"""
Crisis Detection System for Mental Health Chatbot
Detects suicide risk, self-harm, and crisis situations in real-time
"""

import re
from typing import Dict, List, Tuple
from datetime import datetime

class CrisisDetector:
    """Detects crisis situations from user messages"""
    
    def __init__(self):
        # Suicide risk keywords - HIGH PRIORITY
        self.suicide_keywords = [
            # Direct expressions
            r'\b(kill myself|end my life|take my life|suicide|suicidal)\b',
            r'\b(want to die|wish I was dead|better off dead|no reason to live)\b',
            r'\b(end it all|can\'t go on|don\'t want to live)\b',
            
            # Planning indicators
            r'\b(suicide plan|how to kill|ways to die|painless death)\b',
            r'\b(goodbye cruel world|final goodbye|last message)\b',
            r'\b(wrote.*note|suicide note|farewell letter)\b',
            
            # Method references
            r'\b(overdose|pills|jump off|hang myself|gun|razor)\b',
        ]
        
        # Self-harm keywords - HIGH PRIORITY
        self.self_harm_keywords = [
            r'\b(cut myself|cutting|self harm|self-harm|hurt myself)\b',
            r'\b(burn myself|burning|hit myself|punch myself)\b',
            r'\b(scratch myself|pick at|pull out hair)\b',
            r'\b(blade|razor|knife|sharp)\b',
        ]
        
        # Severe distress keywords - MEDIUM PRIORITY
        self.severe_distress_keywords = [
            r'\b(can\'t take it|can\'t cope|falling apart|breaking down)\b',
            r'\b(give up|no hope|hopeless|helpless|worthless)\b',
            r'\b(unbearable|too much|can\'t handle|overwhelmed)\b',
            r'\b(nobody cares|all alone|no one understands)\b',
        ]
        
        # Crisis phrases - context-dependent
        self.crisis_phrases = [
            r'\b(emergency|crisis|desperate|urgent help)\b',
            r'\b(scared|terrified|panic|breakdown)\b',
            r'\b(losing control|can\'t breathe|heart racing)\b',
        ]
        
        # Protective factors (reduce risk)
        self.protective_keywords = [
            r'\b(but I won\'t|but I wouldn\'t|just thinking|not really)\b',
            r'\b(getting help|seeing therapist|taking medication)\b',
            r'\b(family|friends|support|reasons to live)\b',
        ]
    
    def detect_crisis(self, message: str) -> Dict:
        """
        Analyze message for crisis indicators
        Returns crisis level and details
        """
        message_lower = message.lower()
        
        # Check for suicide risk
        suicide_matches = self._check_patterns(message_lower, self.suicide_keywords)
        self_harm_matches = self._check_patterns(message_lower, self.self_harm_keywords)
        distress_matches = self._check_patterns(message_lower, self.severe_distress_keywords)
        crisis_matches = self._check_patterns(message_lower, self.crisis_phrases)
        protective_matches = self._check_patterns(message_lower, self.protective_keywords)
        
        # Calculate risk score
        risk_score = 0
        risk_factors = []
        
        if suicide_matches:
            risk_score += 10
            risk_factors.append("Suicidal ideation detected")
        
        if self_harm_matches:
            risk_score += 8
            risk_factors.append("Self-harm indicators detected")
        
        if distress_matches:
            risk_score += 5
            risk_factors.append("Severe distress detected")
        
        if crisis_matches:
            risk_score += 3
            risk_factors.append("Crisis language detected")
        
        # Protective factors reduce risk
        if protective_matches:
            risk_score -= 2
            risk_factors.append("Protective factors present")
        
        # Determine crisis level
        crisis_level = self._determine_crisis_level(risk_score)
        
        return {
            'is_crisis': risk_score >= 5,
            'crisis_level': crisis_level,
            'risk_score': risk_score,
            'risk_factors': risk_factors,
            'suicide_risk': len(suicide_matches) > 0,
            'self_harm_risk': len(self_harm_matches) > 0,
            'severe_distress': len(distress_matches) > 0,
            'matched_patterns': {
                'suicide': suicide_matches,
                'self_harm': self_harm_matches,
                'distress': distress_matches,
                'crisis': crisis_matches,
                'protective': protective_matches
            },
            'timestamp': datetime.utcnow().isoformat(),
            'requires_immediate_intervention': risk_score >= 10,
            'requires_emergency_contact': risk_score >= 8
        }
    
    def _check_patterns(self, text: str, patterns: List[str]) -> List[str]:
        """Check text against list of regex patterns"""
        matches = []
        for pattern in patterns:
            if re.search(pattern, text, re.IGNORECASE):
                matches.append(pattern)
        return matches
    
    def _determine_crisis_level(self, risk_score: int) -> str:
        """Determine crisis level based on risk score"""
        if risk_score >= 10:
            return "CRITICAL"  # Immediate intervention required
        elif risk_score >= 8:
            return "HIGH"      # Urgent attention needed
        elif risk_score >= 5:
            return "MEDIUM"    # Monitoring required
        elif risk_score >= 3:
            return "LOW"       # Awareness needed
        else:
            return "NONE"      # No crisis detected
    
    def get_intervention_response(self, crisis_data: Dict) -> Dict:
        """
        Generate appropriate intervention response based on crisis level
        """
        crisis_level = crisis_data['crisis_level']
        
        if crisis_level == "CRITICAL":
            return {
                'message': "I'm very concerned about what you've shared. Your safety is the most important thing right now. Please reach out for immediate help.",
                'show_crisis_resources': True,
                'show_emergency_contacts': True,
                'urgent': True,
                'resources': self._get_crisis_resources(),
                'immediate_actions': [
                    "🚨 Call 988 (Suicide & Crisis Lifeline) - Available 24/7",
                    "📱 Text 'HELLO' to 741741 (Crisis Text Line)",
                    "🏥 Go to your nearest emergency room",
                    "👥 Call a trusted friend or family member NOW",
                    "📞 Contact your therapist or mental health provider immediately"
                ]
            }
        
        elif crisis_level == "HIGH":
            return {
                'message': "I hear that you're going through an incredibly difficult time. Please know that help is available and people care about you.",
                'show_crisis_resources': True,
                'show_emergency_contacts': True,
                'urgent': True,
                'resources': self._get_crisis_resources(),
                'immediate_actions': [
                    "📞 Call 988 (Suicide & Crisis Lifeline)",
                    "💬 Text 'HELLO' to 741741 for support",
                    "👥 Reach out to someone you trust",
                    "🏥 Consider going to urgent care or ER",
                    "📝 Contact your mental health provider"
                ]
            }
        
        elif crisis_level == "MEDIUM":
            return {
                'message': "It sounds like you're struggling right now. I want you to know that support is available, and you don't have to face this alone.",
                'show_crisis_resources': True,
                'show_emergency_contacts': False,
                'urgent': False,
                'resources': self._get_support_resources(),
                'immediate_actions': [
                    "🗣️ Talk to someone you trust about how you're feeling",
                    "📞 Consider calling a crisis helpline: 988",
                    "📝 Schedule an appointment with a therapist",
                    "🧘 Practice grounding techniques",
                    "📱 Use a mental health app for immediate support"
                ]
            }
        
        else:
            return {
                'message': "I'm here to support you. If you're feeling overwhelmed, please don't hesitate to reach out for help.",
                'show_crisis_resources': False,
                'show_emergency_contacts': False,
                'urgent': False,
                'resources': self._get_support_resources(),
                'immediate_actions': []
            }
    
    def _get_crisis_resources(self) -> Dict:
        """Get emergency crisis resources"""
        return {
            'hotlines': {
                '988': {
                    'name': 'Suicide & Crisis Lifeline',
                    'phone': '988',
                    'description': 'Free, confidential support 24/7',
                    'available': '24/7'
                },
                'crisis_text': {
                    'name': 'Crisis Text Line',
                    'contact': 'Text HELLO to 741741',
                    'description': 'Free, 24/7 crisis support via text',
                    'available': '24/7'
                },
                'trevor': {
                    'name': 'Trevor Project (LGBTQ+)',
                    'phone': '1-866-488-7386',
                    'text': 'Text START to 678-678',
                    'description': 'Crisis support for LGBTQ+ youth',
                    'available': '24/7'
                },
                'veterans': {
                    'name': 'Veterans Crisis Line',
                    'phone': '1-800-273-8255 (Press 1)',
                    'text': 'Text 838255',
                    'description': 'Support for veterans and service members',
                    'available': '24/7'
                }
            },
            'international': {
                'name': 'International Association for Suicide Prevention',
                'website': 'https://www.iasp.info/resources/Crisis_Centres/',
                'description': 'Find crisis centers worldwide'
            },
            'emergency': {
                'us': '911',
                'uk': '999 or 111',
                'description': 'For immediate life-threatening emergencies'
            }
        }
    
    def _get_support_resources(self) -> Dict:
        """Get general support resources"""
        return {
            'helplines': {
                'samhsa': {
                    'name': 'SAMHSA National Helpline',
                    'phone': '1-800-662-4357',
                    'description': 'Treatment referral and information',
                    'available': '24/7'
                },
                'nami': {
                    'name': 'NAMI Helpline',
                    'phone': '1-800-950-6264',
                    'description': 'Mental health support and resources',
                    'available': 'Mon-Fri 10am-10pm ET'
                }
            },
            'online': {
                'therapy': 'Consider online therapy platforms like BetterHelp or Talkspace',
                'support_groups': 'Look for local or online support groups',
                'apps': 'Try mental health apps like Calm, Headspace, or Sanvello'
            }
        }


# Create singleton instance
crisis_detector = CrisisDetector()
