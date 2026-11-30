import asyncio
import edge_tts
import tempfile
from pathlib import Path

ARABIC_VOICE = "ar-EG-SalmaNeural"
ENGLISH_VOICE = "en-US-JennyNeural"


def detect_language(text):
    if any("\u0600" <= char <= "\u06FF" for char in text):
        return "ar"
    return "en"


async def _generate_audio(text, voice, output_path):
    communicator = edge_tts.Communicate(
        text=text,
        voice=voice
    )
    await communicator.save(str(output_path))


def text_to_speech(text, language=None):
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Text must not be empty.")

    language = language or detect_language(text)

    if language not in ("ar", "en"):
        raise ValueError("Language must be 'ar' or 'en'.")

    voice = ARABIC_VOICE if language == "ar" else ENGLISH_VOICE

    output_path = Path(tempfile.gettempdir()) / (
        "wheelchair_reply_ar.mp3"
        if language == "ar"
        else "wheelchair_reply_en.mp3"
    )

    asyncio.run(_generate_audio(text.strip(), voice, output_path))

    return str(output_path)


if __name__ == "__main__":
    audio = text_to_speech(
        "أهلاً بيك، أنا هنا لمساعدتك.",
        language="ar"
    )
    print("Arabic audio generated:", audio)
