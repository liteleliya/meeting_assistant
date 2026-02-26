"""
Main Meeting Assistant Application
Orchestrates audio capture, transcription, LLM, and TTS components
"""

import logging
import sys
import signal
import time
import threading
from typing import Optional

import config
from audio_capture import AudioCapture
from transcription import TranscriptionEngine
from keyboard_listener import KeyboardListener
from llm_client import OllamaClient
from tts_handler import TTSHandler


class MeetingAssistant:
    """Main application orchestrator"""
    
    def __init__(self):
        """Initialize all components"""
        self.setup_logging()
        
        self.audio_capture: Optional[AudioCapture] = None
        self.transcription: Optional[TranscriptionEngine] = None
        self.keyboard_listener: Optional[KeyboardListener] = None
        self.llm_client: Optional[OllamaClient] = None
        self.tts_handler: Optional[TTSHandler] = None
        
        self.is_running = False
        self.is_processing = False  # Flag to prevent overlapping LLM calls
        
        logger.info("Meeting Assistant initialized")
    
    def setup_logging(self):
        """Configure logging"""
        global logger
        
        logging.basicConfig(
            level=getattr(logging, config.LOG_LEVEL),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(config.LOG_FILE),
                logging.StreamHandler(sys.stdout)
            ]
        )
        
        logger = logging.getLogger(__name__)
    
    def initialize_components(self):
        """Initialize all system components"""
        logger.info("Initializing components...")
        
        try:
            # Initialize transcription engine
            logger.info("Loading transcription engine...")
            self.transcription = TranscriptionEngine()
            self.transcription.initialize()
            
            # Initialize audio capture with transcription callback
            logger.info("Setting up audio capture...")
            self.audio_capture = AudioCapture(
                callback=lambda audio: self.transcription.add_audio(audio)
            )
            
            # List available audio devices
            self.audio_capture.list_devices()
            
            # Initialize LLM client
            logger.info("Connecting to Ollama...")
            self.llm_client = OllamaClient()
            
            if not self.llm_client.check_connection():
                logger.error("Failed to connect to Ollama. Is it running?")
                logger.error("Start Ollama with: ollama serve")
                return False
            
            # Check if model is available
            models = self.llm_client.list_models()
            logger.info(f"Available models: {models}")
            
            if config.OLLAMA_MODEL not in models:
                logger.warning(f"Model '{config.OLLAMA_MODEL}' not found. Pulling it...")
                logger.warning(f"Run: ollama pull {config.OLLAMA_MODEL}")
            
            # Initialize TTS handler
            logger.info("Setting up TTS handler...")
            self.tts_handler = TTSHandler()
            
            # Initialize keyboard listener
            logger.info("Setting up keyboard listener...")
            self.keyboard_listener = KeyboardListener(callback=self.on_trigger)
            
            logger.info("All components initialized successfully!")
            return True
            
        except Exception as e:
            logger.error(f"Failed to initialize components: {e}")
            return False
    
    def on_trigger(self):
        """Callback when trigger key is pressed"""
        if self.is_processing:
            logger.info("Already processing a request, ignoring trigger")
            return
        
        logger.info("Trigger activated! Processing request...")
        
        # Run in separate thread to not block keyboard listener
        thread = threading.Thread(target=self._process_trigger, daemon=True)
        thread.start()
    
    def _process_trigger(self):
        """Process LLM request in background thread"""
        self.is_processing = True
        
        try:
            # Get current transcription context
            context = self.transcription.get_context()
            
            if not context or len(context.strip()) < 10:
                logger.warning("Not enough context for LLM")
                self.tts_handler.speak("I haven't heard enough of the conversation yet.")
                return
            
            logger.info(f"Sending context to LLM ({len(context)} chars)")
            logger.debug(f"Context: {context[:200]}...")
            
            # Get LLM response
            response = self.llm_client.generate_from_context(context)
            
            if response:
                logger.info(f"LLM response received: {response[:100]}...")
                
                # Speak the response
                self.tts_handler.speak(response, blocking=True)
            else:
                logger.error("No response from LLM")
                self.tts_handler.speak("Sorry, I couldn't generate a response.")
                
        except Exception as e:
            logger.error(f"Error processing trigger: {e}")
        finally:
            self.is_processing = False
    
    def start(self, audio_device_index: Optional[int] = None):
        """
        Start the meeting assistant
        
        Args:
            audio_device_index: Specific audio device to use (None for default)
        """
        if self.is_running:
            logger.warning("Meeting Assistant already running")
            return
        
        try:
            logger.info("Starting Meeting Assistant...")
            
            # Start transcription engine
            self.transcription.start()
            
            # Start audio capture
            self.audio_capture.start(device_index=audio_device_index)
            
            # Start keyboard listener
            self.keyboard_listener.start()
            
            self.is_running = True
            
            logger.info("="*60)
            logger.info("Meeting Assistant is now running!")
            logger.info(f"Press {config.TRIGGER_KEY} to ask a question")
            logger.info("Press Ctrl+C to stop")
            logger.info("="*60)
            
        except Exception as e:
            logger.error(f"Failed to start Meeting Assistant: {e}")
            self.stop()
            raise
    
    def stop(self):
        """Stop the meeting assistant"""
        if not self.is_running:
            return
        
        logger.info("Stopping Meeting Assistant...")
        self.is_running = False
        
        # Stop all components
        if self.keyboard_listener:
            self.keyboard_listener.stop()
        
        if self.audio_capture:
            self.audio_capture.stop()
        
        if self.transcription:
            self.transcription.stop()
        
        logger.info("Meeting Assistant stopped")
    
    def cleanup(self):
        """Clean up all resources"""
        logger.info("Cleaning up resources...")
        
        if self.audio_capture:
            self.audio_capture.close()
        
        if self.transcription:
            self.transcription.close()
        
        if self.tts_handler:
            self.tts_handler.close()
        
        logger.info("Cleanup complete")
    
    def run(self, audio_device_index: Optional[int] = None):
        """
        Run the meeting assistant (blocking)
        
        Args:
            audio_device_index: Specific audio device to use
        """
        # Setup signal handlers for graceful shutdown
        def signal_handler(sig, frame):
            logger.info("\nShutdown signal received...")
            self.stop()
            self.cleanup()
            sys.exit(0)
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
        
        try:
            # Initialize
            if not self.initialize_components():
                logger.error("Failed to initialize. Exiting.")
                return
            
            # Start
            self.start(audio_device_index=audio_device_index)
            
            # Keep running
            while self.is_running:
                time.sleep(1)
                
        except KeyboardInterrupt:
            logger.info("\nKeyboard interrupt received")
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
        finally:
            self.stop()
            self.cleanup()


def main():
    """Main entry point"""
    print("""
    ╔════════════════════════════════════════════════════════════╗
    ║          Real-Time Meeting Assistant v1.0                  ║
    ╚════════════════════════════════════════════════════════════╝
    """)
    
    # Optional: Allow device selection via command line
    device_index = None
    if len(sys.argv) > 1:
        try:
            device_index = int(sys.argv[1])
            print(f"Using audio device index: {device_index}")
        except ValueError:
            print("Invalid device index. Using default device.")
    
    # Create and run assistant
    assistant = MeetingAssistant()
    assistant.run(audio_device_index=device_index)


if __name__ == "__main__":
    main()
