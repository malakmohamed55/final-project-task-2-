import sys, wave, difflib
import numpy as np, pandas as pd
from faster_whisper import WhisperModel
from faster_whisper.vad import get_speech_timestamps
sys.path.insert(0, "/workspaces/final-project-task-2-/track_A")
from wheelchair_core import normalize

A = "/workspaces/final-project-task-2-/audio/"

def load(p):
    w = wave.open(p)
    return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0

WAKE = ["يا كرسي", "كرسي", "wheelchair", "wheel chair"]

def wake_hit(text):
    t = normalize(text)
    toks = t.split()
    for w in WAKE:
        w = normalize(w)
        if w in t:
            return True
        for tk in toks:
            if len(tk) >= 5 and difflib.SequenceMatcher(None, w.replace(" ", ""), tk).ratio() >= 0.8:
                return True
    return False

rng = np.random.default_rng(1)
clips = []
for i in range(1, 9):
    clips.append(("noisy_%d" % i, "should_wake", load(A + "noisy_%d.wav" % i)))
for i in range(1, 9):
    clips.append(("mixed_%d" % i, "no_wake", load(A + "mixed_%d.wav" % i)))
clips.append(("silence_1", "no_speech", np.zeros(48000, dtype=np.float32)))
clips.append(("silence_2", "no_speech", np.zeros(48000, dtype=np.float32)))
clips.append(("noise_low", "no_speech", rng.normal(0, 0.005, 48000).astype(np.float32)))
clips.append(("noise_high", "no_speech", rng.normal(0, 0.05, 48000).astype(np.float32)))

model = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=2)
rows = []
for name, kind, x in clips:
    ts = get_speech_timestamps(x)
    speech = len(ts) > 0
    heard, wake = "", False
    if speech:
        lang = "en" if name in ("noisy_5", "noisy_6", "noisy_7", "noisy_8") else None
        segs, _ = model.transcribe(x, language=lang, beam_size=1, initial_prompt="يا كرسي، Wheelchair.")
        heard = " ".join(s.text for s in segs).strip()
        wake = wake_hit(heard)
    rows.append(dict(clip=name, kind=kind, vad_speech=speech, wake=wake, heard=heard))
    print(name, kind, "VAD:", speech, "WAKE:", wake, "|", heard, flush=True)

df = pd.DataFrame(rows)
df.to_csv("/workspaces/final-project-task-2-/track_D/results/handsfree_eval.csv", index=False, encoding="utf-8")
sw = df[df.kind == "should_wake"]
nw = df[df.kind == "no_wake"]
ns = df[df.kind == "no_speech"]
print("")
print("== SUMMARY ==")
print("VAD detects speech (noisy, 8):", int(sw.vad_speech.sum()), "/ 8")
print("Wake word activated (should wake, 8):", int(sw.wake.sum()), "/ 8")
print("False activation on speech without wake word (mixed, 8):", int(nw.wake.sum()), "/ 8")
print("VAD false alarms on silence/noise (4):", int(ns.vad_speech.sum()), "/ 4")
print("Wake false activation on silence/noise (4):", int(ns.wake.sum()), "/ 4")
