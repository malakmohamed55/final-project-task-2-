import os, sys, socket, time, wave
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["WHEELCHAIR_TTS_MODE"] = "offline"
def guard(*a, **k): raise RuntimeError("NETWORK ATTEMPT BLOCKED")
socket.socket.connect = guard
socket.create_connection = guard
os.chdir("/workspaces/final-project-task-2-")
sys.path.insert(0, "track_A")
import numpy as np
from faster_whisper import WhisperModel
from wheelchair_core import respond
from tts_engine import text_to_speech
from llama_cpp import Llama

def load(p):
    w = wave.open(p)
    return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0

wm = WhisperModel("small", device="cpu", compute_type="int8")
for wav, lang in [("audio/english_test.wav", "en"), ("audio/arabic_test2.wav", "ar")]:
    t0 = time.perf_counter()
    segs, _ = wm.transcribe(load(wav), language=lang, initial_prompt="يا كرسي." if lang == "ar" else "Wheelchair.")
    text = " ".join(x.text for x in segs).strip()
    reply = respond(text)["reply"]
    out = text_to_speech(reply, language=lang, mode="offline")
    print(f"[{lang}] heard={text!r} | reply={reply!r} | wav={os.path.basename(out)} | total={time.perf_counter()-t0:.2f}s")

llm = Llama(model_path="track_A/gemma_test/models/gemma-3-1b-it-Q4_K_M.gguf", n_ctx=512, n_threads=2, verbose=False)
t0 = time.perf_counter()
r = llm.create_chat_completion(messages=[{"role":"user","content":"انا زهقانة"}], max_tokens=40)
print("gemma:", r["choices"][0]["message"]["content"].strip(), f"| {time.perf_counter()-t0:.2f}s")
print("FULL OFFLINE PIPELINE OK (network blocked)")
