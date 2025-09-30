#!/usr/bin/env python3
"""
Flask backend server for TTS Electron app
"""

import asyncio
import os
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS

try:
    import pyttsx3
    PYTTSX3_AVAILABLE = True
except ImportError:
    PYTTSX3_AVAILABLE = False

try:
    import edge_tts
    EDGE_TTS_AVAILABLE = True
except ImportError:
    EDGE_TTS_AVAILABLE = False

app = Flask(__name__)
CORS(app)

# Initialize offline TTS
offline_engine = None
if PYTTSX3_AVAILABLE:
    try:
        offline_engine = pyttsx3.init()
    except Exception as e:
        print(f"Warning: Could not initialize offline TTS: {e}")


@app.route('/list-offline-voices', methods=['GET'])
def list_offline_voices():
    """List available offline voices"""
    if not offline_engine:
        return jsonify({'error': 'Offline TTS not available'}), 400

    try:
        voices = offline_engine.getProperty('voices')
        voice_list = [{'name': v.name, 'id': v.id} for v in voices]
        return jsonify({'success': True, 'voices': voice_list})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/list-online-voices', methods=['GET'])
def list_online_voices():
    """List available online voices"""
    if not EDGE_TTS_AVAILABLE:
        return jsonify({'error': 'Edge TTS not available'}), 400

    try:
        voices = asyncio.run(edge_tts.list_voices())
        voice_list = [{
            'name': v['ShortName'],
            'gender': v['Gender'],
            'locale': v['Locale']
        } for v in voices]
        return jsonify({'success': True, 'voices': voice_list})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/speak-offline', methods=['POST'])
def speak_offline():
    """Speak text using offline TTS"""
    if not offline_engine:
        return jsonify({'error': 'Offline TTS not available'}), 400

    data = request.json
    text = data.get('text', '')
    voice_index = data.get('voice_index', 0)
    rate = data.get('rate', 150)
    volume = data.get('volume', 1.0)

    if not text:
        return jsonify({'error': 'No text provided'}), 400

    try:
        offline_engine.setProperty('rate', rate)
        offline_engine.setProperty('volume', volume)

        voices = offline_engine.getProperty('voices')
        if 0 <= voice_index < len(voices):
            offline_engine.setProperty('voice', voices[voice_index].id)

        offline_engine.say(text)
        offline_engine.runAndWait()

        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/speak-online', methods=['POST'])
def speak_online():
    """Speak text using Edge TTS"""
    if not EDGE_TTS_AVAILABLE:
        return jsonify({'error': 'Edge TTS not available'}), 400

    data = request.json
    text = data.get('text', '')
    voice = data.get('voice', 'en-US-AriaNeural')
    rate = data.get('rate', '+0%')
    volume = data.get('volume', '+0%')

    if not text:
        return jsonify({'error': 'No text provided'}), 400

    try:
        async def _speak():
            communicate = edge_tts.Communicate(text, voice, rate=rate, volume=volume)
            temp_file = 'temp_speech.mp3'
            await communicate.save(temp_file)

            # Play the file
            import platform
            system = platform.system()

            if system == "Windows":
                os.system(f'start {temp_file}')
            elif system == "Darwin":
                os.system(f'afplay {temp_file}')
            else:
                os.system(f'xdg-open {temp_file}')

        asyncio.run(_speak())
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/save-to-file', methods=['POST'])
def save_to_file():
    """Save speech to file using Edge TTS"""
    if not EDGE_TTS_AVAILABLE:
        return jsonify({'error': 'Edge TTS not available'}), 400

    data = request.json
    text = data.get('text', '')
    voice = data.get('voice', 'en-US-AriaNeural')
    rate = data.get('rate', '+0%')
    volume = data.get('volume', '+0%')
    filename = data.get('filename', 'speech.mp3')

    if not text:
        return jsonify({'error': 'No text provided'}), 400

    try:
        async def _save():
            communicate = edge_tts.Communicate(text, voice, rate=rate, volume=volume)
            await communicate.save(filename)

        asyncio.run(_save())
        return jsonify({'success': True, 'file': os.path.abspath(filename)})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/generate-preview', methods=['POST'])
def generate_preview():
    """Generate preview audio file"""
    if not EDGE_TTS_AVAILABLE:
        return jsonify({'error': 'Edge TTS not available'}), 400

    data = request.json
    text = data.get('text', '')
    voice = data.get('voice', 'en-US-AriaNeural')
    rate = data.get('rate', '+0%')
    volume = data.get('volume', '+0%')

    if not text:
        return jsonify({'error': 'No text provided'}), 400

    try:
        import time
        filename = f'preview_{int(time.time())}.mp3'
        filepath = os.path.join('previews', filename)

        # Create previews directory if it doesn't exist
        os.makedirs('previews', exist_ok=True)

        async def _generate():
            communicate = edge_tts.Communicate(text, voice, rate=rate, volume=volume)
            await communicate.save(filepath)

        asyncio.run(_generate())
        return jsonify({'success': True, 'filename': filename})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/audio/<filename>', methods=['GET'])
def serve_audio(filename):
    """Serve audio files"""
    try:
        filepath = os.path.join('previews', filename)
        return send_file(filepath, mimetype='audio/mpeg')
    except Exception as e:
        return jsonify({'error': str(e)}), 404


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'ok',
        'pyttsx3_available': PYTTSX3_AVAILABLE,
        'edge_tts_available': EDGE_TTS_AVAILABLE
    })


if __name__ == '__main__':
    print("Starting TTS Server...")
    print(f"pyttsx3 available: {PYTTSX3_AVAILABLE}")
    print(f"edge-tts available: {EDGE_TTS_AVAILABLE}")

    if not PYTTSX3_AVAILABLE and not EDGE_TTS_AVAILABLE:
        print("ERROR: No TTS engines available!")
        print("Install: pip install pyttsx3 edge-tts")
        exit(1)

    print("Server running on http://localhost:5000")
    app.run(host='localhost', port=5000, debug=False)