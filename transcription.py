"""
Transcription module using Faster-Whisper
Handles real-time speech-to-text with rolling context buffer
"""

import threading
import logging
import time
import numpy as np
from collections import deque
from datetime import datetime, timedelta
from typing import Optional, List, Dict
from faster_whisper import WhisperModel

import config

logger = logging.getLogger(__name__)


class TranscriptionBuffer:
    """Manages rolling context window of transcribed text"""
    
    def __init__(self, buffer_duration: int = config.BUFFER_DURATION):
        """
        Initialize buffer
        
        Args:
            buffer_duration: Duration in seconds to keep in buffer
        """
        self.buffer_duration = buffer_duration
        self.entries: deque = deque()
        self._lock = threading.Lock()
        
    def add(self, text: str, timestamp: Optional[datetime] = None):
        """Add transcribed text to buffer"""
        if not text.strip():
            return
            
        if timestamp is None:
            timestamp = datetime.now()
        
        with self._lock:
            self.entries.append({
                'text': text,
                'timestamp': timestamp
            })
            self._cleanup_old_entries()
    
    def _cleanup_old_entries(self):
        """Remove entries older than buffer duration"""
        cutoff_time = datetime.now() - timedelta(seconds=self.buffer_duration)
        
        while self.entries and self.entries[0]['timestamp'] < cutoff_time:
            self.entries.popleft()
    
    def get_context(self) -> str:
        """Get all text in current buffer as single string"""
        with self._lock:
            self._cleanup_old_entries()
            return ' '.join([entry['text'] for entry in self.entries])
    
    def get_entries(self) -> List[Dict]:
        """Get all entries with timestamps"""
        with self._lock:
            self._cleanup_old_entries()
            return list(self.entries)
    
    def clear(self):
        """Clear all entries"""
        with self._lock:
            self.entries.clear()


class TranscriptionEngine:
    """Real-time transcription using Faster-Whisper"""
    
    def __init__(self):
        """Initialize Whisper model and buffer"""
        self.model: Optional[WhisperModel] = None
        self.buffer = TranscriptionBuffer()
        self.is_running = False
        self._thread: Optional[threading.Thread] = None
        self._audio_buffer = []
        self._audio_buffer_lock = threading.Lock()
        
        # For real-time processing
        self.min_audio_length = 2.0  # seconds - minimum audio before transcription
        self.max_audio_length = 30.0  # seconds - maximum audio before forced transcription
        
    def initialize(self):
        """Load Whisper model"""
        try:
            logger.info(f"Loading Whisper model: {config.WHISPER_MODEL}")
            self.model = WhisperModel(
                config.WHISPER_MODEL,
                device=config.WHISPER_DEVICE,
                compute_type=config.WHISPER_COMPUTE_TYPE
            )
            logger.info("Whisper model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load Whisper model: {e}")
            raise
    
    def add_audio(self, audio_data: np.ndarray):
        """
        Add audio data for transcription
        
        Args:
            audio_data: Audio chunk as numpy array (int16)
        """
        with self._audio_buffer_lock:
            self._audio_buffer.append(audio_data)
    
    def start(self):
        """Start transcription processing thread"""
        if self.is_running:
            logger.warning("Transcription already running")
            return
        
        if self.model is None:
            self.initialize()
        
        self.is_running = True
        self._thread = threading.Thread(target=self._transcription_loop, daemon=True)
        self._thread.start()
        logger.info("Transcription engine started")
    
    def _transcription_loop(self):
        """Main loop for processing audio and transcribing"""
        last_transcription_time = time.time()
        
        while self.is_running:
            try:
                # Check if we have enough audio to transcribe
                with self._audio_buffer_lock:
                    if not self._audio_buffer:
                        time.sleep(0.1)
                        continue
                    
                    # Calculate current buffer length
                    total_samples = sum(len(chunk) for chunk in self._audio_buffer)
                    audio_length = total_samples / config.SAMPLE_RATE
                    
                    # Decide if we should transcribe now
                    should_transcribe = (
                        audio_length >= self.min_audio_length and
                        (audio_length >= self.max_audio_length or
                         time.time() - last_transcription_time >= self.max_audio_length)
                    )
                    
                    if not should_transcribe:
                        time.sleep(0.1)
                        continue
                    
                    # Get audio buffer and clear it
                    audio_chunks = self._audio_buffer.copy()
                    self._audio_buffer.clear()
                
                # Concatenate audio chunks
                audio_data = np.concatenate(audio_chunks)
                
                # Convert to float32 for Whisper (range -1.0 to 1.0)
                audio_float = audio_data.astype(np.float32) / 32768.0
                
                # Transcribe
                text = self._transcribe(audio_float)
                
                if text:
                    logger.debug(f"Transcribed: {text}")
                    self.buffer.add(text)
                
                last_transcription_time = time.time()
                
            except Exception as e:
                logger.error(f"Error in transcription loop: {e}")
                time.sleep(1.0)
    
    def _transcribe(self, audio: np.ndarray) -> str:
        """
        Transcribe audio using Whisper
        
        Args:
            audio: Audio data as float32 numpy array
            
        Returns:
            Transcribed text
        """
        try:
            segments, info = self.model.transcribe(
                audio,
                language="en",
                vad_filter=True,  # Voice activity detection
                vad_parameters=dict(min_silence_duration_ms=500)
            )
            
            # Combine all segments
            text_parts = [segment.text.strip() for segment in segments]
            text = ' '.join(text_parts)
            
            return text
            
        except Exception as e:
            logger.error(f"Transcription error: {e}")
            return ""
    
    def get_context(self) -> str:
        """Get current transcription buffer context"""
        return self.buffer.get_context()
    
    def stop(self):
        """Stop transcription engine"""
        self.is_running = False
        if self._thread:
            self._thread.join(timeout=2.0)
        logger.info("Transcription engine stopped")
    
    def close(self):
        """Clean up resources"""
        self.stop()
        self.buffer.clear()
