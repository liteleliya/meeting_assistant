# Quick Start Guide

Get the Meeting Assistant running in 5 minutes!

## 1. Install Prerequisites

### Install Ollama
```bash
# macOS/Linux
curl -fsSL https://ollama.com/install.sh | sh

# Or download from: https://ollama.com/download
```

### Install System Dependencies (macOS)
```bash
brew install portaudio ffmpeg
```

## 2. Setup Project

Run the automated setup script:
```bash
./setup.sh
```

Or manually:
```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## 3. Start Ollama

In a separate terminal:
```bash
ollama serve
ollama pull llama3
```

## 4. Run the Assistant

```bash
# Activate virtual environment (if not already)
source venv/bin/activate

# Run
python main.py
```

## 5. Use It!

1. Start talking or join a meeting
2. Wait for some conversation to be transcribed
3. Press **Ctrl+Space** to trigger the assistant
4. Listen to the AI response in your LEFT audio channel

## Troubleshooting

### "Cannot connect to Ollama"
```bash
# In another terminal
ollama serve
```

### "Model not found"
```bash
ollama pull llama3
```

### "Audio device error"
Try specifying a device:
```bash
# List devices
python main.py

# Use specific device (e.g., device 0)
python main.py 0
```

### Permission Issues (macOS)
Grant Terminal accessibility permissions:
System Preferences → Security & Privacy → Privacy → Accessibility → Add Terminal

## Configuration

Edit `config.py` to customize:
- Trigger key combination
- Whisper model size (tiny/base/small/medium/large)
- TTS engine (gtts/pyttsx3/edge)
- Buffer duration
- Audio channels

## Testing Individual Components

```bash
python test_components.py

# Or test specific component
python test_components.py transcription
python test_components.py tts
```

## Tips

- Use a good microphone for better transcription
- Reduce background noise
- Use `WHISPER_MODEL = "small"` for better accuracy
- Enable GPU if available: `WHISPER_DEVICE = "cuda"`

## Need Help?

Check the full [README.md](README.md) for detailed documentation.
