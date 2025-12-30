"""
Voice Assistant - Main Module
Handles core voice assistant functionality with Whisper STT and TTS
"""

import whisper
import pyttsx3
import sounddevice as sd
import numpy as np
import queue
import threading
from scipy.io.wavfile import write
import tempfile
import os
from intent_processor import IntentProcessor

class VoiceAssistant:
    def __init__(self, model_size="base"):
        """Initialize voice assistant with specified Whisper model"""
        print("Loading Whisper model...")
        self.model = whisper.load_model(model_size)
        
        print("Initializing TTS engine...")
        self.tts_engine = pyttsx3.init()
        self.tts_engine.setProperty('rate', 175)
        self.tts_engine.setProperty('volume', 0.9)
        
        self.intent_processor = IntentProcessor()
        
        self.sample_rate = 16000
        self.is_listening = False
        self.audio_queue = queue.Queue()
        
    def speak(self, text):
        """Convert text to speech"""
        print(f"Assistant: {text}")
        self.tts_engine.say(text)
        self.tts_engine.runAndWait()
        
    def record_audio(self, duration=5):
        """Record audio from microphone"""
        print(f"Recording for {duration} seconds...")
        recording = sd.rec(
            int(duration * self.sample_rate),
            samplerate=self.sample_rate,
            channels=1,
            dtype=np.float32
        )
        sd.wait()
        return recording.flatten()
        
    def transcribe_audio(self, audio_data):
        """Transcribe audio using Whisper"""
        # Save to temporary WAV file
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_file:
            tmp_filename = tmp_file.name
            write(tmp_filename, self.sample_rate, audio_data)
        
        try:
            result = self.model.transcribe(tmp_filename, language="en")
            return result["text"].strip()
        finally:
            os.unlink(tmp_filename)
    
    def process_command(self, text):
        """Process transcribed text and generate response"""
        if not text:
            return "I didn't catch that. Could you repeat?"
        
        print(f"User: {text}")
        response = self.intent_processor.process(text)
        return response
    
    def listen_and_respond(self):
        """Main interaction loop - listen, transcribe, process, respond"""
        try:
            audio = self.record_audio(duration=5)
            text = self.transcribe_audio(audio)
            
            if text:
                response = self.process_command(text)
                self.speak(response)
                return text, response
            else:
                self.speak("I didn't hear anything.")
                return None, None
                
        except Exception as e:
            error_msg = f"Error occurred: {str(e)}"
            print(error_msg)
            self.speak("Sorry, I encountered an error.")
            return None, None
    
    def run(self):
        """Run the voice assistant in interactive mode"""
        self.speak("Voice assistant initialized. Say something after the beep.")
        
        try:
            while True:
                print("\n" + "="*50)
                print("Press Enter to start recording (or Ctrl+C to exit)")
                input()
                
                self.listen_and_respond()
                
        except KeyboardInterrupt:
            print("\nShutting down...")
            self.speak("Goodbye!")

if __name__ == "__main__":
    assistant = VoiceAssistant(model_size="base")
    assistant.run()
