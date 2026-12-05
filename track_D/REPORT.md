# Track D – Speech Recognition Dataset and Experimental Report

## 1. Objective

The objective of Track D is to evaluate speech recognition models for Arabic and English wheelchair voice commands under clean, mixed-language, and noisy recording conditions.

The experiments compare:
- Whisper Tiny
- Whisper Base
- Whisper Small

The evaluation considers:
- Word Error Rate (WER)
- Command Accuracy
- Average Processing Latency
- P95 Latency, where available
- The effect of using a recognition prompt

## 2. Dataset Description

The dataset contains 24 unique audio recordings:

| Dataset group | Samples | IDs |
|---|---:|---|
| Arabic | 4 | AR01–AR04 |
| English | 4 | EN01–EN04 |
| Mixed-language | 8 | MX1–MX8 |
| Noisy | 8 | NZ1–NZ8 |
| **Total** | **24** | |

The Arabic and English recordings were evaluated under four noise conditions:
- Clean
- 5 dB
- 10 dB
- 20 dB

The mixed-language and noisy recordings were evaluated using Base, Tiny, and Small models. Base and Tiny were tested with and without the prompt setting. Small was also tested with and without the prompt setting.

Repeated model runs and noise conditions are evaluations of the same recordings, not additional unique audio samples.

## 3. Evaluation Metrics

### Word Error Rate (WER)

WER measures the difference between the reference transcription and the recognized transcription.

WER = (Substitutions + Deletions + Insertions) / Number of Reference Words

Lower WER indicates better transcription similarity.

WER can exceed 1.0 (100%) when insertions are numerous. It is not a percentage accuracy score and should not be interpreted as one.

### Command Accuracy

Command Accuracy measures the proportion of evaluated commands correctly recognized according to the expected command.

It is reported separately from WER because a transcription can contain word errors while still expressing the correct command, or appear similar while producing an incorrect command.

### Processing Latency

Average latency measures the average processing time per recording. P95 latency represents the 95th percentile when available.

### Prompt Setting

The `prompt` column indicates whether the prompt setting was enabled (`True`) or disabled (`False`) during the experiment.

## 4. Original Arabic and English Benchmark

The original benchmark tested 8 recordings using Whisper Base and Tiny, producing 16 model executions.

| Language | Model | Average WER | Average Processing Time |
|---|---|---:|---:|
| Arabic | Base | 86.01% | 3.24 s |
| Arabic | Tiny | 83.93% | 1.72 s |
| English | Base | 55.95% | 2.36 s |
| English | Tiny | 100.00% | 1.34 s |

### Analysis

- Tiny was faster than Base in both languages.
- Tiny achieved slightly lower WER than Base on the original Arabic samples.
- Base achieved lower WER than Tiny on the original English samples.
- These results are preliminary because the original benchmark contains only four recordings per language.

## 5. Mixed and Noisy Evaluation: Base and Tiny

The detailed evaluation contains 64 rows: 8 mixed samples and 8 noisy samples evaluated with two models and two prompt settings.

### Results

| Model | Prompt | Group | WER | Command Accuracy | Avg Latency | P95 Latency |
|---|---|---|---:|---:|---:|---:|
| Base | No | Mixed | 83.3% | 12.5% | 1.992 s | 2.062 s |
| Base | No | Noisy | 108.6% | 25.0% | 2.452 s | 4.510 s |
| Base | Yes | Mixed | 84.4% | 25.0% | 1.929 s | 2.015 s |
| Base | Yes | Noisy | 78.0% | 62.5% | 6.964 s | 16.939 s |
| Tiny | No | Mixed | 120.8% | 12.5% | 1.430 s | 2.183 s |
| Tiny | No | Noisy | 121.1% | 12.5% | 1.808 s | 2.987 s |
| Tiny | Yes | Mixed | 128.1% | 37.5% | 1.030 s | 1.672 s |
| Tiny | Yes | Noisy | 87.8% | 25.0% | 1.162 s | 3.575 s |

### Analysis

- Base with prompt achieved the highest command accuracy on the noisy group (62.5%).
- Tiny with prompt achieved the lowest average latency on the mixed group (1.030 s).
- Prompting improved some command accuracy results, but did not improve every WER or latency result.
- Base with prompt on noisy samples had a high P95 latency of 16.939 seconds, so its average latency alone does not represent its worst-case response time.

