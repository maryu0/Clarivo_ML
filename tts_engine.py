from gtts import gTTS
import io
import os

class TTSEngine:
    """
    Text-to-Speech engine using Google TTS
    """
    
    def __init__(self, lang='en', tld='co.uk', slow=True):
        """
        Initialize TTS engine
        
        Args:
            lang: Language code (default: 'en')
            tld: Top-level domain for accent (default: 'co.uk' for British)
            slow: Speak slowly for clarity (default: True)
        """
        self.lang = lang
        self.tld = tld
        self.slow = slow
        print(f"✓ TTS Engine initialized (lang={lang}, accent={tld}, slow={slow})")
    
    def generate_audio(self, text, output_path=None):
        """
        Generate pronunciation audio from text
        
        Args:
            text: Text to convert to speech
            output_path: Optional path to save MP3 file
            
        Returns:
            bytes: MP3 audio data
        """
        try:
            # Generate TTS
            tts = gTTS(
                text=text,
                lang=self.lang,
                tld=self.tld,
                slow=self.slow
            )
            
            # Save to file if path provided
            if output_path:
                tts.save(output_path)
                with open(output_path, 'rb') as f:
                    audio_bytes = f.read()
                return audio_bytes
            else:
                # Return bytes directly
                audio_buffer = io.BytesIO()
                tts.write_to_fp(audio_buffer)
                audio_buffer.seek(0)
                return audio_buffer.read()
                
        except Exception as e:
            print(f"❌ TTS error: {e}")
            return None
    
    def generate_pronunciation_guide(self, word, save_dir="temp_audio"):
        """
        Generate pronunciation guide for a specific word
        
        Args:
            word: Word to generate pronunciation for
            save_dir: Directory to save audio files
            
        Returns:
            str: Path to generated audio file
        """
        # Create directory if it doesn't exist
        os.makedirs(save_dir, exist_ok=True)
        
        # Generate filename
        filename = f"{word.replace(' ', '_')}_pronunciation.mp3"
        filepath = os.path.join(save_dir, filename)
        
        # Generate audio
        self.generate_audio(word, filepath)
        
        return filepath
