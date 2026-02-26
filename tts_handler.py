"""
Text-to-Speech handler with stereo audio routing
Converts LLM response to speech and maps to specific audio channel
"""

import logging
import io
import numpy as np
import pyaudio
import tempfile
import os
from typing import Optional
from pydub import AudioSegment
from pydub.playback import play
import threading

import config

logger = logging.getLogger(__name__)


class TTSHandler:
    """Handles text-to-speech conversion and audio routing"""
    
    def __init__(self, engine: str = config.TTS_ENGINE):
        """
        Initialize TTS handler
        
        Args:
            engine: TTS engine to use (gtts, pyttsx3, edge)
        """
        self.engine = engine
        self.audio_player = pyaudio.PyAudio()
        self._current_stream: Optional[pyaudio.Stream] = None
        self._playback_lock = threading.Lock()
        
        # Initialize TTS engine
        if engine == "pyttsx3":
            import pyttsx3
            self.tts_engine = pyttsx3.init()
            self.tts_engine.setProperty('rate', config.TTS_RATE)
        
        logger.info(f"TTS Handler initialized with engine: {engine}")
    
    def _generate_tts_audio(self, text: str) -> Optional[AudioSegment]:
        """
        Generate TTS audio using selected engine
        
        Args:
            text: Text to convert to speech
            
        Returns:
            AudioSegment or None on error
        """
        try:
            if self.engine == "gtts":
                return self._gtts_generate(text)
            elif self.engine == "pyttsx3":
                return self._pyttsx3_generate(text)
            elif self.engine == "edge":
                return self._edge_tts_generate(text)
            else:
                logger.error(f"Unknown TTS engine: {self.engine}")
                return None
        except Exception as e:
            logger.error(f"TTS generation failed: {e}")
            return None
    
    def _gtts_generate(self, text: str) -> AudioSegment:
        """Generate audio using gTTS"""
        from gtts import gTTS
        
        tts = gTTS(text=text, lang='en', slow=False)
        
        # Save to temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as fp:
            temp_file = fp.name
            tts.save(temp_file)
        
        # Load with pydub
        audio = AudioSegment.from_mp3(temp_file)
        
        # Clean up temp file
        os.unlink(temp_file)
        
        return audio
    
    def _pyttsx3_generate(self, text: str) -> AudioSegment:
        """Generate audio using pyttsx3"""
        # Save to temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as fp:
            temp_file = fp.name
        
        self.tts_engine.save_to_file(text, temp_file)
        self.tts_engine.runAndWait()
        
        # Load with pydub
        audio = AudioSegment.from_wav(temp_file)
        
        # Clean up temp file
        os.unlink(temp_file)
        
        return audio
    
    def _edge_tts_generate(self, text: str) -> AudioSegment:
        """Generate audio using Edge-TTS (async)"""
        import asyncio
        import edge_tts
        
        async def _generate():
            communicate = edge_tts.Communicate(text, config.TTS_VOICE)
            
            # Save to temporary file
            with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as fp:
                temp_file = fp.name
            
            await communicate.save(temp_file)
            return temp_file
        
        # Run async function
        temp_file = asyncio.run(_generate())
        
        # Load with pydub
        audio = AudioSegment.from_mp3(temp_file)
        
        # Clean up temp file
        os.unlink(temp_file)
        
        return audio
    
    def _create_stereo_audio(
        self,
        audio: AudioSegment,
        channel: str = config.TTS_CHANNEL
    ) -> AudioSegment:
        """
        Create stereo audio with TTS mapped to specific channel
        
        Args:
            audio: Mono audio segment
            channel: Target channel ('left', 'right', or 'both')
            
        Returns:
            Stereo AudioSegment
        """
        # Convert to mono if not already
        if audio.channels > 1:
            audio = audio.set_channels(1)
        
        # Create silent channel
        silent = AudioSegment.silent(duration=len(audio), frame_rate=audio.frame_rate)
        
        # Create stereo based on channel selection
        if channel == "left":
            # TTS on left, silence on right
            stereo = AudioSegment.from_mono_audiosegments(audio, silent)
        elif channel == "right":
            # Silence on left, TTS on right
            stereo = AudioSegment.from_mono_audiosegments(silent, audio)
        else:  # both
            # TTS on both channels
            stereo = AudioSegment.from_mono_audiosegments(audio, audio)
        
        # Set to standard output sample rate
        stereo = stereo.set_frame_rate(config.OUTPUT_SAMPLE_RATE)
        
        return stereo
    
    def _play_audio_pyaudio(self, audio: AudioSegment):
        """
        Play audio using PyAudio
        
        Args:
            audio: AudioSegment to play
        """
        # Export to raw audio data
        raw_data = audio.raw_data
        
        # Open stream
        stream = self.audio_player.open(
            format=self.audio_player.get_format_from_width(audio.sample_width),
            channels=audio.channels,
            rate=audio.frame_rate,
            output=True
        )
        
        # Play audio
        chunk_size = 1024
        for i in range(0, len(raw_data), chunk_size):
            chunk = raw_data[i:i + chunk_size]
            stream.write(chunk)
        
        # Close stream
        stream.stop_stream()
        stream.close()
    
    def speak(self, text: str, blocking: bool = True) -> bool:
        """
        Convert text to speech and play it
        
        Args:
            text: Text to speak
            blocking: If True, wait for playback to complete
            
        Returns:
            True if successful, False otherwise
        """
        if not text or not text.strip():
            logger.warning("Empty text provided for TTS")
            return False
        
        logger.info(f"Speaking: {text[:50]}...")
        
        def _speak_thread():
            try:
                with self._playback_lock:
                    # Generate TTS audio
                    audio = self._generate_tts_audio(text)
                    
                    if audio is None:
                        logger.error("Failed to generate TTS audio")
                        return False
                    
                    # Create stereo audio with channel routing
                    stereo_audio = self._create_stereo_audio(audio)
                    
                    # Play audio
                    self._play_audio_pyaudio(stereo_audio)
                    
                    logger.info("TTS playback completed")
                    return True
                    
            except Exception as e:
                logger.error(f"Error during TTS playback: {e}")
                return False
        
        if blocking:
            return _speak_thread()
        else:
            thread = threading.Thread(target=_speak_thread, daemon=True)
            thread.start()
            return True
    
    def stop(self):
        """Stop current playback"""
        if self._current_stream:
            self._current_stream.stop_stream()
            self._current_stream.close()
            self._current_stream = None
    
    def close(self):
        """Clean up resources"""
        self.stop()
        self.audio_player.terminate()
        
        if self.engine == "pyttsx3" and hasattr(self, 'tts_engine'):
            self.tts_engine.stop()
        
        logger.info("TTS Handler closed")
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