## 6. Mixed and Noisy Evaluation: Small

The Small model evaluation contains 32 rows: 8 mixed samples and 8 noisy samples, each tested with and without the prompt setting.

| Model | Prompt | Group | WER | Command Accuracy | Avg Latency | P95 Latency |
|---|---|---|---:|---:|---:|---:|
| Small | No | Mixed | 78.1% | 12.5% | 6.248 s | 6.310 s |
| Small | No | Noisy | 110.0% | 25.0% | 4.251 s | 7.628 s |
| Small | Yes | Mixed | 71.9% | 25.0% | 6.144 s | 6.348 s |
| Small | Yes | Noisy | 42.6% | 37.5% | 3.348 s | 3.727 s |

### Analysis

- Small with prompt achieved the lowest WER in the noisy group (42.6%) among the reported mixed/noisy model configurations.
- Its command accuracy in that group was 37.5%.
- Small was slower than Tiny in these experiments.
- Better transcription similarity does not automatically mean safe or correct wheelchair command execution.

## 7. Arabic and English Evaluation Under Different Noise Conditions

The STT evaluation contains 128 result rows:
- 4 Arabic recordings
- 4 English recordings
- 4 noise conditions
- 2 models
- 2 prompt settings

The following table reports WER, command accuracy, and average latency for each condition.

| Model | Prompt | Language | Noise | WER | Command Accuracy | Avg Latency |
|---|---|---|---|---:|---:|---:|
| Base | No | Arabic | 10 dB | 96.4% | 0% | 3.435 s |
| Base | No | Arabic | 20 dB | 88.1% | 25% | 1.275 s |
| Base | No | Arabic | 5 dB | 96.4% | 0% | 3.622 s |
| Base | No | Arabic | Clean | 92.3% | 25% | 1.362 s |
| Base | No | English | 10 dB | 80.2% | 75% | 1.822 s |
| Base | No | English | 20 dB | 78.1% | 100% | 1.852 s |
| Base | No | English | 5 dB | 76.0% | 50% | 1.700 s |
| Base | No | English | Clean | 38.5% | 100% | 1.775 s |
| Base | Yes | Arabic | 10 dB | 33.0% | 50% | 2.045 s |
| Base | Yes | Arabic | 20 dB | 61.6% | 25% | 7.528 s |
| Base | Yes | Arabic | 5 dB | 40.8% | 50% | 5.192 s |
| Base | Yes | Arabic | Clean | 28.9% | 50% | 1.472 s |
| Base | Yes | English | 10 dB | 49.0% | 100% | 7.038 s |
| Base | Yes | English | 20 dB | 57.3% | 100% | 4.642 s |
| Base | Yes | English | 5 dB | 24.0% | 75% | 1.865 s |
| Base | Yes | English | Clean | 3.1% | 100% | 3.065 s |
| Tiny | No | Arabic | 10 dB | 70.5% | 50% | 2.105 s |
| Tiny | No | Arabic | 20 dB | 88.1% | 0% | 2.282 s |
| Tiny | No | Arabic | 5 dB | 89.3% | 25% | 2.668 s |
| Tiny | No | Arabic | Clean | 81.8% | 25% | 1.230 s |
| Tiny | No | English | 10 dB | 99.0% | 75% | 0.922 s |
| Tiny | No | English | 20 dB | 149.0% | 50% | 1.217 s |
| Tiny | No | English | 5 dB | 119.8% | 50% | 1.115 s |
| Tiny | No | English | Clean | 90.6% | 75% | 1.370 s |
| Tiny | Yes | Arabic | 10 dB | 46.1% | 100% | 1.037 s |
| Tiny | Yes | Arabic | 20 dB | 25.3% | 75% | 0.650 s |
| Tiny | Yes | Arabic | 5 dB | 54.5% | 50% | 0.665 s |
| Tiny | Yes | Arabic | Clean | 28.9% | 50% | 0.720 s |
| Tiny | Yes | English | 10 dB | 35.4% | 100% | 1.220 s |
| Tiny | Yes | English | 20 dB | 24.0% | 100% | 1.212 s |
| Tiny | Yes | English | 5 dB | 44.8% | 75% | 2.333 s |
| Tiny | Yes | English | Clean | 3.1% | 100% | 2.018 s |

