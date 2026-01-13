import whisper
import torch
import warnings

warnings.filterwarnings("ignore")

class WhisperTranscriber:
    """
    Speech-to-text conversion using OpenAI Whisper
    """
    
    def __init__(self, model_name="base"):
        """
        Initialize Whisper model
        
        Args:
            model_name: Model size (tiny, base, small, medium, large)
        """
        print(f"Loading Whisper {model_name} model...")
        
        # Use CPU for stability (set device="cuda" if GPU available)
        self.device = "cpu"
        self.model = whisper.load_model(model_name, device=self.device)
        
        print(f"✓ Whisper model loaded on {self.device}")
    
    def transcribe(self, audio_path):
        """
        Transcribe audio file to text
        
        Args:
            audio_path: Path to audio file (WAV, MP3, etc.)
            
        Returns:
            dict: {
                "text": str,
                "confidence": float (0.0-1.0)
            }
        """
        try:
            # Transcribe audio
            result = self.model.transcribe(
                audio_path,
                language="en",  # British English
                task="transcribe",
                fp16=False  # Use FP32 for CPU
            )
            
            # Extract text and calculate confidence
            text = result["text"].strip()
            
            # Whisper doesn't provide direct confidence scores
            # Use average log probability as proxy
            segments = result.get("segments", [])
            if segments:
                avg_logprob = sum(s.get("avg_logprob", -1.0) for s in segments) / len(segments)
                # Convert log probability to confidence (0-1 range)
                # Whisper logprobs typically range from -1.0 (low) to -0.1 (high)
                confidence = max(0.0, min(1.0, (avg_logprob + 1.0) / 0.9))
            else:
                confidence = 0.5  # Default
            
            return {
                "text": text,
                "confidence": round(confidence, 3)
            }
            
        except Exception as e:
            print(f"❌ Transcription error: {e}")
            return {
                "text": "",
                "confidence": 0.0
            }
