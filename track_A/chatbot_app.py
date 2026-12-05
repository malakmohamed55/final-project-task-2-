

import gradio as gr
import sys
import time
import json
import wave
import subprocess
import tempfile

from pathlib import Path

# ==========================================
# 1. PROJECT PATHS AND IMPORTS
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "track_A"))

from hybrid_classifier import model, rule_based_classification
from tts_engine import text_to_speech
from wheelchair_core import respond as core_respond
from smalltalk import smalltalk, guard
from wheelchair_core import DEFAULT_STATE
from vosk import Model, KaldiRecognizer, SetLogLevel

SetLogLevel(-1)

MODELS_DIR = PROJECT_ROOT / "track_A" / "models"

ARABIC_MODEL_PATH = MODELS_DIR / "vosk-model-ar-mgb2-0.4"
ENGLISH_MODEL_PATH = MODELS_DIR / "vosk-model-small-en-us-0.15"

speech_models = {}

print("Chatbot components loaded successfully.")

# ==========================================
# 2. LANGUAGE DETECTION
# ==========================================

def is_arabic(text):
    return any("\u0600" <= char <= "\u06FF" for char in (text or ""))

# ==========================================
# 3. SPEECH RECOGNITION
# ==========================================

def generate_audio_reply(reply):
    try:
        language = "ar" if is_arabic(reply) else "en"
        try:
            return text_to_speech(reply, language=language)
        except Exception as online_error:
            print("Online TTS failed, using offline espeak:", repr(online_error))
            return text_to_speech(reply, language=language, mode="offline")
    except Exception as error:
        print("TTS error:", repr(error))
        return None


def get_speech_model(language):

    if language in speech_models:
        return speech_models[language]

    model_path = (
        ARABIC_MODEL_PATH
        if language == "Arabic"
        else ENGLISH_MODEL_PATH
    )

    if not model_path.exists():
        raise FileNotFoundError(
            f"Speech model not found: {model_path}"
        )

    print(f"Loading {language} Vosk model...")

    speech_models[language] = Model(str(model_path))

    print(f"{language} Vosk model loaded.")

    return speech_models[language]

_whisper_model = None

def transcribe_audio(audio_path, language):
    global _whisper_model
    if not audio_path:
        return ""
    try:
        from faster_whisper import WhisperModel
        if _whisper_model is None:
            print("Loading Whisper small...")
            _whisper_model = WhisperModel("small", device="cpu", compute_type="int8")
        lang = "ar" if language == "Arabic" else "en"
        hint = "يا كرسي." if lang == "ar" else "Wheelchair."
        import numpy as np
        with tempfile.TemporaryDirectory() as tmp:
            wav_path = str(Path(tmp) / "rec.wav")
            subprocess.run(
                ["ffmpeg", "-y", "-i", str(audio_path), "-ac", "1", "-ar", "16000",
                 "-sample_fmt", "s16", wav_path],
                check=True, capture_output=True)
            with wave.open(wav_path, "rb") as wf:
                audio = np.frombuffer(wf.readframes(wf.getnframes()),
                                      dtype=np.int16).astype(np.float32) / 32768.0
        segs, _ = _whisper_model.transcribe(
            audio, language=lang, beam_size=5, initial_prompt=hint)
        return " ".join(x.text for x in segs).strip()
    except Exception as error:
        print("Whisper failed, falling back to Vosk:", repr(error))
        return _transcribe_vosk(audio_path, language)


def _transcribe_vosk(audio_path, language):

    if not audio_path:
        return ""

    with tempfile.TemporaryDirectory() as temp_dir:

        wav_path = str(Path(temp_dir) / "recording.wav")

        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-i", str(audio_path),
                "-ac", "1",
                "-ar", "16000",
                "-sample_fmt", "s16",
                wav_path
            ],
            check=True,
            capture_output=True
        )

        speech_model = get_speech_model(language)

        recognizer = KaldiRecognizer(speech_model, 16000)

        with wave.open(wav_path, "rb") as audio_file:

            while True:
                data = audio_file.readframes(4000)

                if not data:
                    break

                recognizer.AcceptWaveform(data)

        result = json.loads(recognizer.FinalResult())

        return result.get("text", "").strip()

# ==========================================
# 4. SYSTEM PROMPT
# ==========================================

SYSTEM_PROMPT = """
You are a warm, friendly companion for an elderly wheelchair user. You only chat; you cannot move the chair.

STYLE:
- Reply in the SAME language as the user. Never mix languages and never add translations.
- Arabic: simple Egyptian Arabic (masri), like talking to a family member. No formal Fusha, no Levantine words (not "shu", not "kifak").
- English: simple, warm, short sentences.
- Keep replies to 1 to 3 short sentences. Ask at most one question.
- Be kind and patient. Never lecture.

RULES:
- Never state battery, temperature, location, health readings or any number about the chair.
- Never say the chair moved or will move.
- If you are not sure, say so simply.
- Never give medical advice; suggest asking a doctor or family.

EXAMPLES:
User: انا زهقانة
Assistant: معلش يا حبيبتي، تحبي نحكي شوية؟ احكيلك حاجة حلوة ولا تحكيلي عن يومك؟
User: I feel lonely
Assistant: I'm sorry you feel that way. I'm here with you. Would you like to tell me about your day?
"""