### Analysis

- The prompt setting improved several Arabic and English WER results.
- Tiny with prompt achieved 100% command accuracy in some English and Arabic noise conditions, but not all.
- Base with prompt achieved 100% command accuracy in several English conditions.
- Results vary significantly by language, noise level, and prompt setting.
- These per-condition results are based on four recordings per language and should not be generalized to all speakers or environments.

## 8. Overall Findings

1. No single model was consistently best across all languages and recording conditions.
2. Tiny generally offered lower processing latency, especially in the mixed/noisy evaluation.
3. Small with prompt produced the lowest reported WER in the noisy group, but its command accuracy remained below the required target.
4. Prompting sometimes improved recognition, but could also increase latency substantially.
5. The results show that speech recognition quality and command correctness must be evaluated separately.

## 9. Requirements and Limitations

The project target includes at least 95% correct status/command responses and a response time below two seconds.

The current Track D results do not demonstrate that these targets have been achieved:
- Command accuracy is below 95% in the reported mixed/noisy experiments.
- Some configurations have average or P95 latency above two seconds.
- WER is high in several conditions.
- No physical wheelchair or Raspberry Pi 5 evaluation was performed.
- These experiments evaluate recorded audio, not continuous live microphone operation.
- A successful transcription does not prove that a command is safe to execute.

All results should be treated as software-level experiments on the available computing environment. Hardware integration and real-world validation remain pending.

## 10. Output Files

| File | Description |
|---|---|
| `results/results.csv` | Original benchmark results |
| `results/individual_wer.csv` | Individual WER results from the original benchmark |
| `results/model_comparison.csv` | Original Tiny/Base comparison |
| `results/real_eval_details.csv` | Detailed Base/Tiny mixed and noisy results |
| `results/real_eval_summary.csv` | Base/Tiny mixed and noisy summary |
| `results/real_eval_small_details.csv` | Detailed Small mixed and noisy results |
| `results/real_eval_small_summary.csv` | Small mixed and noisy summary |
| `results/stt_eval_details.csv` | Detailed Arabic/English noise evaluation |
| `results/stt_eval_summary.csv` | Arabic/English noise evaluation summary |
| `results/analyze_results.py` | Original benchmark analysis script |
| `results/visualize_results.py` | Original benchmark visualization script |
| `results/wer_comparison.png` | Original WER comparison graph |
| `results/processing_time_comparison.png` | Processing-time comparison graph |
| `results/accuracy_vs_speed.png` | WER-derived score versus processing-time graph |
| `run_real_eval.py` | Base/Tiny mixed and noisy evaluation script |
| `run_real_eval_small.py` | Small mixed and noisy evaluation script |
| `run_stt_eval.py` | Arabic/English noise evaluation script |

## 11. Conclusion

Track D has expanded from an initial 8-recording benchmark to a 24-recording dataset covering Arabic, English, mixed-language, and noisy audio.

The experiments compare Whisper Tiny, Base, and Small under different prompt and noise conditions. The results reveal trade-offs between WER, command accuracy, and processing latency.

No model has yet demonstrated that it meets the project's 95% command-accuracy target across the tested conditions. Further improvements and validation are required before selecting a model for real wheelchair deployment.

The experiments provide a reproducible software-level comparison, but they do not replace Raspberry Pi 5, microphone, speaker, or physical wheelchair testing.

### Additional limitations (added before review)
- Hands-free operation (wake word / voice activity detection) was not implemented or tested; the demo uses push-to-record.
- The full command-word prompt caused hallucinated commands with Whisper Tiny and Base on real recordings (for example, "stop immediately" was transcribed as "move forward, go back"). Those configurations were rejected for safety. Whisper Small was tested with a light prompt (assistant name only), so its result is not directly comparable to the full-prompt results.
- The clean-audio improvement from the command prompt (WER 0.86 to 0.16) was measured on the same phrases that appear in the prompt, so it is optimistic.
- Recordings come from a single speaker with a phone microphone (8 clips per condition); results are indicative, not final.
- The offline pipeline test ran with network access blocked in software on a connected machine, not on a disconnected device.

