
import pandas as pd
import matplotlib.pyplot as plt

# Load model comparison results
df = pd.read_csv("results/model_comparison.csv")

# Plot 1: WER Comparison
plt.figure(figsize=(8, 5))

for language in df["language"].unique():
    language_data = df[df["language"] == language]
    plt.plot(
        language_data["model"],
        language_data["Average_WER"] * 100,
        marker="o",
        label=language
    )

plt.title("Whisper Models - WER Comparison")
plt.xlabel("Whisper Model")
plt.ylabel("Word Error Rate (%)")
plt.ylim(0, 110)
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig("results/wer_comparison.png")
plt.close()

# Plot 2: Processing Time Comparison
plt.figure(figsize=(8, 5))

for language in df["language"].unique():
    language_data = df[df["language"] == language]
    plt.plot(
        language_data["model"],
        language_data["Average_Processing_Time"],
        marker="o",
        label=language
    )

plt.title("Whisper Models - Processing Time Comparison")
plt.xlabel("Whisper Model")
plt.ylabel("Average Processing Time (seconds)")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig("results/processing_time_comparison.png")
plt.close()

print("Both comparison graphs were generated successfully!")
