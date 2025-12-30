"""
Flask Server - Backend API for Electron App
Provides REST endpoints for voice assistant functionality
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import base64
import numpy as np
from scipy.io.wavfile import write
import tempfile
import os
from voice_assistant import VoiceAssistant

app = Flask(__name__)
CORS(app)  # Enable CORS for Electron app

# Initialize voice assistant
assistant = VoiceAssistant(model_size="base")

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'message': 'Voice Assistant API is running'})

@app.route('/transcribe', methods=['POST'])
def transcribe():
    """
    Transcribe audio data
    Expects JSON: { "audio": "base64_encoded_audio", "sample_rate": 16000 }
    """
    try:
        data = request.json
        
        if 'audio' not in data:
            return jsonify({'error': 'No audio data provided'}), 400
        
        # Decode base64 audio
        audio_bytes = base64.b64decode(data['audio'])
        audio_array = np.frombuffer(audio_bytes, dtype=np.float32)
        
        sample_rate = data.get('sample_rate', 16000)
        
        # Save to temporary file
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_file:
            tmp_filename = tmp_file.name
            write(tmp_filename, sample_rate, audio_array)
        
        try:
            # Transcribe using Whisper
            result = assistant.model.transcribe(tmp_filename, language="en")
            text = result["text"].strip()
            
            return jsonify({
                'success': True,
                'text': text,
                'language': result.get('language', 'en')
            })
        finally:
            os.unlink(tmp_filename)
            
    except Exception as e:
        return jsonify({'error': str(e), 'success': False}), 500

@app.route('/process', methods=['POST'])
def process_intent():
    """
    Process text and return intent-based response
    Expects JSON: { "text": "user input text" }
    """
    try:
        data = request.json
        
        if 'text' not in data:
            return jsonify({'error': 'No text provided'}), 400
        
        text = data['text']
        response = assistant.process_command(text)
        intent = assistant.intent_processor.classify_intent(text)
        
        return jsonify({
            'success': True,
            'response': response,
            'intent': intent
        })
        
    except Exception as e:
        return jsonify({'error': str(e), 'success': False}), 500

@app.route('/speak', methods=['POST'])
def speak():
    """
    Convert text to speech (returns success status)
    Expects JSON: { "text": "text to speak" }
    """
    try:
        data = request.json
        
        if 'text' not in data:
            return jsonify({'error': 'No text provided'}), 400
        
        text = data['text']
        
        # This would need to be modified to return audio data for web playback
        # For now, it just confirms the text was received
        
        return jsonify({
            'success': True,
            'message': 'Text received for TTS',
            'text': text
        })
        
    except Exception as e:
        return jsonify({'error': str(e), 'success': False}), 500

@app.route('/full-interaction', methods=['POST'])
def full_interaction():
    """
    Complete interaction: transcribe audio, process intent, generate response
    Expects JSON: { "audio": "base64_encoded_audio", "sample_rate": 16000 }
    """
    try:
        data = request.json
        
        if 'audio' not in data:
            return jsonify({'error': 'No audio data provided'}), 400
        
        # Decode and transcribe audio
        audio_bytes = base64.b64decode(data['audio'])
        audio_array = np.frombuffer(audio_bytes, dtype=np.float32)
        
        sample_rate = data.get('sample_rate', 16000)
        
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_file:
            tmp_filename = tmp_file.name
            write(tmp_filename, sample_rate, audio_array)
        
        try:
            # Transcribe
            result = assistant.model.transcribe(tmp_filename, language="en")
            text = result["text"].strip()
            
            # Process intent
            response = assistant.process_command(text)
            intent = assistant.intent_processor.classify_intent(text)
            
            return jsonify({
                'success': True,
                'transcription': text,
                'intent': intent,
                'response': response
            })
        finally:
            os.unlink(tmp_filename)
            
    except Exception as e:
        return jsonify({'error': str(e), 'success': False}), 500

if __name__ == '__main__':
    print("Starting Voice Assistant Flask Server...")
    print("API will be available at http://localhost:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)
