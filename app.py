from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import os
import base64
import tempfile
import time
from whisper_transcriber import WhisperTranscriber
from combined_scorer import CombinedScorer
from feedback_generator import FeedbackGenerator
from tts_engine import TTSEngine

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for backend communication

# Initialize ML models (load once at startup)
print("=" * 50)
print("Initializing ML Service...")
print("=" * 50)

transcriber = WhisperTranscriber(model_name="base")
scorer = CombinedScorer()
feedback_gen = FeedbackGenerator()
tts_engine = TTSEngine(lang='en', tld='co.uk', slow=True)

print("=" * 50)
print("✓ All models loaded successfully!")
print("=" * 50)

# Practice sentences
EXERCISE_SENTENCES = {
    "vowels": [
        "Open vowel sounds help improve clarity",
        "The owl and the eagle soar overhead",
        "Amazing ocean waves are awesome",
        "I enjoy eating apples every afternoon",
    ],
    "fluency": [
        "The quick brown fox jumps over the lazy dog",
        "I enjoy walking in the park every morning",
        "She reads books before going to sleep",
        "The weather is beautiful today",
    ],
    "general": [
        "Hello, how are you doing today?",
        "My favorite color is deep blue",
        "Practice makes perfect every time",
        "Technology improves our daily lives",
    ],
}

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "models": {
            "whisper": "loaded",
            "scorer": "loaded",
            "feedback": "loaded",
            "tts": "loaded"
        }
    })

@app.route('/analyze', methods=['POST'])
def analyze_speech():
    """
    Analyze speech audio
    
    Expected JSON:
    {
        "audioData": "base64_encoded_audio",
        "targetPhrase": "expected text",
        "language": "en-US"
    }
    
    Returns:
    {
        "success": true,
        "transcription": {...},
        "scoring": {...},
        "feedback": "..."
    }
    """
    try:
        data = request.json
        
        # Validate input
        if not data or 'audioData' not in data or 'targetPhrase' not in data:
            return jsonify({
                "success": False,
                "error": "Missing required fields: audioData, targetPhrase"
            }), 400
        
        audio_data = data['audioData']
        target_phrase = data['targetPhrase']
        language = data.get('language', 'en-US')
        
        print(f"\n📝 Analyzing speech...")
        print(f"Target: {target_phrase}")
        print(f"Language: {language}")
        
        # Decode base64 audio
        try:
            # Remove data URL prefix if present
            if ',' in audio_data:
                audio_data = audio_data.split(',')[1]
            audio_bytes = base64.b64decode(audio_data)
        except Exception as e:
            return jsonify({
                "success": False,
                "error": f"Invalid audio data: {str(e)}"
            }), 400
        
        # Save audio to temporary file
        with tempfile.NamedTemporaryFile(suffix='.webm', delete=False) as temp_audio:
            temp_audio.write(audio_bytes)
            temp_audio_path = temp_audio.name
        
        try:
            # Step 1: Transcribe audio
            start_time = time.time()
            transcription_result = transcriber.transcribe(temp_audio_path)
            transcription_time = time.time() - start_time
            
            print(f"✓ Transcribed in {transcription_time:.2f}s: {transcription_result['text']}")
            
            # Calculate duration (rough estimate)
            duration = transcription_time * 0.5  # Approximate
            
            # Step 2: Score the transcription
            scoring_result = scorer.score(
                reference=target_phrase,
                hypothesis=transcription_result['text'],
                whisper_confidence=transcription_result['confidence'],
                duration=duration
            )
            
            print(f"✓ Score: {scoring_result['score']}/100 ({scoring_result['color']})")
            
            # Step 3: Generate feedback
            feedback = feedback_gen.generate_feedback(scoring_result['score'])
            
            print(f"✓ Feedback: {feedback}")
            
            # Convert numpy types to Python types for JSON serialization
            def convert_to_python_types(obj):
                """Convert numpy types to Python native types"""
                import numpy as np
                if isinstance(obj, np.integer):
                    return int(obj)
                elif isinstance(obj, np.floating):
                    return float(obj)
                elif isinstance(obj, np.ndarray):
                    return obj.tolist()
                elif isinstance(obj, dict):
                    return {k: convert_to_python_types(v) for k, v in obj.items()}
                elif isinstance(obj, list):
                    return [convert_to_python_types(item) for item in obj]
                return obj
            
            # Return results with converted types
            return jsonify({
                "success": True,
                "transcription": {
                    "text": str(transcription_result['text']),
                    "confidence": float(transcription_result['confidence'])
                },
                "scoring": {
                    "finalScore": float(scoring_result['score']),
                    "color": str(scoring_result['color']),
                    "accuracy": float(scoring_result['breakdown']['wer']),
                    "fluency": float(scoring_result['breakdown']['cer']),
                    "prosody": int(scoring_result['breakdown']['prosody']),
                    "wpm": int(scoring_result['breakdown']['wpm']),
                    "duration": float(round(duration, 2)),
                    "wordComparison": convert_to_python_types(scoring_result['wordErrors'])
                },
                "feedback": str(feedback)
            })
            
        finally:
            # Clean up temporary file
            if os.path.exists(temp_audio_path):
                os.unlink(temp_audio_path)
    
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/exercises', methods=['GET'])
def get_exercises():
    """
    Get practice sentences
    
    Query params:
        category: vowels, fluency, general (default: all)
    
    Returns:
    {
        "success": true,
        "exercises": {...}
    }
    """
    category = request.args.get('category', 'all')
    
    if category == 'all':
        exercises = EXERCISE_SENTENCES
    elif category in EXERCISE_SENTENCES:
        exercises = {category: EXERCISE_SENTENCES[category]}
    else:
        return jsonify({
            "success": False,
            "error": f"Invalid category: {category}"
        }), 400
    
    return jsonify({
        "success": True,
        "exercises": exercises
    })

@app.route('/pronounce', methods=['POST'])
def generate_pronunciation():
    """
    Generate pronunciation audio for a word/phrase
    
    Expected JSON:
    {
        "text": "word or phrase"
    }
    
    Returns: MP3 audio file
    """
    try:
        data = request.json
        
        if not data or 'text' not in data:
            return jsonify({
                "success": False,
                "error": "Missing required field: text"
            }), 400
        
        text = data['text']
        
        # Generate audio
        audio_bytes = tts_engine.generate_audio(text)
        
        if audio_bytes:
            # Save to temporary file and send
            with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as temp_audio:
                temp_audio.write(audio_bytes)
                temp_audio_path = temp_audio.name
            
            return send_file(
                temp_audio_path,
                mimetype='audio/mpeg',
                as_attachment=True,
                download_name=f"{text[:20]}_pronunciation.mp3"
            )
        else:
            return jsonify({
                "success": False,
                "error": "Failed to generate audio"
            }), 500
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

if __name__ == '__main__':
    # Run on port 5001 (backend is on 5000)
    port = int(os.environ.get('PORT', 5001))
    print(f"\n🚀 Starting ML Service on port {port}...")
    app.run(host='0.0.0.0', port=port, debug=False)
