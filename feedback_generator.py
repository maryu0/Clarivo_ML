class FeedbackGenerator:
    """
    Rule-based feedback generator for speech practice
    """
    
    # Feedback messages by score range
    FEEDBACK_MESSAGES = {
        "high": [
            "Excellent clarity! Your pronunciation is spot on!",
            "Perfect pronunciation! Keep up the great work!",
            "Outstanding! You're speaking with excellent clarity!",
            "Wonderful job! Your speech is very clear!",
            "Fantastic! You're mastering this beautifully!"
        ],
        "medium": [
            "Good effort! Keep practicing for even better results!",
            "Nice progress! Focus on clarity and pacing!",
            "Well done! A bit more practice will make it perfect!",
            "Good work! Try speaking a bit more slowly!",
            "Keep it up! You're on the right track!"
        ],
        "low": [
            "Try speaking more slowly and clearly",
            "Let's practice together - take your time!",
            "Break the words down into smaller parts",
            "Focus on pronouncing each word clearly",
            "Keep practicing! You'll get there with time!"
        ]
    }
    
    def __init__(self):
        """Initialize feedback generator"""
        self.message_index = {"high": 0, "medium": 0, "low": 0}
    
    def generate_feedback(self, score):
        """
        Generate encouraging feedback based on score
        
        Args:
            score: Clarity score (0-100)
            
        Returns:
            str: Encouraging feedback message
        """
        # Determine category
        if score >= 80:
            category = "high"
        elif score >= 50:
            category = "medium"
        else:
            category = "low"
        
        # Get messages for this category
        messages = self.FEEDBACK_MESSAGES[category]
        
        # Rotate through messages
        index = self.message_index[category] % len(messages)
        self.message_index[category] += 1
        
        return messages[index]
    
    def generate_detailed_feedback(self, score, breakdown):
        """
        Generate detailed feedback with specific guidance
        
        Args:
            score: Overall score
            breakdown: Scoring breakdown dict
            
        Returns:
            dict: Detailed feedback
        """
        base_feedback = self.generate_feedback(score)
        
        # Add specific tips based on weak areas
        tips = []
        
        if breakdown.get("wer", 100) < 70:
            tips.append("Focus on pronouncing each word clearly")
        
        if breakdown.get("cer", 100) < 70:
            tips.append("Pay attention to individual sounds")
        
        if breakdown.get("semantic", 100) < 70:
            tips.append("Make sure you're saying the right words")
        
        if breakdown.get("wpm", 0) < 80:
            tips.append("Try speaking a bit faster")
        elif breakdown.get("wpm", 0) > 180:
            tips.append("Slow down for better clarity")
        
        return {
            "main": base_feedback,
            "tips": tips,
            "encouragement": "Remember, every practice session helps you improve! 💪"
        }
