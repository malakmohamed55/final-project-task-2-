import asyncio
import os
import subprocess
import tempfile
import uuid
from pathlib import Path

import edge_tts

ARABIC_VOICE = "ar-EG-SalmaNeural"
ENGLISH_VOICE = "en-US-AriaNeural"


def detect_language(text):
    if any("\u0600" <= char <= "\u06FF" for char in text):
        return "ar"
    return "en"


async def _generate_online_audio(text, voice, output_path):
    communicator = edge_tts.Communicate(
        text=text,
        voice=voice,
        rate="-10%",
        volume="+0%"
    )
    await communicator.save(str(output_path))


def text_to_speech(text, language=None, mode=None):
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Text must not be empty.")

    language = language or detect_language(text)

    if language not in ("ar", "en"):
        raise ValueError("Language must be 'ar' or 'en'.")

    mode = (
        mode or os.getenv("WHEELCHAIR_TTS_MODE", "online")
    ).lower()

    unique_id = uuid.uuid4().hex

    if mode == "offline":
        voice = "ar" if language == "ar" else "en-us"
        speed = "125" if language == "ar" else "140"

        output_path = Path(tempfile.gettempdir()) / (
            f"wheelchair_reply_{language}_{unique_id}.wav"
        )

        subprocess.run(
            [
                "espeak-ng",
                "-v", voice,
                "-s", speed,
                "-a", "180",
                "-w", str(output_path),
                text.strip()
            ],
            check=True,
            capture_output=True,
            text=True
        )

        return str(output_path)

    if mode == "online":
        voice = (
            ARABIC_VOICE if language == "ar"
            else ENGLISH_VOICE
        )

        output_path = Path(tempfile.gettempdir()) / (
            f"wheelchair_reply_{language}_{unique_id}.mp3"
        )

        asyncio.run(
            _generate_online_audio(
                text.strip(),
                voice,
                output_path
            )
        )

        return str(output_path)

    raise ValueError("TTS mode must be 'online' or 'offline'.")


if __name__ == "__main__":
    tests = [
        ("أهلاً بيك، أنا هنا لمساعدتك.", "ar"),
        ("Hello! I am here to help you. How are you today?", "en")
    ]

    for sample, language in tests:
        audio = text_to_speech(
            sample,
            language=language,
            mode="online"
        )
        print(f"{language}: {audio}")
