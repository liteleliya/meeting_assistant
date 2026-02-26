#!/bin/bash

# Setup script for Meeting Assistant
# This script helps you get started quickly

set -e

echo "╔════════════════════════════════════════════════════════════╗"
echo "║       Meeting Assistant - Setup Script                    ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

# Check Python version
echo "Checking Python version..."
python3 --version || {
    echo "❌ ERROR: Python 3 is not installed"
    exit 1
}

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo ""
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo "✅ Virtual environment created"
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo ""
echo "Installing Python dependencies..."

# Special handling for PyAudio on macOS with Apple Silicon
if [[ "$OSTYPE" == "darwin"* ]]; then
    echo "Detected macOS - setting up PyAudio with PortAudio..."
    
    # Check if homebrew is installed
    if command -v brew &> /dev/null; then
        # Get portaudio location from brew
        PORTAUDIO_PATH=$(brew --prefix portaudio 2>/dev/null)
        
        if [ -n "$PORTAUDIO_PATH" ]; then
            echo "Found PortAudio at: $PORTAUDIO_PATH"
            
            # Install PyAudio separately with proper flags
            CFLAGS="-I$PORTAUDIO_PATH/include" \
            LDFLAGS="-L$PORTAUDIO_PATH/lib" \
            pip install --no-cache-dir pyaudio
        else
            echo "⚠️  PortAudio not found via brew. Installing without custom flags..."
            pip install pyaudio
        fi
    else
        echo "⚠️  Homebrew not detected. Trying default PyAudio install..."
        pip install pyaudio
    fi
    
    # Install remaining dependencies
    pip install -r requirements.txt --no-deps
    pip install -r requirements.txt
else
    # Linux/Windows - standard installation
    pip install -r requirements.txt
fi

echo "✅ Python dependencies installed"

# Check for system dependencies
echo ""
echo "Checking system dependencies..."

# Check for portaudio
if command -v brew &> /dev/null; then
    if ! brew list portaudio &> /dev/null; then
        echo "⚠️  PortAudio not found. Installing..."
        brew install portaudio
    else
        echo "✅ PortAudio is installed"
    fi
    
    if ! brew list ffmpeg &> /dev/null; then
        echo "⚠️  FFmpeg not found. Installing..."
        brew install ffmpeg
    else
        echo "✅ FFmpeg is installed"
    fi
else
    echo "⚠️  Homebrew not found. Please install PortAudio and FFmpeg manually:"
    echo "   - macOS: brew install portaudio ffmpeg"
    echo "   - Linux: sudo apt-get install portaudio19-dev ffmpeg"
fi

# Check if Ollama is installed
echo ""
echo "Checking for Ollama..."
if command -v ollama &> /dev/null; then
    echo "✅ Ollama is installed"
    
    # Check if it's running
    if curl -s http://localhost:11434/api/tags &> /dev/null; then
        echo "✅ Ollama is running"
        
        # Check for llama3 model
        if ollama list | grep -q "llama3"; then
            echo "✅ llama3 model is available"
        else
            echo "⚠️  llama3 model not found. Pulling..."
            ollama pull llama3
        fi
    else
        echo "⚠️  Ollama is not running. Start it with: ollama serve"
        echo "   Then run: ollama pull llama3"
    fi
else
    echo "❌ Ollama is not installed"
    echo "   Install from: https://ollama.com/download"
    echo "   Then run: ollama serve && ollama pull llama3"
fi

# Test components
echo ""
echo "════════════════════════════════════════════════════════════"
echo "Setup complete! Would you like to test the components? (y/n)"
read -r response

if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
    echo ""
    echo "Running component tests..."
    python test_components.py
fi

echo ""
echo "════════════════════════════════════════════════════════════"
echo "Setup complete! 🎉"
echo ""
echo "To start the Meeting Assistant:"
echo "  1. Activate virtual environment: source venv/bin/activate"
echo "  2. Make sure Ollama is running: ollama serve"
echo "  3. Run the assistant: python main.py"
echo ""
echo "Press Ctrl+Space while running to trigger the assistant"
echo "════════════════════════════════════════════════════════════"