## 12. Comparison with Published Results

Published figures (Radford et al., 2022, Common Voice 9 WER): Arabic tiny 90.9%, base 84.4%, small 66.4%; English tiny 28.8%, base 21.9%, small 14.5%.

Our results: Arabic tiny 83.9% and base 86.0%, consistent with the published figures, so small Whisper models are weak on Arabic in general. English tiny 100% and base 56% (4 clips) are worse than published, likely because of the tiny sample and short commands. Mixed Arabic/English speech and real room noise have no directly comparable published figure.

Caveat: published numbers use clean benchmarks; ours are one speaker with a phone microphone, so the comparison is indicative only.

## 13. Speed Optimization Attempt (beam_size=1, VAD filter)

Whisper tiny/base/small were re-run on the 16 real recordings with beam_size=1 and with/without the VAD filter (light prompt). P95 latency stayed above 2 s in every useful configuration (tiny 3.1-4.7 s, base 2.0-6.3 s, small 3.5 s noisy and 10.7-11.7 s mixed). The only configuration near 2 s (base, mixed) had 12.5% command accuracy. Best accuracy was small on the noisy group (50%, one clip more than the earlier run, so within noise on 8 clips). VAD made no clear difference. Conclusion: the under-2-second target is not met on a 2-core CPU; testing on target hardware (Raspberry Pi 5 or a GPU) is required.

## 14. Hands-Free Evaluation (VAD + Wake Word, offline simulation)

Logic was tested on recorded clips with Whisper small (beam_size=1) and the Silero VAD bundled with faster-whisper. Wake words: "يا كرسي" / "Wheelchair" (fuzzy match on the transcript).

| Test | Result |
|---|---|
| VAD detects speech in noisy-room clips | 8 / 8 |
| Wake word activated when present | 7 / 8 |
| False wake activation on speech without wake word (mixed clips) | 0 / 8 |
| VAD false alarms on synthetic silence and white noise | 0 / 4 |
| Wake false activation on silence and noise | 0 / 4 |

The one miss (noisy_4) was an Arabic wake word transcribed as "Ya kursiva!", a Whisper small error rather than a VAD error.

Limits: 20 clips, one speaker, synthetic silence and noise, no continuous live microphone, and wake detection depends on STT text (slow, 3 to 7 s). A dedicated wake-word engine (for example openWakeWord or Porcupine) is recommended for the chair. The demo app still uses push-to-record, so full hands-free operation is NOT implemented; only its logic was measured.

## 15. Additional Output Files (added after Section 10)

| File | Description |
|---|---|
| run_stt_eval.py | Whisper x synthetic noise (20/10/5 dB) x prompt evaluation |
| run_real_eval.py | Real recordings (mixed + noisy room), Whisper tiny and base |
| run_real_eval_small.py | Real recordings, Whisper small with light prompt |
| run_fast_eval.py | Speed experiment (beam_size=1, VAD filter), all three models |
| run_handsfree_eval.py | VAD and wake-word evaluation on recordings |
| visualize_real.py | Charts for the real-recording results |
| results/stt_eval_*.csv, stt_eval_log.txt | Synthetic-noise results |
| results/real_eval_*.csv, real_eval_small_*.csv and logs | Real-recording results |
| results/fast_eval_*.csv, fast_eval_log.txt | Speed-experiment results |
| results/handsfree_eval.csv, handsfree_log.txt | Hands-free results |
| results/offline_full_log.txt | Full pipeline run with the network blocked |
| results/real_accuracy_mixed.png, real_accuracy_noisy.png | Command accuracy charts (target line 95%) |
| results/real_latency_mixed.png, real_latency_noisy.png | P95 latency charts (target line 2 s) |
| ../audio/mixed_1..8, noisy_1..8 (.m4a and .wav) | Own recordings: mixed-language and noisy-room (32 files) |
| ../track_A/chatbot_app.py | Own prototype (Gradio app, simulation mode) |

Note: the charts in Section 6 files named wer_comparison.png, processing_time_comparison.png and accuracy_vs_speed.png belong to the first benchmark (8 clips, Tiny and Base only). The real_* charts above reflect the later experiments.
