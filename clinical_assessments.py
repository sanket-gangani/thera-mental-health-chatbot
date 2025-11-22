"""
Clinical Assessment Tools for Mental Health Detection
Includes PHQ-9 (Depression) and GAD-7 (Anxiety) standardized assessments
"""

from datetime import datetime
from typing import Dict, List, Tuple

class ClinicalAssessment:
    """Base class for clinical assessments"""
    
    def __init__(self):
        self.questions = []
        self.name = ""
        self.description = ""
    
    def calculate_score(self, responses: List[int]) -> int:
        """Calculate total score from responses"""
        return sum(responses)
    
    def get_severity(self, score: int) -> Tuple[str, str, str]:
        """Get severity level, description, and recommendations"""
        raise NotImplementedError
    
    def get_questions(self) -> List[Dict]:
        """Get all questions"""
        return self.questions


class PHQ9Assessment(ClinicalAssessment):
    """
    PHQ-9 (Patient Health Questionnaire-9)
    Standard depression screening tool
    """
    
    def __init__(self):
        super().__init__()
        self.name = "PHQ-9"
        self.description = "Depression Screening"
        
        self.questions = [
            {
                "id": 1,
                "text": "Little interest or pleasure in doing things",
                "category": "anhedonia"
            },
            {
                "id": 2,
                "text": "Feeling down, depressed, or hopeless",
                "category": "mood"
            },
            {
                "id": 3,
                "text": "Trouble falling or staying asleep, or sleeping too much",
                "category": "sleep"
            },
            {
                "id": 4,
                "text": "Feeling tired or having little energy",
                "category": "energy"
            },
            {
                "id": 5,
                "text": "Poor appetite or overeating",
                "category": "appetite"
            },
            {
                "id": 6,
                "text": "Feeling bad about yourself - or that you are a failure or have let yourself or your family down",
                "category": "self_worth"
            },
            {
                "id": 7,
                "text": "Trouble concentrating on things, such as reading the newspaper or watching television",
                "category": "concentration"
            },
            {
                "id": 8,
                "text": "Moving or speaking so slowly that other people could have noticed. Or the opposite - being so fidgety or restless that you have been moving around a lot more than usual",
                "category": "psychomotor"
            },
            {
                "id": 9,
                "text": "Thoughts that you would be better off dead, or of hurting yourself in some way",
                "category": "suicidal_ideation"
            }
        ]
        
        self.response_options = [
            {"value": 0, "label": "Not at all"},
            {"value": 1, "label": "Several days"},
            {"value": 2, "label": "More than half the days"},
            {"value": 3, "label": "Nearly every day"}
        ]
    
    def get_severity(self, score: int) -> Tuple[str, str, str, List[str]]:
        """
        Get severity level based on PHQ-9 score
        Returns: (level, description, color, recommendations)
        """
        if score >= 20:
            return (
                "Severe",
                "Severe depression - Immediate professional help recommended",
                "critical",
                [
                    "🚨 Seek immediate professional mental health care",
                    "📞 Contact a mental health crisis line",
                    "👨‍⚕️ Schedule urgent appointment with psychiatrist or therapist",
                    "👥 Reach out to trusted friends or family for support",
                    "⚠️ Do not ignore these symptoms - professional help is essential"
                ]
            )
        elif score >= 15:
            return (
                "Moderately Severe",
                "Moderately severe depression - Professional treatment strongly recommended",
                "high",
                [
                    "👨‍⚕️ Schedule appointment with mental health professional within 1-2 weeks",
                    "💊 Consider medication evaluation with psychiatrist",
                    "🗣️ Start psychotherapy (CBT or interpersonal therapy recommended)",
                    "👥 Inform trusted friends/family about your struggles",
                    "📝 Keep daily mood journal to track patterns"
                ]
            )
        elif score >= 10:
            return (
                "Moderate",
                "Moderate depression - Professional consultation recommended",
                "medium",
                [
                    "👨‍⚕️ Schedule appointment with therapist or counselor",
                    "🧘 Practice stress management techniques daily",
                    "🏃 Engage in regular physical activity (30 min/day)",
                    "😴 Maintain consistent sleep schedule",
                    "👥 Stay connected with supportive friends and family",
                    "📱 Consider mental health apps for daily support"
                ]
            )
        elif score >= 5:
            return (
                "Mild",
                "Mild depression - Self-care and monitoring recommended",
                "low",
                [
                    "📝 Monitor symptoms - retake assessment in 2 weeks",
                    "🏃 Exercise regularly (proven to reduce depression)",
                    "🧘 Practice mindfulness or meditation",
                    "😴 Prioritize good sleep hygiene",
                    "🤝 Maintain social connections",
                    "📚 Consider self-help resources or support groups",
                    "⚠️ If symptoms worsen, seek professional help"
                ]
            )
        else:
            return (
                "Minimal/None",
                "Minimal or no depression detected",
                "none",
                [
                    "✅ Continue healthy lifestyle habits",
                    "🧘 Practice preventive mental health care",
                    "🏃 Maintain regular exercise routine",
                    "👥 Nurture social relationships",
                    "📝 Retake assessment if you notice mood changes"
                ]
            )
    
    def check_suicide_risk(self, responses: List[int]) -> bool:
        """Check if question 9 (suicidal ideation) was answered positively"""
        if len(responses) >= 9:
            return responses[8] > 0  # Question 9 index is 8
        return False


