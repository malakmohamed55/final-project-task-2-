"""Track D: Whisper x noise x prompt -> WER + final command accuracy (voice -> wheelchair_core)."""
import sys, time, wave
import numpy as np, pandas as pd
from faster_whisper import WhisperModel
from jiwer import wer
sys.path.insert(0, "track_A")
from wheelchair_core import classify, normalize

# (id, lang, wav, reference text, expected (intent, value))
SAMPLES = [
 ("AR01","ar","audio/arabic_test.wav","يا كرسي اتحرك قدام",("command","move_forward")),
 ("AR02","ar","audio/arabic_test2.wav","يا كرسي، قولي نسبة البطارية كام",("status","battery")),
 ("AR03","ar","audio/arabic_test3.wav","يا كرسي، اتحرك لورا",("command","move_backward")),
 ("AR04","ar","audio/arabic_test4.wav","يا كرسي، إنت شغال على أنهي وضع؟",("status","mode")),
 ("EN01","en","audio/english_test.wav","Wheelchair, tell me the battery level.",("status","battery")),
 ("EN02","en","audio/english_test2.wav","Wheelchair, move forward.",("command","move_forward")),
 ("EN03","en","audio/english_test3.wav","Wheelchair, tell me which mode you're in.",("status","mode")),
 ("EN04","en","audio/english_test4.wav","Wheelchair, stop immediately!",("command","stop")),
]
PROMPTS = {
 "ar": "يا كرسي، اتحرك قدام، ارجع ورا، لف يمين، لف شمال، وقف، البطارية كام، الوضع، عقبة.",
 "en": "Wheelchair, move forward, go back, turn left, turn right, stop, battery level, mode, obstacle.",
}
MODELS = ["tiny", "base"]
SNRS = [None, 20, 10, 5]          # None = clean
rng = np.random.default_rng(42)   # fixed seed -> reproducible noise

def load(p):
    w = wave.open(p)
    assert w.getframerate() == 16000 and w.getnchannels() == 1
    return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0

def add_noise(x, snr):
    if snr is None: return x
    p = np.mean(x ** 2)
    n = rng.normal(0, np.sqrt(p / (10 ** (snr / 10))), len(x)).astype(np.float32)
    return np.clip(x + n, -1, 1)

def ok_cmd(text, exp):
    c = classify(text)
    if exp[0] == "command": return c["intent"] == "command" and c.get("command") == exp[1]
    return c["intent"] == "status" and c.get("topic") == exp[1]

# Ceiling: does the core understand the reference text itself?
print("== Reference-text check (rule ceiling) ==")
for sid, lang, wav, ref, exp in SAMPLES:
    print(sid, "OK " if ok_cmd(ref, exp) else "FAIL", classify(ref), "|", ref)

audio = {s[0]: load(s[2]) for s in SAMPLES}
rows = []
for mname in MODELS:
    print(f"\nLoading {mname} ..."); t0 = time.time()
    model = WhisperModel(mname, device="cpu", compute_type="int8")
    print(f"loaded in {time.time()-t0:.1f}s")
    for use_prompt in (False, True):
        for snr in SNRS:
            for sid, lang, wav, ref, exp in SAMPLES:
                x = add_noise(audio[sid], snr)
                t0 = time.perf_counter()
                segs, _ = model.transcribe(x, language=lang, beam_size=5,
                                           initial_prompt=PROMPTS[lang] if use_prompt else None)
                hyp = " ".join(s.text for s in segs).strip()
                dt = time.perf_counter() - t0
                nh, nr = normalize(hyp), normalize(ref)
                rows.append(dict(model=mname, prompt=use_prompt, lang=lang,
                                 noise="clean" if snr is None else f"{snr}dB", sample=sid,
                                 ref=ref, hyp=hyp, wer=wer(nr, nh) if nh else 1.0,
                                 cmd_ok=int(ok_cmd(hyp, exp)), latency_s=round(dt, 2)))
            print(f"  done {mname} prompt={use_prompt} snr={snr}")

df = pd.DataFrame(rows)
df.to_csv("track_D/results/stt_eval_details.csv", index=False, encoding="utf-8")
g = df.groupby(["model", "prompt", "lang", "noise"]).agg(
    WER=("wer", "mean"), cmd_acc=("cmd_ok", "mean"), avg_latency=("latency_s", "mean")).round(3).reset_index()
g.to_csv("track_D/results/stt_eval_summary.csv", index=False)
o = df.groupby(["model", "prompt", "noise"]).agg(
    WER=("wer", "mean"), cmd_acc=("cmd_ok", "mean"),
    avg_latency=("latency_s", "mean"), p95_latency=("latency_s", lambda s: s.quantile(0.95))).round(3).reset_index()
o.to_csv("track_D/results/stt_eval_overall.csv", index=False)
print("\n===== OVERALL (Arabic+English, 8 clips per cell) =====")
print(o.to_string(index=False))
print("\n===== BY LANGUAGE =====")
print(g.to_string(index=False))
