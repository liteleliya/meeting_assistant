# Real-Time Meeting Assistant

A Python-based real-time meeting assistant that transcribes conversations, detects questions via a keyboard trigger, and provides AI-generated verbal responses using a local LLM.

## Features

- **Real-time Audio Transcription**: Captures and transcribes audio using Faster-Whisper with low latency
- **Rolling Context Buffer**: Maintains last 5 minutes of transcribed conversation
- **Global Keyboard Trigger**: Press `Ctrl+Space` to activate the assistant
- **Local LLM Integration**: Uses Ollama with llama3 for intelligent responses
- **Stereo Audio Routing**: TTS output mapped to LEFT channel, keeping meeting audio on RIGHT channel
- **Modular Architecture**: Clean separation of concerns for maintainability
- **Async Processing**: Non-blocking transcription, LLM processing, and audio playback

## Architecture

```
meeting_assistant/
├── main.py                  # Main orchestrator
├── config.py               # Configuration settings
├── audio_capture.py        # PyAudio recording
├── transcription.py        # Faster-Whisper integration
├── keyboard_listener.py    # Global keyboard shortcuts
├── llm_client.py          # Ollama API client
├── tts_handler.py         # TTS with stereo routing
└── requirements.txt       # Python dependencies
```

## Prerequisites

### 1. System Dependencies

**macOS:**
```bash
brew install portaudio ffmpeg
```

**Linux (Debian/Ubuntu):**
```bash
sudo apt-get install portaudio19-dev python3-dev ffmpeg
```

**Windows:**
- Install PyAudio from: https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio
- Install ffmpeg: https://ffmpeg.org/download.html

### 2. Ollama Setup

Install Ollama:
```bash
# macOS/Linux
curl -fsSL https://ollama.com/install.sh | sh

# Or visit: https://ollama.com/download
```

Start Ollama and pull the llama3 model:
```bash
ollama serve
ollama pull llama3
```

## Installation

1. Clone or navigate to the project directory:
```bash
cd meeting_assistant
```

2. Create a virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install Python dependencies:
```bash
pip install -r requirements.txt
```

## Configuration

Edit `config.py` to customize settings:

```python
# Audio Settings
SAMPLE_RATE = 16000
BUFFER_DURATION = 300  # 5 minutes

# Whisper Model (tiny, base, small, medium, large)
WHISPER_MODEL = "base"

# Keyboard Trigger
TRIGGER_KEY = "ctrl+space"

# Ollama Settings
OLLAMA_MODEL = "llama3"
OLLAMA_BASE_URL = "http://localhost:11434"

# TTS Engine (gtts, pyttsx3, edge)
TTS_ENGINE = "edge"
TTS_CHANNEL = "left"  # left, right, or both
```

## Usage

### Basic Usage

1. Make sure Ollama is running:
```bash
ollama serve
```

2. Run the assistant:
```bash
python main.py
```

3. The assistant will:
   - Start capturing audio from your microphone
   - Transcribe speech in real-time
   - Wait for you to press `Ctrl+Space`
   - Send the conversation context to the LLM
   - Speak the response through your LEFT audio channel

### Select Specific Audio Device

List available devices:
```bash
python main.py
# Check the log output for device list
```

Use a specific device:
```bash
python main.py <device_index>
# Example: python main.py 0
```

### Stop the Assistant

Press `Ctrl+C` to gracefully shutdown.

## How It Works

1. **Audio Capture**: PyAudio continuously captures audio from your microphone
2. **Transcription**: Audio chunks are sent to Faster-Whisper for real-time transcription
3. **Buffer Management**: Transcribed text is stored in a rolling 5-minute buffer
4. **Trigger Detection**: pynput monitors for the `Ctrl+Space` keyboard combination
5. **LLM Processing**: When triggered, the buffer content is sent to Ollama
6. **Response Generation**: Ollama analyzes the conversation and generates a response
7. **TTS Output**: The response is converted to speech and played on the LEFT audio channel

## Stereo Audio Routing

The TTS output is specifically mapped to the **LEFT channel** only:
- **LEFT**: AI assistant voice
- **RIGHT**: Meeting/system audio (or silence)

This allows you to:
- Monitor both the meeting and assistant simultaneously
- Use audio mixers to route each channel separately
- Keep the assistant's voice isolated for recording/streaming

## Troubleshooting

### "Failed to connect to Ollama"
- Ensure Ollama is running: `ollama serve`
- Check the URL in `config.py` matches your Ollama instance

### "Model 'llama3' not found"
```bash
ollama pull llama3
```

### Audio Device Issues
- Run with sudo/administrator if permission denied
- List devices and try a specific device index
- Check system audio settings

### Import Errors
```bash
pip install --upgrade -r requirements.txt
```

### Permission Denied (Keyboard Listener)
- On macOS: Grant Terminal/IDE accessibility permissions in System Preferences → Security & Privacy → Privacy → Accessibility

### Poor Transcription Quality
- Use a better Whisper model: `WHISPER_MODEL = "small"` or `"medium"`
- Ensure good microphone positioning
- Reduce background noise

## Advanced Configuration

### Use GPU for Faster Transcription
In `config.py`:
```python
WHISPER_DEVICE = "cuda"
WHISPER_COMPUTE_TYPE = "float16"
```

### Adjust Buffer Duration
```python
BUFFER_DURATION = 600  # 10 minutes
```

### Change Trigger Key
```python
TRIGGER_KEY = "ctrl+shift+a"
```

### Use Different TTS Engine
```python
# For offline TTS (fastest)
TTS_ENGINE = "pyttsx3"

# For better quality (requires internet)
TTS_ENGINE = "gtts"

# For best quality (requires internet)
TTS_ENGINE = "edge"
```

## Performance Tips

- Use `WHISPER_MODEL = "tiny"` for faster, lower-quality transcription
- Use `WHISPER_MODEL = "medium"` for better accuracy (requires more CPU/GPU)
- Enable GPU if available (`WHISPER_DEVICE = "cuda"`)
- Adjust `min_audio_length` in transcription.py for faster/slower response

## Logging

Logs are saved to `meeting_assistant.log` and printed to console.

Adjust log level in `config.py`:
```python
LOG_LEVEL = "DEBUG"  # DEBUG, INFO, WARNING, ERROR
```

## Known Limitations

- Requires Ollama to be running locally
- Transcription quality depends on audio input quality
- LLM response time depends on hardware and model size
- Keyboard trigger might require accessibility permissions

## Contributing

Feel free to submit issues or pull requests to improve the assistant!

## License

MIT License - feel free to use and modify as needed.

## Acknowledgments

- Faster-Whisper for efficient speech recognition
- Ollama for local LLM hosting
- PyAudio for audio capture
- pynput for keyboard monitoring