class GAD7Assessment(ClinicalAssessment):
    """
    GAD-7 (Generalized Anxiety Disorder-7)
    Standard anxiety screening tool
    """
    
    def __init__(self):
        super().__init__()
        self.name = "GAD-7"
        self.description = "Anxiety Screening"
        
        self.questions = [
            {
                "id": 1,
                "text": "Feeling nervous, anxious, or on edge",
                "category": "nervousness"
            },
            {
                "id": 2,
                "text": "Not being able to stop or control worrying",
                "category": "worry"
            },
            {
                "id": 3,
                "text": "Worrying too much about different things",
                "category": "excessive_worry"
            },
            {
                "id": 4,
                "text": "Trouble relaxing",
                "category": "relaxation"
            },
            {
                "id": 5,
                "text": "Being so restless that it's hard to sit still",
                "category": "restlessness"
            },
            {
                "id": 6,
                "text": "Becoming easily annoyed or irritable",
                "category": "irritability"
            },
            {
                "id": 7,
                "text": "Feeling afraid as if something awful might happen",
                "category": "fear"
            }
        ]
        
        self.response_options = [
            {"value": 0, "label": "Not at all"},
            {"value": 1, "label": "Several days"},
            {"value": 2, "label": "More than half the days"},
            {"value": 3, "label": "Nearly every day"}
        ]
    
    def get_severity(self, score: int) -> Tuple[str, str, str, List[str]]:
        """
        Get severity level based on GAD-7 score
        Returns: (level, description, color, recommendations)
        """
        if score >= 15:
            return (
                "Severe",
                "Severe anxiety - Professional treatment recommended",
                "critical",
                [
                    "👨‍⚕️ Seek professional mental health care immediately",
                    "💊 Consider medication evaluation with psychiatrist",
                    "🗣️ Start therapy (CBT is highly effective for anxiety)",
                    "🧘 Practice daily relaxation techniques",
                    "📞 Contact crisis line if experiencing panic attacks",
                    "⚠️ Avoid self-medication with alcohol or drugs"
                ]
            )
        elif score >= 10:
            return (
                "Moderate",
                "Moderate anxiety - Professional consultation recommended",
                "high",
                [
                    "👨‍⚕️ Schedule appointment with therapist or counselor",
                    "🧘 Learn and practice anxiety management techniques",
                    "🫁 Practice deep breathing exercises daily",
                    "🏃 Regular exercise helps reduce anxiety",
                    "☕ Limit caffeine and alcohol intake",
                    "😴 Maintain regular sleep schedule",
                    "📱 Consider anxiety management apps"
                ]
            )
        elif score >= 5:
            return (
                "Mild",
                "Mild anxiety - Self-care strategies recommended",
                "medium",
                [
                    "🧘 Practice mindfulness and meditation",
                    "🫁 Learn deep breathing techniques",
                    "🏃 Exercise regularly (30 minutes/day)",
                    "😴 Prioritize good sleep hygiene",
                    "📝 Keep anxiety journal to identify triggers",
                    "🤝 Talk to trusted friends or family",
                    "📚 Consider self-help resources",
                    "⚠️ Monitor symptoms - seek help if worsening"
                ]
            )
        else:
            return (
                "Minimal/None",
                "Minimal or no anxiety detected",
                "none",
                [
                    "✅ Continue healthy lifestyle habits",
                    "🧘 Practice stress management as prevention",
                    "🏃 Maintain regular exercise",
                    "😴 Keep consistent sleep schedule",
                    "📝 Retake assessment if you notice increased worry"
                ]
            )


class AssessmentManager:
    """Manages clinical assessments and scoring"""
    
    def __init__(self):
        self.phq9 = PHQ9Assessment()
        self.gad7 = GAD7Assessment()
    
    def get_assessment(self, assessment_type: str) -> ClinicalAssessment:
        """Get assessment by type"""
        if assessment_type.lower() == "phq9":
            return self.phq9
        elif assessment_type.lower() == "gad7":
            return self.gad7
        else:
            raise ValueError(f"Unknown assessment type: {assessment_type}")
    
    def score_assessment(self, assessment_type: str, responses: List[int]) -> Dict:
        """
        Score an assessment and return results
        """
        assessment = self.get_assessment(assessment_type)
        score = assessment.calculate_score(responses)
        severity, description, risk_level, recommendations = assessment.get_severity(score)
        
        result = {
            "assessment_type": assessment_type.upper(),
            "assessment_name": assessment.name,
            "score": score,
            "max_score": len(assessment.questions) * 3,
            "severity": severity,
            "description": description,
            "risk_level": risk_level,
            "recommendations": recommendations,
            "timestamp": datetime.utcnow().isoformat(),
            "responses": responses
        }
        
        # Check for suicide risk in PHQ-9
        if assessment_type.lower() == "phq9":
            result["suicide_risk_indicated"] = assessment.check_suicide_risk(responses)
            if result["suicide_risk_indicated"]:
                result["crisis_alert"] = True
                result["crisis_message"] = "⚠️ IMPORTANT: You indicated thoughts of self-harm. Please reach out for immediate help."
                result["crisis_resources"] = {
                    "988": "Suicide & Crisis Lifeline (US)",
                    "text": "Text 'HELLO' to 741741 (Crisis Text Line)",
                    "international": "Visit befrienders.org for local resources"
                }
        
        return result
    
    def get_assessment_questions(self, assessment_type: str) -> Dict:
        """Get questions for an assessment"""
        assessment = self.get_assessment(assessment_type)
        return {
            "name": assessment.name,
            "description": assessment.description,
            "questions": assessment.questions,
            "response_options": assessment.response_options,
            "instructions": self._get_instructions(assessment_type)
        }
    
    def _get_instructions(self, assessment_type: str) -> str:
        """Get instructions for assessment"""
        if assessment_type.lower() == "phq9":
            return "Over the last 2 weeks, how often have you been bothered by any of the following problems?"
        elif assessment_type.lower() == "gad7":
            return "Over the last 2 weeks, how often have you been bothered by the following problems?"
        return ""


# Create singleton instance
assessment_manager = AssessmentManager()
