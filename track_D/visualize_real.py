import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

d = "/workspaces/final-project-task-2-/track_D/results/"
a = pd.read_csv(d + "real_eval_summary.csv")
b = pd.read_csv(d + "real_eval_small_summary.csv")
df = pd.concat([a, b], ignore_index=True)
df["label"] = df["model"] + df["prompt"].map({True: " +prompt", False: " no prompt"})

for group in ["mixed", "noisy"]:
    g = df[df["group"] == group]
    plt.figure(figsize=(9, 4))
    plt.bar(g["label"], g["cmd_acc"] * 100, color="#4C78A8")
    plt.axhline(95, color="red", linestyle="--", label="Target 95%")
    plt.ylabel("Command accuracy (%)")
    plt.title("Command accuracy, real recordings: " + group + " (8 clips each)")
    plt.xticks(rotation=30, ha="right")
    plt.legend()
    plt.tight_layout()
    plt.savefig(d + "real_accuracy_" + group + ".png", dpi=120)
    plt.close()

    plt.figure(figsize=(9, 4))
    plt.bar(g["label"], g["p95_latency"], color="#F58518")
    plt.axhline(2, color="red", linestyle="--", label="Target 2 s")
    plt.ylabel("P95 latency (s)")
    plt.title("P95 latency, real recordings: " + group)
    plt.xticks(rotation=30, ha="right")
    plt.legend()
    plt.tight_layout()
    plt.savefig(d + "real_latency_" + group + ".png", dpi=120)
    plt.close()

print("charts saved")
