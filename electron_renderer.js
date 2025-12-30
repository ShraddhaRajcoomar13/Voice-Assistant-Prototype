/**
 * Electron Renderer Process
 * Handles UI interactions and API communication
 */

const API_URL = 'http://localhost:5000';

let mediaRecorder;
let audioChunks = [];
let isRecording = false;
let audioContext;

// DOM Elements
const recordBtn = document.getElementById('recordBtn');
const statusText = document.getElementById('status');
const transcriptionText = document.getElementById('transcription');
const responseText = document.getElementById('response');
const chatHistory = document.getElementById('chatHistory');

// Initialize audio context
function initAudio() {
  audioContext = new (window.AudioContext || window.webkitAudioContext)();
}

// Add message to chat history
function addMessage(text, isUser = true) {
  const messageDiv = document.createElement('div');
  messageDiv.className = `message ${isUser ? 'user-message' : 'assistant-message'}`;
  
  const label = document.createElement('div');
  label.className = 'message-label';
  label.textContent = isUser ? 'You' : 'Assistant';
  
  const content = document.createElement('div');
  content.className = 'message-content';
  content.textContent = text;
  
  messageDiv.appendChild(label);
  messageDiv.appendChild(content);
  chatHistory.appendChild(messageDiv);
  
  // Scroll to bottom
  chatHistory.scrollTop = chatHistory.scrollHeight;
}

// Update status message
function updateStatus(message, type = 'info') {
  statusText.textContent = message;
  statusText.className = `status-${type}`;
}

// Start recording
async function startRecording() {
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    
    mediaRecorder = new MediaRecorder(stream);
    audioChunks = [];
    
    mediaRecorder.addEventListener('dataavailable', event => {
      audioChunks.push(event.data);
    });
    
    mediaRecorder.addEventListener('stop', async () => {
      const audioBlob = new Blob(audioChunks, { type: 'audio/wav' });
      await processAudio(audioBlob);
      
      // Stop all tracks
      stream.getTracks().forEach(track => track.stop());
    });
    
    mediaRecorder.start();
    isRecording = true;
    
    recordBtn.textContent = '⏹️ Stop Recording';
    recordBtn.classList.add('recording');
    updateStatus('Recording... Speak now', 'recording');
    
  } catch (error) {
    console.error('Error starting recording:', error);
    updateStatus('Error accessing microphone', 'error');
  }
}

// Stop recording
function stopRecording() {
  if (mediaRecorder && isRecording) {
    mediaRecorder.stop();
    isRecording = false;
    
    recordBtn.textContent = '🎤 Start Recording';
    recordBtn.classList.remove('recording');
    updateStatus('Processing audio...', 'processing');
  }
}

// Process audio and send to backend
async function processAudio(audioBlob) {
  try {
    // Convert blob to array buffer
    const arrayBuffer = await audioBlob.arrayBuffer();
    
    // Decode audio data
    if (!audioContext) {
      initAudio();
    }
    
    const audioBuffer = await audioContext.decodeAudioData(arrayBuffer);
    
    // Get audio data as Float32Array
    const audioData = audioBuffer.getChannelData(0);
    
    // Convert to base64
    const base64Audio = btoa(
      String.fromCharCode(...new Uint8Array(audioData.buffer))
    );
    
    // Send to backend
    const response = await fetch(`${API_URL}/full-interaction`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        audio: base64Audio,
        sample_rate: audioBuffer.sampleRate
      })
    });
    
    const data = await response.json();
    
    if (data.success) {
      transcriptionText.textContent = data.transcription;
      responseText.textContent = data.response;
      
      // Add to chat history
      addMessage(data.transcription, true);
      addMessage(data.response, false);
      
      updateStatus('Ready to record', 'success');
      
      // Speak the response
      speakText(data.response);
    } else {
      updateStatus(`Error: ${data.error}`, 'error');
    }
    
  } catch (error) {
    console.error('Error processing audio:', error);
    updateStatus('Error processing audio', 'error');
  }
}

// Text-to-speech using Web Speech API
function speakText(text) {
  if ('speechSynthesis' in window) {
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.rate = 0.9;
    utterance.pitch = 1;
    utterance.volume = 1;
    
    window.speechSynthesis.speak(utterance);
  }
}

// Event listeners
recordBtn.addEventListener('click', () => {
  if (isRecording) {
    stopRecording();
  } else {
    startRecording();
  }
});

// Check server health on load
async function checkServerHealth() {
  try {
    const response = await fetch(`${API_URL}/health`);
    const data = await response.json();
    
    if (data.status === 'healthy') {
      updateStatus('Ready to record', 'success');
    }
  } catch (error) {
    updateStatus('Waiting for server...', 'error');
    // Retry after 2 seconds
    setTimeout(checkServerHealth, 2000);
  }
}

// Initialize
window.addEventListener('DOMContentLoaded', () => {
  updateStatus('Initializing...', 'info');
  checkServerHealth();
  addMessage('Hello! I\'m your voice assistant. Click the microphone to start talking.', false);
});

// Keyboard shortcut (Space bar to record)
document.addEventListener('keydown', (e) => {
  if (e.code === 'Space' && !isRecording && e.target === document.body) {
    e.preventDefault();
    startRecording();
  }
});

document.addEventListener('keyup', (e) => {
  if (e.code === 'Space' && isRecording) {
    e.preventDefault();
    stopRecording();
  }
});
