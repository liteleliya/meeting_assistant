#!/bin/bash

# Quick Install Script for Meeting Assistant
# Handles the PyAudio+PortAudio issue on macOS

echo "╔════════════════════════════════════════════════════════════╗"
echo "║       Meeting Assistant - Quick Install                   ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

set -e

# Check for Homebrew on macOS
if [[ "$OSTYPE" == "darwin"* ]]; then
    if ! command -v brew &> /dev/null; then
        echo "❌ Homebrew is required on macOS. Install from: https://brew.sh"
        exit 1
    fi
    
    # Install PortAudio
    echo "📦 Installing PortAudio..."
    brew install portaudio ffmpeg
    echo "✅ System dependencies installed"
fi

# Create virtual environment
echo ""
echo "🐍 Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Upgrade pip
echo ""
echo "⬆️  Upgrading pip..."
pip install --upgrade pip

# Install PyAudio separately on macOS
if [[ "$OSTYPE" == "darwin"* ]]; then
    echo ""
    echo "🎙️  Installing PyAudio with PortAudio support..."
    PORTAUDIO_PATH=$(brew --prefix portaudio)
    CFLAGS="-I$PORTAUDIO_PATH/include" \
    LDFLAGS="-L$PORTAUDIO_PATH/lib" \
    pip install --no-cache-dir pyaudio
fi

# Install remaining dependencies
echo ""
echo "📚 Installing Python dependencies..."
pip install -r requirements.txt

echo ""
echo "════════════════════════════════════════════════════════════"
echo "✅ Installation complete!"
echo ""
echo "Next steps:"
echo "  1. Install Ollama: https://ollama.com/download"
echo "  2. Run: ollama serve"
echo "  3. Run: ollama pull llama3"
echo "  4. Activate venv: source venv/bin/activate"
echo "  5. Start assistant: python main.py"
echo "════════════════════════════════════════════════════════════"
