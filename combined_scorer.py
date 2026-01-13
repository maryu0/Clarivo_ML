import jiwer
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
import re

class CombinedScorer:
    """
    Compute overall speech clarity score (0-100) using:
    - Word Error Rate (WER) - 40%
    - Character Error Rate (CER) - 30%
    - Semantic Similarity - 30%
    """
    
    def __init__(self):
        """Initialize semantic similarity model"""
        print("Loading semantic similarity model...")
        self.semantic_model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
        print("✓ Semantic model loaded")
    
    def calculate_wer(self, reference, hypothesis):
        """
        Calculate Word Error Rate
        
        Args:
            reference: Expected text
            hypothesis: Transcribed text
            
        Returns:
            float: WER score (0.0 = perfect, 1.0 = all wrong)
        """
        try:
            wer = jiwer.wer(reference, hypothesis)
            return min(1.0, wer)  # Cap at 1.0
        except:
            return 1.0
    
    def calculate_cer(self, reference, hypothesis):
        """
        Calculate Character Error Rate
        
        Args:
            reference: Expected text
            hypothesis: Transcribed text
            
        Returns:
            float: CER score (0.0 = perfect, 1.0 = all wrong)
        """
        try:
            cer = jiwer.cer(reference, hypothesis)
            return min(1.0, cer)
        except:
            return 1.0
    
    def calculate_semantic_similarity(self, reference, hypothesis):
        """
        Calculate semantic similarity using sentence embeddings
        
        Args:
            reference: Expected text
            hypothesis: Transcribed text
            
        Returns:
            float: Similarity score (0.0-1.0)
        """
        try:
            # Generate embeddings
            embeddings = self.semantic_model.encode([reference, hypothesis])
            
            # Calculate cosine similarity
            similarity = cosine_similarity([embeddings[0]], [embeddings[1]])[0][0]
            
            return max(0.0, min(1.0, similarity))
        except:
            return 0.0
    
    def calculate_wpm(self, text, duration):
        """
        Calculate words per minute
        
        Args:
            text: Spoken text
            duration: Duration in seconds
            
        Returns:
            int: Words per minute
        """
        if duration <= 0:
            return 0
        word_count = len(text.split())
        wpm = (word_count / duration) * 60
        return round(wpm)
    
    def split_syllables(self, word):
        """
        Simple syllable splitting using vowel heuristics
        
        Args:
            word: Word to split
            
        Returns:
            list: Syllables
        """
        word = word.lower()
        vowels = "aeiouy"
        syllables = []
        current = ""
        
        for i, char in enumerate(word):
            current += char
            # Split at vowel if next char is consonant
            if char in vowels:
                if i + 1 < len(word) and word[i + 1] not in vowels:
                    syllables.append(current)
                    current = ""
        
        if current:
            syllables.append(current)
        
        return syllables if syllables else [word]
    
    def analyze_word_errors(self, reference, hypothesis):
        """
        Analyze word-level errors with syllable breakdown
        
        Args:
            reference: Expected text
            hypothesis: Transcribed text
            
        Returns:
            list: Word error details
        """
        ref_words = reference.lower().split()
        hyp_words = hypothesis.lower().split()
        
        # Align words using simple matching
        word_errors = []
        max_len = max(len(ref_words), len(hyp_words))
        
        for i in range(max_len):
            expected = ref_words[i] if i < len(ref_words) else ""
            spoken = hyp_words[i] if i < len(hyp_words) else ""
            
            if expected or spoken:
                # Check if words match (case-insensitive, ignoring punctuation)
                is_correct = expected.lower().strip('.,!?;:') == spoken.lower().strip('.,!?;:')
                
                word_errors.append({
                    "word": spoken or expected,
                    "expected": expected,
                    "spoken": spoken,
                    "correct": is_correct,
                    "syllables": self.split_syllables(expected or spoken)
                })
        
        return word_errors
    
    def score(self, reference, hypothesis, whisper_confidence, duration=None):
        """
        Calculate combined speech clarity score
        
        Args:
            reference: Expected text
            hypothesis: Transcribed text
            whisper_confidence: Confidence from Whisper (0.0-1.0)
            duration: Audio duration in seconds (optional)
            
        Returns:
            dict: Complete scoring breakdown
        """
        # Calculate individual metrics
        wer = self.calculate_wer(reference, hypothesis)
        cer = self.calculate_cer(reference, hypothesis)
        semantic = self.calculate_semantic_similarity(reference, hypothesis)
        
        # Convert error rates to scores (invert: 0 error = 100 score)
        wer_score = (1.0 - wer) * 100
        cer_score = (1.0 - cer) * 100
        semantic_score = semantic * 100
        
        # Weighted combination (WER 40%, CER 30%, Semantic 30%)
        final_score = (
            wer_score * 0.40 +
            cer_score * 0.30 +
            semantic_score * 0.30
        )
        
        # Apply confidence penalty
        final_score = final_score * (0.7 + 0.3 * whisper_confidence)
        
        # Determine color
        if final_score >= 80:
            color = "green"
        elif final_score >= 60:
            color = "yellow"
        else:
            color = "red"
        
        # Calculate WPM
        wpm = 0
        if duration:
            wpm = self.calculate_wpm(hypothesis, duration)
        
        # Prosody proxy (simplified)
        prosody_score = round((whisper_confidence * 50) + (final_score * 0.5))
        
        # Word errors
        word_errors = self.analyze_word_errors(reference, hypothesis)
        
        return {
            "score": round(final_score, 1),
            "color": color,
            "breakdown": {
                "wer": round(wer_score, 1),
                "cer": round(cer_score, 1),
                "semantic": round(semantic_score, 1),
                "wpm": wpm,
                "prosody": prosody_score
            },
            "wordErrors": word_errors
        }
