
import pandas as pd
from jiwer import wer

# Load benchmark dataset
df = pd.read_csv("results/results.csv")

# Calculate WER for each experiment
df["WER"] = df.apply(
    lambda row: wer(
        row["expected_text"],
        row["recognized_text"]
    ),
    axis=1
)

# Calculate average performance
summary = df.groupby(["language", "model"]).agg(
    Average_WER=("WER", "mean"),
    Average_Processing_Time=("processing_time_sec", "mean")
).reset_index()

# Display results
print("\n===== Individual WER Results =====")
print(df[["sample_id", "language", "model", "WER"]])

print("\n===== Model Comparison =====")
print(summary.to_string(index=False))

# Save results
df.to_csv("results/individual_wer.csv", index=False)
summary.to_csv("results/model_comparison.csv", index=False)

print("\nAnalysis completed successfully!")
