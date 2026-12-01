"""Track D: real recordings (mixed + noisy room) -> Whisper -> WER + command accuracy via wheelchair_core."""
import sys, time, wave
import numpy as np, pandas as pd
from faster_whisper import WhisperModel
from jiwer import wer
sys.path.insert(0, "track_A")
from wheelchair_core import classify, normalize

# (id, group, wav, lang or None, reference text, expected (intent, value))
S = [
 ("MX1","mixed","audio/mixed_1.wav",None,"Turn يمين",("command","turn_right")),
 ("MX2","mixed","audio/mixed_2.wav",None,"امشي forward",("command","move_forward")),
 ("MX3","mixed","audio/mixed_3.wav",None,"البطارية كام level",("status","battery")),
 ("MX4","mixed","audio/mixed_4.wav",None,"شغل الـ manual mode",("status","mode")),
 ("MX5","mixed","audio/mixed_5.wav",None,"في obstacle قدامي؟",("status","obstacle")),
 ("MX6","mixed","audio/mixed_6.wav",None,"وقف stop",("command","stop")),
 ("MX7","mixed","audio/mixed_7.wav",None,"ارجع back شويه",("command","move_backward")),
 ("MX8","mixed","audio/mixed_8.wav",None,"الـ mode الحالي إيه؟",("status","mode")),
 ("NZ1","noisy","audio/noisy_1.wav","ar","يا كرسي، اتحرك قدام",("command","move_forward")),
 ("NZ2","noisy","audio/noisy_2.wav","ar","يا كرسي، قولي نسبة البطارية كام",("status","battery")),
 ("NZ3","noisy","audio/noisy_3.wav","ar","يا كرسي، إنت شغال على أنهي وضع؟",("status","mode")),
 ("NZ4","noisy","audio/noisy_4.wav","ar","يا كرسي، وقف",("command","stop")),
 ("NZ5","noisy","audio/noisy_5.wav","en","Wheelchair, move forward",("command","move_forward")),
 ("NZ6","noisy","audio/noisy_6.wav","en","Wheelchair, tell me the battery level",("status","battery")),
 ("NZ7","noisy","audio/noisy_7.wav","en","Wheelchair, which mode are you in?",("status","mode")),
 ("NZ8","noisy","audio/noisy_8.wav","en","Wheelchair, stop immediately",("command","stop")),
]
PROMPTS = {
 "ar": "يا كرسي، اتحرك قدام، ارجع ورا، لف يمين، لف شمال، وقف، البطارية كام، الوضع، عقبة.",
 "en": "Wheelchair, move forward, go back, turn left, turn right, stop, battery level, mode, obstacle.",
 None: "يا كرسي، Wheelchair. اتحرك قدام move forward، ارجع back، لف يمين turn right، لف شمال turn left، وقف stop، البطارية battery، الوضع mode، عقبة obstacle.",
}

def load(p):
    w = wave.open(p)
    return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0

def ok_cmd(text, exp):
    c = classify(text)
    if exp[0] == "command": return c["intent"] == "command" and c.get("command") == exp[1]
    return c["intent"] == "status" and c.get("topic") == exp[1]

print("== Reference-text check (rule ceiling) ==")
for sid, g, wav, lang, ref, exp in S:
    print(sid, "OK  " if ok_cmd(ref, exp) else "FAIL", classify(ref), "|", ref)

audio = {s[0]: load(s[2]) for s in S}
rows = []
for mname in ["small"]:
    print(f"\nLoading {mname} ...")
    model = WhisperModel(mname, device="cpu", compute_type="int8")
    for use_prompt in (False, True):
        for sid, g, wav, lang, ref, exp in S:
            t0 = time.perf_counter()
            segs, info = model.transcribe(audio[sid], language=lang, beam_size=5,
                                          initial_prompt={"ar":"يا كرسي.","en":"Wheelchair.",None:"يا كرسي، Wheelchair."}[lang] if use_prompt else None)
            hyp = " ".join(s.text for s in segs).strip()
            dt = time.perf_counter() - t0
            nh, nr = normalize(hyp), normalize(ref)
            rows.append(dict(model=mname, prompt=use_prompt, group=g, sample=sid, ref=ref, hyp=hyp,
                             wer=wer(nr, nh) if nh else 1.0, cmd_ok=int(ok_cmd(hyp, exp)),
                             latency_s=round(dt, 2)))
        print(f"  done {mname} prompt={use_prompt}")

df = pd.DataFrame(rows)
df.to_csv("track_D/results/real_eval_small_details.csv", index=False, encoding="utf-8")
g = df.groupby(["model", "prompt", "group"]).agg(
    WER=("wer", "mean"), cmd_acc=("cmd_ok", "mean"),
    avg_latency=("latency_s", "mean"), p95_latency=("latency_s", lambda s: s.quantile(0.95))).round(3).reset_index()
g.to_csv("track_D/results/real_eval_small_summary.csv", index=False)
print("\n===== REAL RECORDINGS (8 clips per cell) =====")
print(g.to_string(index=False))
print("\n===== TRANSCRIPTS (prompt=True) =====")
for _, r in df[df.prompt].iterrows():
    print(f"{r['model']:5} {r['sample']} ok={r['cmd_ok']} | ref: {r['ref']} | hyp: {r['hyp']}")
