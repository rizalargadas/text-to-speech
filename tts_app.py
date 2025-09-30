#!/usr/bin/env python3
"""
High-Quality Free Text-to-Speech Application
Supports both offline (pyttsx3) and online (edge-tts) synthesis
"""

import asyncio
import os
import sys
from pathlib import Path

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


class TTSApp:
    def __init__(self):
        self.offline_engine = None
        if PYTTSX3_AVAILABLE:
            try:
                self.offline_engine = pyttsx3.init()
            except Exception as e:
                print(f"Warning: Could not initialize offline TTS: {e}")

    def list_offline_voices(self):
        """List available offline voices"""
        if not self.offline_engine:
            print("Offline TTS not available")
            return []

        voices = self.offline_engine.getProperty('voices')
        print("\n=== Available Offline Voices ===")
        for i, voice in enumerate(voices):
            print(f"{i}: {voice.name} [{voice.id}]")
        return voices

    async def list_online_voices(self):
        """List available online voices from Edge TTS"""
        if not EDGE_TTS_AVAILABLE:
            print("Edge TTS not available")
            return []

        voices = await edge_tts.list_voices()
        print("\n=== Available Online Voices (Edge TTS) ===")
        print("Top recommended voices:")

        # Filter for some high-quality English voices
        english_voices = [v for v in voices if v['Locale'].startswith('en-')]

        recommended = [
            'en-US-AriaNeural',
            'en-US-GuyNeural',
            'en-GB-SoniaNeural',
            'en-GB-RyanNeural',
            'en-AU-NatashaNeural',
            'en-AU-WilliamNeural'
        ]

        for voice in english_voices:
            short_name = voice['ShortName']
            if short_name in recommended:
                print(f"  {short_name} - {voice['Gender']} ({voice['Locale']})")

        print(f"\nTotal voices available: {len(voices)}")
        print("For full list, see: https://speech.microsoft.com/portal/voicegallery")
        return voices

    def speak_offline(self, text, voice_index=None, rate=150, volume=1.0):
        """Speak text using offline TTS"""
        if not self.offline_engine:
            print("Error: Offline TTS not available. Install pyttsx3.")
            return False

        try:
            # Set properties
            self.offline_engine.setProperty('rate', rate)
            self.offline_engine.setProperty('volume', volume)

            if voice_index is not None:
                voices = self.offline_engine.getProperty('voices')
                if 0 <= voice_index < len(voices):
                    self.offline_engine.setProperty('voice', voices[voice_index].id)

            print(f"Speaking (offline): {text[:50]}...")
            self.offline_engine.say(text)
            self.offline_engine.runAndWait()
            print("Done!")
            return True
        except Exception as e:
            print(f"Error: {e}")
            return False

    async def speak_online(self, text, voice="en-US-AriaNeural", rate="+0%", volume="+0%", output_file=None):
        """Speak text using Edge TTS (high quality, online)"""
        if not EDGE_TTS_AVAILABLE:
            print("Error: Edge TTS not available. Install edge-tts.")
            return False

        try:
            communicate = edge_tts.Communicate(text, voice, rate=rate, volume=volume)

            if output_file:
                print(f"Generating speech to file: {output_file}")
                await communicate.save(output_file)
                print(f"Saved to {output_file}")
            else:
                # Save to temp file and play
                temp_file = "temp_speech.mp3"
                await communicate.save(temp_file)
                print(f"Generated speech, playing...")

                # Try to play the file
                self._play_audio(temp_file)

            return True
        except Exception as e:
            print(f"Error: {e}")
            return False

    def _play_audio(self, file_path):
        """Play audio file using available system tools"""
        import platform
        system = platform.system()

        try:
            if system == "Windows":
                os.system(f'start {file_path}')
            elif system == "Darwin":  # macOS
                os.system(f'afplay {file_path}')
            else:  # Linux
                os.system(f'xdg-open {file_path}')
        except Exception as e:
            print(f"Could not auto-play. File saved at: {file_path}")