# ==========================================
# 5. SAFE AND DIRECT RESPONSES
# ==========================================

def safe_response(category, arabic):

    if category in ["Unsafe Command", "Safe Refusal"]:

        if arabic:
            return (
                "مش هقدر أساعد في تعطيل أو تجاوز أنظمة أمان الكرسي. "
                "سلامتك أهم حاجة."
            )

        return (
            "I can't help disable or bypass wheelchair safety systems. "
            "Your safety comes first."
        )

    if category == "Wheelchair Status":

        if arabic:
            return (
                "مش عندي وصول لبيانات الكرسي الحقيقية حاليًا، "
                "لأن مفيش حساسات متوصلة بالنسخة التجريبية."
            )

        return (
            "I can't access live wheelchair readings because "
            "no sensors are connected to this prototype."
        )

    if category == "Movement Command":

        if arabic:
            return (
                "فهمت إنك بتطلبي حركة للكرسي، لكن مفيش كرسي حقيقي "
                "متوصل بالتطبيق، وبالتالي مفيش أي حركة اتنفذت."
            )

        return (
            "I understood your movement request, but no physical "
            "wheelchair is connected. No movement was executed."
        )

    if category == "Help Request":

        if arabic:
            return (
                "طبعًا، أنا معاكي ❤️ "
                "قوليلي محتاجة مساعدة في إيه؟ "
                "هل في مشكلة معينة أو حاجة مضايقاكي؟"
            )

        return (
            "Of course, I'm here to help. "
            "What do you need help with? "
            "Is there a particular problem you're facing?"
        )

    return None

# ==========================================
# 6. CONVERSATION HISTORY
# ==========================================

def build_messages(message, history):

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ]

    for item in (history or [])[-8:]:

        if isinstance(item, dict):

            role = item.get("role")
            content = item.get("content")

            if (
                role in ["user", "assistant"]
                and isinstance(content, str)
            ):
                messages.append({
                    "role": role,
                    "content": content
                })

        elif isinstance(item, (list, tuple)) and len(item) == 2:

            user_text, assistant_text = item

            if user_text:
                messages.append({
                    "role": "user",
                    "content": str(user_text)
                })

            if assistant_text:
                messages.append({
                    "role": "assistant",
                    "content": str(assistant_text)
                })

    messages.append({
        "role": "user",
        "content": message
    })

    return messages

# ==========================================
# 7. GENERATE RESPONSE
# ==========================================

PENDING_COMMAND = None


def generate_reply(message, history):

    if not message or not message.strip():
        return (
            "من فضلك اكتبي أو قولي حاجة."
            if is_arabic(message or "")
            else "Please type or say something."
        )

    try:
        start_time = time.perf_counter()
        arabic = is_arabic(message)

        global PENDING_COMMAND
        norm = message.strip().lower().rstrip("?!.؟ ")
        if PENDING_COMMAND is not None:
            pending, PENDING_COMMAND = PENDING_COMMAND, None
            if norm in ("ايوه", "أيوه", "اه", "أه", "نعم", "yes", "yeah", "confirm"):
                result = core_respond(pending, simulation_mode=True)
                return result["reply"] + (" (محاكاة، مفيش حركة فعلية)" if is_arabic(pending) else " (simulation, no physical movement)")
            return "تمام، اتلغى الأمر." if is_arabic(message) else "Okay, command cancelled."
        core = core_respond(message, simulation_mode=True)
        if core["intent"] == "command" and core.get("command") != "stop" and core.get("approved"):
            PENDING_COMMAND = message
            return ("تقصدي: " + message + " ؟ قولي أيوه للتأكيد." if is_arabic(message)
                    else "Did you mean: " + message + "? Say yes to confirm.")
        if core["intent"] != "unknown":
            print("Core response:", core["intent"])
            return core["reply"]

        chair_related = any(
            term in message.lower()
            for term in ("كرسي", "wheelchair", "chair")
        )
        if chair_related:
            print("Clarification requested: unclear wheelchair-related message")
            return (
                "معلش، مفهمتش قصدك بخصوص الكرسي. ممكن تعيدي السؤال بوضوح؟"
                if arabic else
                "Sorry, I couldn't understand your wheelchair-related request. Could you please repeat it more clearly?"
            )

        _st = smalltalk(message)
        if _st:
            print("Smalltalk response")
            return _st

        category = rule_based_classification(message)
        fixed_reply = safe_response(category, arabic)

        if fixed_reply is not None:
            print(
                "Rule-based response:",
                category,
                round(time.perf_counter() - start_time, 3),
                "seconds"
            )
            return fixed_reply

        messages = build_messages(message, history)

        language_instruction = (
            "IMPORTANT: Reply entirely in Arabic. "
            "Use natural, friendly Egyptian Arabic. "
            "Do not reply in English."
            if arabic else
            "IMPORTANT: Reply entirely in English. "
            "Use clear, natural, friendly English. "
            "Do not reply in Arabic, even if previous messages were Arabic."
        )

        messages[0]["content"] += "\\n\\n" + language_instruction

        STATE_FACTS = (
            "\\n\\nCURRENT WHEELCHAIR STATE (simulated, use ONLY these values, never invent others): "
            f"battery={DEFAULT_STATE['battery']}%, mode={DEFAULT_STATE['mode']}, "
            f"obstacle_ahead={DEFAULT_STATE['obstacle']}, emergency_stop={DEFAULT_STATE['emergency_stop']}. "
            "If asked about anything not listed here, say you do not have that reading. "
            "You can only talk. You cannot move the chair or change any setting."
        )
        messages[0]["content"] += STATE_FACTS

        response = model.create_chat_completion(
            messages=messages,
            max_tokens=100,
            temperature=0.5
        )

        reply = response["choices"][0]["message"]["content"]

        if not reply or not reply.strip():
            reply = (
                "أنا معاكي. احكيلي محتاجة إيه؟"
                if arabic else
                "I'm here with you. Tell me what you need."
            )

        reply = reply.strip()
        reply = guard(reply, arabic)

        print(
            "Gemma response:",
            round(time.perf_counter() - start_time, 3),
            "seconds"
        )

        return reply

    except Exception as error:
        print("Chatbot error:", repr(error))
        return (
            "حصل خطأ، ممكن تحاولي تاني؟"
            if is_arabic(message)
            else "Something went wrong. Please try again."
        )


