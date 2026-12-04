import sys, time, wave
import numpy as np, pandas as pd
from faster_whisper import WhisperModel
sys.path.insert(0, "/workspaces/final-project-task-2-/track_A")
from wheelchair_core import classify, normalize
from jiwer import wer

S = [
 ("MX1","mixed",None,"Turn يمين",("command","turn_right")),
 ("MX2","mixed",None,"امشي forward",("command","move_forward")),
 ("MX3","mixed",None,"البطارية كام level",("status","battery")),
 ("MX4","mixed",None,"شغل الـ manual mode",("status","mode")),
 ("MX5","mixed",None,"في obstacle قدامي؟",("status","obstacle")),
 ("MX6","mixed",None,"وقف stop",("command","stop")),
 ("MX7","mixed",None,"ارجع back شويه",("command","move_backward")),
 ("MX8","mixed",None,"الـ mode الحالي إيه؟",("status","mode")),
 ("NZ1","noisy","ar","يا كرسي، اتحرك قدام",("command","move_forward")),
 ("NZ2","noisy","ar","يا كرسي، قولي نسبة البطارية كام",("status","battery")),
 ("NZ3","noisy","ar","يا كرسي، إنت شغال على أنهي وضع؟",("status","mode")),
 ("NZ4","noisy","ar","يا كرسي، وقف",("command","stop")),
 ("NZ5","noisy","en","Wheelchair, move forward",("command","move_forward")),
 ("NZ6","noisy","en","Wheelchair, tell me the battery level",("status","battery")),
 ("NZ7","noisy","en","Wheelchair, which mode are you in?",("status","mode")),
 ("NZ8","noisy","en","Wheelchair, stop immediately",("command","stop")),
]
HINT = {"ar": "يا كرسي.", "en": "Wheelchair.", None: "يا كرسي، Wheelchair."}

def load(p):
    w = wave.open(p)
    return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0

def ok(text, exp):
    c = classify(text)
    if exp[0] == "command":
        return c["intent"] == "command" and c.get("command") == exp[1]
    return c["intent"] == "status" and c.get("topic") == exp[1]

audio = {}
for sid, g, lang, ref, exp in S:
    name = ("mixed_" + sid[2:]) if g == "mixed" else ("noisy_" + sid[2:])
    audio[sid] = load("/workspaces/final-project-task-2-/audio/" + name + ".wav")

rows = []
for m in ["tiny", "base", "small"]:
    model = WhisperModel(m, device="cpu", compute_type="int8", cpu_threads=2)
    model.transcribe(audio["MX1"], language="ar", beam_size=1)
    for vad in (False, True):
        for sid, g, lang, ref, exp in S:
            t0 = time.perf_counter()
            segs, _ = model.transcribe(audio[sid], language=lang, beam_size=1,
                                       vad_filter=vad, initial_prompt=HINT[lang])
            hyp = " ".join(x.text for x in segs).strip()
            dt = time.perf_counter() - t0
            nh = normalize(hyp)
            rows.append(dict(model=m, vad=vad, group=g, sample=sid, ref=ref, hyp=hyp,
                             wer=wer(normalize(ref), nh) if nh else 1.0,
                             cmd_ok=int(ok(hyp, exp)), latency_s=round(dt, 2)))
        print("done", m, "vad=", vad, flush=True)

df = pd.DataFrame(rows)
df.to_csv("/workspaces/final-project-task-2-/track_D/results/fast_eval_details.csv", index=False, encoding="utf-8")
g = df.groupby(["model", "vad", "group"]).agg(
    WER=("wer", "mean"), cmd_acc=("cmd_ok", "mean"),
    avg_latency=("latency_s", "mean"),
    p95_latency=("latency_s", lambda s: s.quantile(0.95))).round(3).reset_index()
g.to_csv("/workspaces/final-project-task-2-/track_D/results/fast_eval_summary.csv", index=False)
print(g.to_string(index=False))