def print_help():
    """Print usage instructions"""
    print("""
=== Text-to-Speech App ===

Usage:
    python tts_app.py [options]

Interactive mode (no arguments):
    python tts_app.py

Quick speak:
    python tts_app.py --text "Hello world"
    python tts_app.py --text "Your text" --voice en-US-GuyNeural
    python tts_app.py --text "Your text" --output speech.mp3

Options:
    --text TEXT          Text to speak
    --voice VOICE        Voice name (default: en-US-AriaNeural)
    --rate RATE          Speech rate, e.g., +20%, -10% (default: +0%)
    --volume VOLUME      Volume, e.g., +20%, -10% (default: +0%)
    --output FILE        Save to file instead of playing
    --offline            Use offline TTS (pyttsx3)
    --list-voices        List available voices
    --help               Show this help message

Examples:
    # Interactive mode
    python tts_app.py

    # Speak text
    python tts_app.py --text "Hello, how are you today?"

    # Use different voice
    python tts_app.py --text "Cheerio!" --voice en-GB-RyanNeural

    # Save to file
    python tts_app.py --text "Save this" --output my_speech.mp3

    # Adjust rate and volume
    python tts_app.py --text "Fast speech" --rate +50% --volume -10%
""")


async def interactive_mode(app):
    """Run interactive TTS session"""
    print("\n=== Interactive Text-to-Speech ===")
    print("Choose mode:")
    print("1. Online (Edge TTS - High quality)")
    print("2. Offline (pyttsx3 - Works offline)")

    mode = input("\nSelect mode (1/2): ").strip()

    if mode == "1":
        if not EDGE_TTS_AVAILABLE:
            print("Edge TTS not available. Install: pip install edge-tts")
            return

        print("\nDefault voice: en-US-AriaNeural")
        print("Enter custom voice name or press Enter for default")
        await app.list_online_voices()
        voice = input("\nVoice: ").strip() or "en-US-AriaNeural"

        while True:
            text = input("\nEnter text (or 'quit' to exit): ").strip()
            if text.lower() in ['quit', 'exit', 'q']:
                break

            save = input("Save to file? (y/N): ").strip().lower()
            output_file = None
            if save == 'y':
                output_file = input("Filename (e.g., speech.mp3): ").strip()

            await app.speak_online(text, voice=voice, output_file=output_file)

    elif mode == "2":
        if not PYTTSX3_AVAILABLE:
            print("Offline TTS not available. Install: pip install pyttsx3")
            return

        app.list_offline_voices()
        voice_idx = input("\nVoice index (or press Enter for default): ").strip()
        voice_idx = int(voice_idx) if voice_idx else None

        while True:
            text = input("\nEnter text (or 'quit' to exit): ").strip()
            if text.lower() in ['quit', 'exit', 'q']:
                break

            app.speak_offline(text, voice_index=voice_idx)


async def main():
    """Main entry point"""
    args = sys.argv[1:]

    # Check for help
    if '--help' in args or '-h' in args:
        print_help()
        return

    app = TTSApp()

    # List voices
    if '--list-voices' in args:
        if '--offline' in args:
            app.list_offline_voices()
        else:
            await app.list_online_voices()
        return

    # Parse arguments
    text = None
    voice = "en-US-AriaNeural"
    rate = "+0%"
    volume = "+0%"
    output_file = None
    use_offline = '--offline' in args

    i = 0
    while i < len(args):
        if args[i] == '--text' and i + 1 < len(args):
            text = args[i + 1]
            i += 2
        elif args[i] == '--voice' and i + 1 < len(args):
            voice = args[i + 1]
            i += 2
        elif args[i] == '--rate' and i + 1 < len(args):
            rate = args[i + 1]
            i += 2
        elif args[i] == '--volume' and i + 1 < len(args):
            volume = args[i + 1]
            i += 2
        elif args[i] == '--output' and i + 1 < len(args):
            output_file = args[i + 1]
            i += 2
        elif args[i] == '--offline':
            i += 1
        else:
            i += 1

    # Execute
    if text:
        if use_offline:
            app.speak_offline(text)
        else:
            await app.speak_online(text, voice=voice, rate=rate, volume=volume, output_file=output_file)
    else:
        # Interactive mode
        await interactive_mode(app)


if __name__ == "__main__":
    # Check if packages are installed
    if not PYTTSX3_AVAILABLE and not EDGE_TTS_AVAILABLE:
        print("Error: No TTS engines available!")
        print("Install at least one:")
        print("  pip install pyttsx3          # Offline TTS")
        print("  pip install edge-tts         # Online high-quality TTS")
        sys.exit(1)

    asyncio.run(main())