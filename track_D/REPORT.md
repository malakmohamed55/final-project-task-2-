# Track D – Whisper Dataset and Experimental Results

## 1. Objective

The objective of this experiment is to evaluate Whisper Tiny and Whisper Base for recognizing voice commands in Arabic and English.

The evaluation focuses on:
- Word Error Rate (WER)
- Average Processing Time

## 2. Dataset Description

The benchmark dataset contains 8 audio samples:
- 4 Arabic recordings.
- 4 English recordings.

Each recording was tested using both Whisper Tiny and Whisper Base, resulting in 16 model executions.

The tested command categories include:
- Move Forward
- Move Backward
- Battery Level
- Current Mode
- Emergency Stop

## 3. Evaluation Metrics

### Word Error Rate (WER)

WER measures the difference between the expected transcription and the recognized text.

WER = (Substitutions + Deletions + Insertions) / Number of Reference Words

A lower WER indicates better transcription performance.

### Processing Time

Processing time measures how long the model takes to process an audio recording. Lower values indicate faster processing.

### WER-Derived Score

For visualization only, a derived score was calculated as:

WER-Derived Score = (1 - WER) × 100

This is a mathematical transformation of WER, not a true command accuracy or intent recognition metric.

## 4. Experimental Results

| Language | Model | Average WER | Average Processing Time |
|---|---|---:|---:|
| Arabic | Base | 86.01% | 3.24 s |
| Arabic | Tiny | 83.93% | 1.72 s |
| English | Base | 55.95% | 2.36 s |
| English | Tiny | 100.00% | 1.34 s |

## 5. Results Analysis

### Arabic Results

Whisper Tiny achieved a slightly lower WER than Whisper Base:
- Tiny: 83.93%
- Base: 86.01%

Tiny was also faster, with an average processing time of 1.72 seconds compared to 3.24 seconds for Base.

### English Results

Whisper Base achieved a lower WER than Whisper Tiny:
- Base: 55.95%
- Tiny: 100.00%

However, Tiny was faster:
- Tiny: 1.34 seconds
- Base: 2.36 seconds

## 6. Visualizations

The following graphs summarize the experimental results:

- `results/wer_comparison.png`
- `results/processing_time_comparison.png`
- `results/accuracy_vs_speed.png`

The accuracy-versus-speed visualization uses the WER-derived score described above. It must not be interpreted as actual command accuracy.

## 7. Discussion

The preliminary results reveal a trade-off between recognition performance and processing speed.

Whisper Tiny was faster in both languages. However, Whisper Base performed better on the English samples, while Tiny achieved a slightly lower WER on the Arabic samples.

Neither model can be considered the best choice for all tested conditions based on this small dataset.

## 8. Limitations

The current benchmark is preliminary and contains only four recordings per language.

The results may be affected by individual speakers, pronunciation, recording conditions, background noise, and microphone quality.

Mixed-language utterances and controlled noisy-room conditions were not evaluated in this benchmark.

Further experiments with a larger and more diverse dataset are required.

The current WER results measure transcription similarity only. They do not prove that wheelchair commands can be executed safely.

The tests were not conducted on a Raspberry Pi 5 or a physical wheelchair.

## 9. Conclusion

Whisper Tiny demonstrated lower processing time for both Arabic and English.

Whisper Base achieved better English transcription results, while Whisper Tiny achieved slightly better Arabic results.

Additional testing is required before selecting a final speech recognition model for the voice-controlled wheelchair system.

## 10. Output Files

| File | Description |
|---|---|
| `results.csv` | Original benchmark dataset |
| `individual_wer.csv` | WER for individual experiments |
| `model_comparison.csv` | Average model comparison |
| `analyze_results.py` | WER calculation and result analysis |
| `visualize_results.py` | Graph generation script |
| `wer_comparison.png` | WER comparison graph |
| `processing_time_comparison.png` | Processing time comparison graph |
| `accuracy_vs_speed.png` | WER-derived score versus processing time graph |