"""
Example: Testing individual components
Run this to verify each module works independently
"""

import logging
import time
import sys

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def test_audio_capture():
    """Test audio capture module"""
    print("\n=== Testing Audio Capture ===")
    from audio_capture import AudioCapture
    
    with AudioCapture() as capture:
        capture.list_devices()
        print("\nCapturing audio for 3 seconds...")
        capture.start()
        time.sleep(3)
        capture.stop()
        print("Audio capture test completed!")


def test_transcription():
    """Test transcription module"""
    print("\n=== Testing Transcription Engine ===")
    from transcription import TranscriptionEngine
    import numpy as np
    
    engine = TranscriptionEngine()
    engine.initialize()
    
    # Add some dummy audio (this won't transcribe anything meaningful)
    dummy_audio = np.random.randint(-1000, 1000, size=16000, dtype=np.int16)
    engine.add_audio(dummy_audio)
    
    print("Transcription engine initialized successfully!")
    engine.close()


def test_keyboard_listener():
    """Test keyboard listener"""
    print("\n=== Testing Keyboard Listener ===")
    from keyboard_listener import KeyboardListener
    
    triggered = []
    
    def callback():
        triggered.append(True)
        print("TRIGGER DETECTED!")
    
    with KeyboardListener(callback) as listener:
        print("Press Ctrl+Space to test (waiting 5 seconds)...")
        time.sleep(5)
    
    if triggered:
        print("Keyboard listener test PASSED!")
    else:
        print("No trigger detected (you may not have pressed the key)")


def test_ollama():
    """Test Ollama connection and LLM"""
    print("\n=== Testing Ollama Connection ===")
    from llm_client import OllamaClient
    
    client = OllamaClient()
    
    if not client.check_connection():
        print("ERROR: Cannot connect to Ollama. Is it running?")
        print("Start with: ollama serve")
        return False
    
    print("Ollama connection successful!")
    
    # List models
    models = client.list_models()
    print(f"Available models: {models}")
    
    # Test generation
    print("\nTesting LLM generation...")
    response = client.generate(
        prompt="Say 'Hello, I am working!' in a friendly way.",
        system_prompt="You are a helpful assistant."
    )
    
    if response:
        print(f"LLM Response: {response}")
        return True
    else:
        print("ERROR: No response from LLM")
        return False


def test_tts():
    """Test TTS handler"""
    print("\n=== Testing TTS Handler ===")
    from tts_handler import TTSHandler
    
    # Try different engines
    engines = ["pyttsx3"]  # Start with offline engine
    
    for engine in engines:
        try:
            print(f"\nTesting {engine}...")
            with TTSHandler(engine=engine) as tts:
                tts.speak("Testing text to speech. Can you hear me?", blocking=True)
            print(f"{engine} test completed!")
            return True
        except Exception as e:
            print(f"Error with {engine}: {e}")
    
    return False


def main():
    """Run all tests"""
    print("""
    ╔════════════════════════════════════════════════════════════╗
    ║          Meeting Assistant - Component Tests              ║
    ╚════════════════════════════════════════════════════════════╝
    """)
    
    tests = [
        ("Audio Capture", test_audio_capture),
        ("Transcription", test_transcription),
        ("Keyboard Listener", test_keyboard_listener),
        ("Ollama/LLM", test_ollama),
        ("TTS Handler", test_tts),
    ]
    
    if len(sys.argv) > 1:
        # Run specific test
        test_name = sys.argv[1].lower()
        for name, func in tests:
            if test_name in name.lower():
                try:
                    func()
                except Exception as e:
                    print(f"\n❌ Test failed: {e}")
                return
        print(f"Unknown test: {test_name}")
        print(f"Available tests: {', '.join([name for name, _ in tests])}")
        return
    
    # Run all tests
    results = {}
    for name, test_func in tests:
        try:
            result = test_func()
            results[name] = result if result is not None else True
        except Exception as e:
            print(f"\n❌ {name} test failed: {e}")
            results[name] = False
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    for name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {name}")
    print("="*60)


if __name__ == "__main__":
    main()
