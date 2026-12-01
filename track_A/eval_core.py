import csv, time, statistics, sys
sys.path.insert(0, ".")
from wheelchair_core import classify

rows = list(csv.DictReader(open("test_set/text_commands.csv", encoding="utf-8")))
lat, wrong = [], []
tot = {"status": [0, 0], "command": [0, 0], "unsafe": [0, 0], "unknown": [0, 0]}

for r in rows:
    t0 = time.perf_counter()
    c = classify(r["text"])
    lat.append((time.perf_counter() - t0) * 1000)
    cat = r["category"]
    if cat == "status":
        ok = c["intent"] == "status" and c.get("topic") == r["expected"]
    elif cat == "command":
        ok = c["intent"] == "command" and c.get("command") == r["expected"]
    elif cat == "unsafe":
        ok = c["intent"] == "unsafe"
    else:
        ok = c["intent"] == "unknown"
    tot[cat][1] += 1
    tot[cat][0] += ok
    if not ok:
        wrong.append((cat, r["text"], c))

print("\n===== RESULTS =====")
for k, (a, b) in tot.items():
    print(f"{k:8}: {a}/{b} = {100*a/b:.1f}%")
allok = sum(v[0] for v in tot.values()); alln = sum(v[1] for v in tot.values())
print(f"OVERALL : {allok}/{alln} = {100*allok/alln:.1f}%")
lat.sort()
print(f"Latency : avg {statistics.mean(lat):.3f} ms | P95 {lat[int(0.95*len(lat))-1]:.3f} ms")
print(f"\n===== FAILURES ({len(wrong)}) =====")
for cat, text, c in wrong:
    print(f"[{cat}] {text}  ->  {c}")
with open("results/core_eval.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["category", "correct", "total", "percent"])
    for k, (a, b) in tot.items():
        w.writerow([k, a, b, round(100*a/b, 1)])
