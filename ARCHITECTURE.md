# Project Structure & Module Overview

## File Structure

```
meeting_assistant/
│
├── main.py                    # Main application orchestrator
├── config.py                  # Configuration settings
│
├── audio_capture.py           # PyAudio recording module
├── transcription.py           # Faster-Whisper transcription engine
├── keyboard_listener.py       # pynput global keyboard shortcuts
├── llm_client.py             # Ollama API client
├── tts_handler.py            # TTS with stereo audio routing
│
├── requirements.txt          # Python dependencies
├── setup.sh                  # Automated setup script
├── test_components.py        # Component testing script
│
├── README.md                 # Full documentation
├── QUICKSTART.md            # Quick start guide
└── .gitignore               # Git ignore rules
```

## Module Descriptions

### 1. `config.py`
**Purpose**: Central configuration file for all settings

**Key Settings**:
- Audio: Sample rate, chunk size, channels
- Whisper: Model size, device (CPU/GPU)
- Keyboard: Trigger key combination
- LLM: Ollama model, URL, timeout
- TTS: Engine choice, voice, channel routing
- Logging: Level, file location

**Customization**: Edit this file to change behavior without modifying code.

---

### 2. `audio_capture.py`
**Purpose**: Real-time audio recording using PyAudio

**Key Classes**:
- `AudioCapture`: Manages audio stream from microphone/system

**Key Methods**:
- `start()`: Begin audio capture
- `stop()`: Stop capture
- `list_devices()`: Show available audio devices
- `get_audio_chunk()`: Retrieve recorded audio

**Callbacks**: Sends audio data to transcription engine in real-time.

---

### 3. `transcription.py`
**Purpose**: Speech-to-text using Faster-Whisper with rolling buffer

**Key Classes**:
- `TranscriptionBuffer`: Manages 5-minute rolling context window
- `TranscriptionEngine`: Handles Whisper model and transcription

**Key Features**:
- Automatic audio accumulation (2-30 seconds before transcription)
- Voice Activity Detection (VAD) to filter silence
- Thread-safe buffer management
- Timestamp tracking for context expiry

**Key Methods**:
- `add_audio()`: Add audio chunk for transcription
- `get_context()`: Retrieve current buffer contents
- `start()/stop()`: Control transcription loop

---

### 4. `keyboard_listener.py`
**Purpose**: Global keyboard monitoring using pynput

**Key Classes**:
- `KeyboardListener`: Detects trigger key combinations

**Key Features**:
- Global hotkey detection (works across all applications)
- Modifier key support (Ctrl, Alt, Shift, Cmd)
- Thread-safe callback execution

**Key Methods**:
- `start()`: Begin listening for keyboard events
- `_parse_trigger_keys()`: Parse key combination strings
- `_is_trigger_active()`: Check if trigger is pressed

**Configuration**: Change `TRIGGER_KEY` in config.py

---

### 5. `llm_client.py`
**Purpose**: Communication with local Ollama instance

**Key Classes**:
- `OllamaClient`: Manages LLM API requests

**Key Features**:
- Connection health checking
- Model listing
- Timeout handling
- Streaming support (for future use)

**Key Methods**:
- `check_connection()`: Verify Ollama is running
- `generate()`: Send prompt to LLM
- `generate_from_context()`: Wrapper for transcription context

**API Endpoint**: `http://localhost:11434/api/generate`

---

### 6. `tts_handler.py`
**Purpose**: Text-to-speech with stereo channel routing

**Key Classes**:
- `TTSHandler`: Converts text to speech and manages playback

**Key Features**:
- Multiple TTS engine support (gTTS, pyttsx3, Edge-TTS)
- **Stereo audio routing** - maps TTS to specific channel
- PyDub for audio manipulation
- Thread-safe playback

**Key Methods**:
- `speak()`: Convert text to speech and play
- `_generate_tts_audio()`: Generate audio with selected engine
- `_create_stereo_audio()`: Map mono audio to stereo channels
- `_play_audio_pyaudio()`: Play audio through PyAudio

**Stereo Routing**:
```
LEFT channel:  TTS audio
RIGHT channel: Silence (meeting audio remains separate)
```

---

### 7. `main.py`
**Purpose**: Application orchestrator - brings everything together

**Key Classes**:
- `MeetingAssistant`: Main application controller

**Key Features**:
- Component initialization and lifecycle management
- Async processing with threading
- Graceful shutdown handling
- Error recovery

**Workflow**:
1. Initialize all components
2. Start audio capture → transcription pipeline
3. Start keyboard listener
4. On trigger: fetch context → send to LLM → speak response
5. Continue until interrupted

**Key Methods**:
- `initialize_components()`: Setup all modules
- `start()`: Begin all services
- `on_trigger()`: Handle keyboard trigger
- `_process_trigger()`: Background LLM processing
- `stop()`: Graceful shutdown

---

### 8. `test_components.py`
**Purpose**: Individual component testing

**Key Functions**:
- `test_audio_capture()`: Verify audio recording
- `test_transcription()`: Check Whisper model loading
- `test_keyboard_listener()`: Test trigger detection
- `test_ollama()`: Verify LLM connection
- `test_tts()`: Test text-to-speech engines

