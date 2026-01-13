# ML Service for Clarivo Speech Therapy

This service provides speech analysis ML models for the Clarivo application.

## Models Included

1. **WhisperTranscriber** - OpenAI Whisper for speech-to-text
2. **CombinedScorer** - WER, CER, and semantic similarity scoring
3. **FeedbackGenerator** - Rule-based encouraging feedback
4. **TTSEngine** - Text-to-speech for pronunciation guidance

## Installation

### Prerequisites

- Python 3.9 or higher
- pip

### Setup

1. Create a virtual environment:

```bash
python -m venv venv
```

2. Activate virtual environment:

```bash
# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

Note: First run will download Whisper model (~140MB) and sentence-transformers model (~80MB).

## Running the Service

```bash
python app.py
```

The service will start on **http://localhost:5001**

## API Endpoints

### POST /analyze

Analyze speech audio

**Request:**

```json
{
  "audioData": "base64_encoded_audio",
  "targetPhrase": "expected text",
  "language": "en-US"
}
```

**Response:**

```json
{
  "success": true,
  "transcription": {
    "text": "transcribed speech",
    "confidence": 0.95
  },
  "scoring": {
    "finalScore": 85.5,
    "color": "green",
    "accuracy": 88.0,
    "fluency": 85.0,
    "prosody": 82.0,
    "wpm": 120,
    "duration": 3.5,
    "wordComparison": [...]
  },
  "feedback": "Excellent clarity!"
}
```

### GET /exercises

Get practice sentences

**Query params:** `category` (vowels|fluency|general|all)

### POST /pronounce

Generate pronunciation audio

**Request:**

```json
{
  "text": "word or phrase"
}
```

**Response:** MP3 audio file

### GET /health

Health check endpoint

## Architecture

```
Frontend (React)
    ↓
Backend (Node.js/Express on port 5000)
    ↓
ML Service (Flask on port 5001)
    ↓ Uses:
    - OpenAI Whisper (transcription)
    - jiwer (WER/CER)
    - sentence-transformers (semantic similarity)
    - gTTS (text-to-speech)
```

## Model Details

### WhisperTranscriber

- Model: `openai/whisper-base` (~140MB)
- Device: CPU (stable, cross-platform)
- Output: Text + confidence score

### CombinedScorer

- WER (40% weight): Word-level accuracy
- CER (30% weight): Character-level accuracy
- Semantic (30% weight): Meaning similarity using sentence-transformers
- Scoring: 0-100 scale with color coding (green/yellow/red)

### FeedbackGenerator

- Rule-based system
- Score ranges: High (80+), Medium (50-80), Low (<50)
- Rotates through encouraging messages

### TTSEngine

- Library: Google Text-to-Speech (gTTS)
- Accent: British English (co.uk)
- Speed: 0.85x (slow=True for clarity)

## Troubleshooting

### Import errors

Make sure virtual environment is activated and all dependencies are installed.

### Whisper model download fails

Check internet connection. Model downloads automatically on first run.

### Out of memory

Whisper base model uses ~1GB RAM. Use `tiny` model if needed:

```python
transcriber = WhisperTranscriber(model_name="tiny")
```

### Slow performance

First request is slower (model loading). Subsequent requests are faster.

## Production Notes

- Models are loaded once at startup (not per-request)
- Use CPU for stability; GPU optional for speed
- Health check endpoint for monitoring: `/health`
- All scoring is deterministic and explainable
- This is practice feedback, not medical diagnosis
