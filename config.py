"""
Configuration settings for the Meeting Assistant
"""

# Audio Settings
SAMPLE_RATE = 16000  # Hz - Required by Faster-Whisper
CHUNK_SIZE = 1024  # Audio buffer size
CHANNELS = 1  # Mono for transcription
FORMAT = 'int16'  # Audio format

# Transcription Settings
WHISPER_MODEL = "base"  # Options: tiny, base, small, medium, large
WHISPER_DEVICE = "cpu"  # Options: cpu, cuda
WHISPER_COMPUTE_TYPE = "int8"  # Options: int8, float16, float32
BUFFER_DURATION = 300  # seconds (5 minutes)

# Keyboard Trigger
TRIGGER_KEY = "cmd+shift+a"  # Trigger combination (changed from ctrl+space to avoid conflicts)

# LLM Settings
OLLAMA_MODEL = "llama3.2:3b"
OLLAMA_BASE_URL = "http://localhost:11434"
LLM_TIMEOUT = 30  # seconds

# System Prompt
SYSTEM_PROMPT = """You are a helpful meeting assistant. Based on the transcribed conversation provided, 
identify the most recent question and provide a concise, clear, verbal-friendly answer. 
Keep your response brief and natural, as it will be spoken aloud. 
If no clear question is detected, summarize the most recent topic discussed."""

# TTS Settings
TTS_ENGINE = "edge"  # Options: gtts, pyttsx3, edge
TTS_VOICE = "en-US-AriaNeural"  # For Edge-TTS
TTS_RATE = 150  # Words per minute for pyttsx3

# Audio Output Settings
OUTPUT_SAMPLE_RATE = 44100  # Hz
OUTPUT_CHANNELS = 2  # Stereo
TTS_CHANNEL = "left"  # Options: left, right, both

# Logging
LOG_LEVEL = "INFO"  # Options: DEBUG, INFO, WARNING, ERROR
LOG_FILE = "meeting_assistant.log"