**Usage**:
```bash
# Test all components
python test_components.py

# Test specific component
python test_components.py ollama
```

---

## Data Flow

```
┌─────────────────┐
│  Microphone     │
└────────┬────────┘
         │ Audio Stream
         ▼
┌─────────────────┐
│ AudioCapture    │
│ (PyAudio)       │
└────────┬────────┘
         │ Raw Audio Chunks
         ▼
┌─────────────────┐
│ Transcription   │
│ (Whisper)       │
└────────┬────────┘
         │ Text
         ▼
┌─────────────────┐
│ Rolling Buffer  │
│ (5 min context) │
└────────┬────────┘
         │
         │ Trigger Event (Ctrl+Space)
         ▼
┌─────────────────┐
│ LLM Client      │
│ (Ollama)        │
└────────┬────────┘
         │ Response Text
         ▼
┌─────────────────┐
│ TTS Handler     │
│ (Stereo Audio)  │
└────────┬────────┘
         │ Audio (LEFT channel)
         ▼
┌─────────────────┐
│  Speakers       │
└─────────────────┘
```

## Threading Model

The application uses multiple threads for non-blocking operation:

1. **Main Thread**: Application lifecycle, keyboard listener 2. **Audio Capture Thread**: PyAudio callback thread (automatic)
3. **Transcription Thread**: Processes audio queue, runs Whisper
4. **LLM Processing Thread**: Spawned on trigger, handles LLM request
5. **TTS Playback Thread**: Optional async playback

**Thread Safety**:
- Audio queue: `queue.Queue`
- Buffer: `threading.Lock`
- Playback: `threading.Lock`

## Configuration Flow

```
config.py
   │
   ├─→ audio_capture.py (SAMPLE_RATE, CHANNELS, CHUNK_SIZE)
   ├─→ transcription.py (WHISPER_MODEL, BUFFER_DURATION)
   ├─→ keyboard_listener.py (TRIGGER_KEY)
   ├─→ llm_client.py (OLLAMA_MODEL, BASE_URL, SYSTEM_PROMPT)
   └─→ tts_handler.py (TTS_ENGINE, TTS_CHANNEL, TTS_VOICE)
```

## Error Handling

Each module includes:
- Try-catch blocks for graceful failure
- Logging of errors
- Connection retry logic (where applicable)
- Resource cleanup in `__exit__` methods

## Extension Points

### Add New TTS Engine
Edit [`tts_handler.py`](tts_handler.py):
```python
def _my_engine_generate(self, text: str) -> AudioSegment:
    # Your implementation
    pass
```

### Change Transcription Model
Edit [`config.py`](config.py):
```python
WHISPER_MODEL = "large-v3"  # or custom model path
```

### Add Custom LLM Prompt
Edit [`config.py`](config.py):
```python
SYSTEM_PROMPT = """Your custom prompt here"""
```

### Modify Buffer Duration
Edit [`config.py`](config.py):
```python
BUFFER_DURATION = 600  # 10 minutes
```

## Performance Considerations

### CPU Usage
- **Whisper**: Most CPU-intensive (use GPU if available)
- **Audio Capture**: Minimal overhead
- **LLM**: Depends on Ollama hardware

### Memory Usage
- **Buffer**: ~5 minutes of text (~50-200 KB)
- **Audio Queue**: Minimal (processed quickly)
- **Whisper Model**: 100MB - 3GB depending on size

### Latency
- **Transcription**: 2-5 seconds (depends on audio length, model size)
- **LLM Response**: 1-10 seconds (depends on context length, model)
- **TTS Generation**: 1-3 seconds

## Dependencies

### Core Dependencies
- `pyaudio`: Audio I/O
- `faster-whisper`: Transcription
- `pynput`: Keyboard monitoring
- `requests`: HTTP client for Ollama
- `pydub`: Audio manipulation

### Optional Dependencies
- `edge-tts`: High-quality TTS (internet required)
- `gtts`: Google TTS (internet required)
- `pyttsx3`: Offline TTS (lower quality, no internet)

## Common Issues & Solutions

### 1. "Model fails to load"
- Ensure enough RAM
- Try smaller model: `WHISPER_MODEL = "tiny"`

### 2. "Audio device not found"
- Run `list_devices()` to see available devices
- Specify device index: `python main.py <index>`

### 3. "Slow transcription"
- Use GPU: `WHISPER_DEVICE = "cuda"`
- Use smaller model: `WHISPER_MODEL = "base"`

### 4. "LLM timeout"
- Increase: `LLM_TIMEOUT = 60`
- Use smaller context or faster model

## Future Enhancements

Potential improvements:
- [ ] Streaming LLM responses (real-time TTS)
- [ ] Multi-speaker detection
- [ ] Meeting notes export
- [ ] Web UI for configuration
- [ ] Cloud LLM support (OpenAI, Anthropic)
- [ ] Multiple language support
- [ ] Custom wake-word detection
- [ ] Audio recording/replay feature
