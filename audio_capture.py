"""
Audio capture module using PyAudio
Handles real-time audio recording from microphone/system
"""

import pyaudio
import numpy as np
import threading
import queue
import logging
from typing import Optional, Callable

import config

logger = logging.getLogger(__name__)


class AudioCapture:
    """Captures audio from microphone/system in real-time"""
    
    def __init__(self, callback: Optional[Callable] = None):
        """
        Initialize audio capture
        
        Args:
            callback: Function to call with audio data (numpy array)
        """
        self.callback = callback
        self.audio = pyaudio.PyAudio()
        self.stream: Optional[pyaudio.Stream] = None
        self.is_recording = False
        self.audio_queue = queue.Queue()
        self._thread: Optional[threading.Thread] = None
        
    def list_devices(self):
        """List all available audio devices"""
        logger.info("Available audio devices:")
        for i in range(self.audio.get_device_count()):
            info = self.audio.get_device_info_by_index(i)
            logger.info(f"  [{i}] {info['name']} - Input channels: {info['maxInputChannels']}")
        
    def start(self, device_index: Optional[int] = None):
        """
        Start audio capture
        
        Args:
            device_index: Specific device index to use (None for default)
        """
        if self.is_recording:
            logger.warning("Audio capture already running")
            return
            
        try:
            # Open audio stream
            self.stream = self.audio.open(
                format=pyaudio.paInt16,
                channels=config.CHANNELS,
                rate=config.SAMPLE_RATE,
                input=True,
                input_device_index=device_index,
                frames_per_buffer=config.CHUNK_SIZE,
                stream_callback=self._audio_callback
            )
            
            self.is_recording = True
            self.stream.start_stream()
            logger.info(f"Audio capture started (device: {device_index or 'default'})")
            
        except Exception as e:
            logger.error(f"Failed to start audio capture: {e}")
            raise
    
    def _audio_callback(self, in_data, frame_count, time_info, status):
        """PyAudio callback for incoming audio data"""
        if status:
            logger.warning(f"Audio callback status: {status}")
        
        # Convert bytes to numpy array
        audio_data = np.frombuffer(in_data, dtype=np.int16)
        
        # Put in queue for processing
        self.audio_queue.put(audio_data)
        
        # Call custom callback if provided
        if self.callback:
            try:
                self.callback(audio_data)
            except Exception as e:
                logger.error(f"Error in audio callback: {e}")
        
        return (in_data, pyaudio.paContinue)
    
    def get_audio_chunk(self, timeout: float = 1.0) -> Optional[np.ndarray]:
        """
        Get next audio chunk from queue
        
        Args:
            timeout: Maximum time to wait for data
            
        Returns:
            Audio data as numpy array or None if timeout
        """
        try:
            return self.audio_queue.get(timeout=timeout)
        except queue.Empty:
            return None
    
    def stop(self):
        """Stop audio capture"""
        if not self.is_recording:
            return
            
        self.is_recording = False
        
        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
            self.stream = None
            
        logger.info("Audio capture stopped")
    
    def close(self):
        """Clean up resources"""
        self.stop()
        self.audio.terminate()
        logger.info("Audio capture closed")
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