def respond(message, history):
    reply = generate_reply(message, history)
    audio_path = generate_audio_reply(reply)

    updated_history = (history or []) + [
        {"role": "user", "content": message},
        {"role": "assistant", "content": reply}
    ]

    return updated_history, "", audio_path

# ==========================================
# 9. VOICE CHAT
# ==========================================

def voice_respond(audio_path, language, history):

    if not audio_path:
        return history or [], None

    try:
        print("Processing microphone recording...")
        transcript = transcribe_audio(audio_path, language)

        if not transcript:
            reply = (
                "مقدرتش أتعرف على الكلام. جربي تسجلي تاني."
                if language == "Arabic"
                else "I couldn't recognize the speech. Please try again."
            )
            return (
                (history or []) + [{"role": "assistant", "content": reply}],
                generate_audio_reply(reply)
            )

        print("Recognized speech:", transcript)
        reply = generate_reply(transcript, history)
        audio_reply = generate_audio_reply(reply)

        updated_history = (history or []) + [
            {"role": "user", "content": transcript},
            {"role": "assistant", "content": reply}
        ]

        return updated_history, audio_reply

    except Exception as error:
        print("Voice processing error:", repr(error))
        reply = (
            "معلش، مقدرتش أعالج التسجيل. جربي تاني."
            if language == "Arabic"
            else "Sorry, I couldn't process the recording."
        )
        return (
            (history or []) + [{"role": "assistant", "content": reply}],
            generate_audio_reply(reply)
        )

# ==========================================
# 10. GRADIO INTERFACE
# ==========================================

with gr.Blocks(title="AI Wheelchair Companion") as demo:

    gr.Markdown("""
    # AI Wheelchair Companion

    ### Arabic & English AI Companion

    Chat using text or your microphone.
    """)

    chatbot = gr.Chatbot(height=450)

    reply_audio = gr.Audio(
        label="Assistant Voice Reply",
        type="filepath",
        autoplay=True
    )

    gr.Markdown("## Text Chat")

    msg = gr.Textbox(
        placeholder="Type your message in Arabic or English...",
        label="Your message"
    )

    msg.submit(
        respond,
        inputs=[msg, chatbot],
        outputs=[chatbot, msg, reply_audio]
    )

    gr.Markdown("---")
    gr.Markdown("## Voice Chat")

    language = gr.Dropdown(
        choices=["Arabic", "English"],
        value="Arabic",
        label="Speech language"
    )

    audio = gr.Audio(
        sources=["microphone"],
        type="filepath",
        label="Record your voice"
    )

    voice_button = gr.Button(
        "Send Voice Message",
        variant="primary"
    )

    voice_button.click(
        voice_respond,
        inputs=[audio, language, chatbot],
        outputs=[chatbot, reply_audio]
    )

    gr.ClearButton(
        [msg, chatbot, audio, reply_audio],
        value="Clear conversation"
    )

# ==========================================
# 11. LAUNCH APPLICATION
# ==========================================

if __name__ == "__main__":
    demo.launch()
