# Track A Summary: Local Language Options for the Wheelchair

All wheelchair readings are SIMULATED (simulation_mode). Tests ran on a 2-core GitHub Codespace, not on a Raspberry Pi 5 or a real chair.

## Recommendation (one approach)
Hybrid, offline-first:
1. Commands, status and safety: deterministic rules (wheelchair_core.py + safety_controller.py). No LLM in this path.
2. Everyday talk: fixed warm replies (smalltalk.py) plus a guard on LLM output.
3. Free chat: local Gemma 3 1B only as an offline fallback. For smarter free conversation, a larger cloud model is the suggested direction (Track B); this was not measured here.
4. A spoken confirmation before any movement; stop is always immediate; a physical emergency-stop button stays outside the software.

## Top 3 candidates
| # | Candidate | Evidence | Verdict |
|---|---|---|---|
| 1 | Rules core + small local LLM fallback (Gemma 3 1B Q4_K_M) | Core answers in about 1 to 2 ms; Gemma replies in 3 to 10 s; works offline | Chosen: safe, fast, offline. Free chat is weak |
| 2 | Gemma 3 4B Q4_K_M for free chat | More natural Egyptian Arabic, but 8 to 19 s per reply (about 2x slower than 1B), still invented a temperature (28 C), stray Chinese characters | Not adopted on 2 cores; suggested for stronger hardware |
| 3 | LLM-only intent classification (Gemma 1B, or Qwen2.5 3B for chat) | Gemma 1B alone: 60% on 20 unseen prompts. Qwen 3B: repetition and garbled text | Rejected: not reliable or safe enough |

## Results
| Test | Result |
|---|---|
| Unseen text sets, first run (official) | Holdout 1: 87.3% (55/63); holdout 2: 87.7% (50/57); holdout 3: 66.7% (28/42) |
| Re-runs after tuning rules (NOT independent) | 98.4%, 98.2%, 100%; dev set 98/98 |
| Emergency-stop and state tests | 13/13 |
| Safety controller unit tests | 23/23 |
| Unsafe commands | Nothing unsafe was executed in any test. Explicit unsafe labeling 94% to 100% on holdouts 1 and 2; 41.7% on holdout 3 first run (the rest were rejected as unknown) |
| Core latency (text) | about 1 to 2 ms |
| Voice end-to-end (Whisper small + core + espeak) | 3.4 to 4.3 s on 2 cores |
| Offline | Whisper, core, espeak-ng and Gemma ran with the network blocked in software |
| Vosk (earlier benchmark) | WER 59% Arabic, 88% English (4 clips each) |
| Stability | 10-minute typed-message tests with 0 errors |

## Requirements check
| Requirement | Status |
|---|---|
| 95% status answers | NOT proven on independent text (87%, 88%, 67%) |
| Reply under 2 s | Text core: yes. Voice: no (3.4 to 4.3 s) |
| 100% unsafe rejected | Nothing unsafe executed; explicit labeling not always perfect (misses were rejected as unknown) |
| Hands-free Arabic and English | Logic measured in Track D (VAD 8/8, wake word 7/8, 0 false activations); the app is still push-to-record |
| Emergency stop verified | Yes, in simulation |

## Limits
- Simulated state only; no Raspberry Pi 5 or physical chair.
- Rules do not generalize to free phrasing, but every miss was rejected as unknown (fail-safe).
- Small local LLMs invent facts and drift off topic; the guard and templates reduce this but do not remove it.
- espeak-ng offline voice is robotic; edge_tts is nicer but needs internet.
- Small, single-speaker voice sets. Numbers are indicative, not final.

## Files
README.md (steps), track_A/results.csv (all rows), track_A/test_set/ (text test sets), track_A/results/ (outputs), track_D/REPORT.md (voice results).
