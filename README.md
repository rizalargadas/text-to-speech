# High-Quality Free Text-to-Speech App

A Python text-to-speech application using completely free services:
- **Edge TTS** (online): Microsoft Edge's neural voices - extremely high quality
- **pyttsx3** (offline): Works offline, no internet required

## Installation

```bash
pip install -r requirements.txt
```

## Quick Start

### Interactive Mode
```bash
python tts_app.py
```

### Command Line Usage

```bash
# Speak text
python tts_app.py --text "Hello, world!"

# Use a different voice
python tts_app.py --text "Cheerio mate!" --voice en-GB-RyanNeural

# Save to file
python tts_app.py --text "Save this speech" --output my_audio.mp3

# Adjust speed and volume
python tts_app.py --text "Fast speech" --rate +50% --volume -10%

# Use offline mode
python tts_app.py --text "Offline speech" --offline

# List available voices
python tts_app.py --list-voices
```

## Recommended Voices

**American English:**
- `en-US-AriaNeural` (female, clear)
- `en-US-GuyNeural` (male, natural)

**British English:**
- `en-GB-SoniaNeural` (female)
- `en-GB-RyanNeural` (male)

**Australian English:**
- `en-AU-NatashaNeural` (female)
- `en-AU-WilliamNeural` (male)

## Features

✅ Completely free
✅ High-quality neural voices (Edge TTS)
✅ Offline capability (pyttsx3)
✅ Save to MP3 files
✅ Adjustable speed and volume
✅ Multiple languages and accents
✅ Interactive and command-line modes

## Examples

```bash
# Generate an audio file
python tts_app.py --text "Welcome to our podcast" --voice en-US-AriaNeural --output intro.mp3

# Faster speech
python tts_app.py --text "This is urgent!" --rate +30%

# Quieter speech
python tts_app.py --text "Whisper mode" --volume -20%
```

## License

Free to use. Edge TTS uses Microsoft's free neural voices. pyttsx3 is open source.