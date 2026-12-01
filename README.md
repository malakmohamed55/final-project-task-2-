# Wheelchair AI Companion: Arabic/English Voice Assistant (Tracks A and D)

Local (offline-capable) assistant for a wheelchair: speech -> text -> intent -> safety check -> reply -> speech.
**All wheelchair readings are SIMULATED** (DEFAULT_STATE in track_A/wheelchair_core.py). No physical chair or Raspberry Pi was used.

## Architecture
1. STT: faster-whisper (tiny/base/small); Vosk as fallback in the demo app
2. wheelchair_core.py: deterministic intent + safety filter (no LLM in the command/safety path)
3. safety_controller.py: whitelist + emergency-stop validation
4. smalltalk.py: fixed warm replies for everyday talk, plus a guard on LLM output
5. Gemma 3 1B (local GGUF): free chat fallback only
6. TTS: edge_tts (online, nicer) or espeak-ng (offline) via WHEELCHAIR_TTS_MODE

## Setup
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r track_A/requirements.txt
sudo apt-get install -y ffmpeg espeak-ng
# Place Gemma GGUF at track_A/gemma_test/models/gemma-3-1b-it-Q4_K_M.gguf (not in repo)
```

## Run the demo
```bash
WHEELCHAIR_TTS_MODE=offline python track_A/chatbot_app.py   # fully offline voice
WHEELCHAIR_TTS_MODE=online  python track_A/chatbot_app.py   # nicer voice, needs internet
```

## Reproduce results
Run the track_A commands from inside track_A/, the others from the repo root.

| What | Command | Output |
|---|---|---|
| Dev set (tuned) | python eval_core.py | track_A/results/core_eval.csv |
| Holdout 1, 2, 3 | python eval_holdout.py / eval_holdout2.py / eval_holdout3.py | track_A/results/holdout*_eval.csv |
| State + emergency-stop tests | python test_states.py | 13/13 |
| Safety controller unit tests | python safety_controller.py | 16/16 |
| Whisper x noise x prompt (synthetic noise) | python track_D/run_stt_eval.py | track_D/results/stt_eval_*.csv |
| Real recordings (mixed + noisy room) | python track_D/run_real_eval.py and run_real_eval_small.py | track_D/results/real_eval_*.csv |
| Full offline pipeline (network blocked) | python track_A/test_offline_full.py | track_D/results/offline_full_log.txt |

Test sets: track_A/test_set/*.csv. Voice recordings: audio/ (16 kHz mono WAV; .m4a originals converted with ffmpeg).
All result rows: track_A/results.csv.

## Honest limitations
- Simulated state only; no Raspberry Pi 5 or real chair testing.
- Dev set numbers are tuned (not independent). Official unseen numbers: holdout 1 = 87.3%, holdout 2 = 87.7%, holdout 3 (first run) = 66.7%.
- Voice test sets are small (8 clips per condition), single speaker, phone mic.
- Requirements NOT met on this hardware: 95% voice-command accuracy and under 2 s end-to-end reply (Whisper small takes about 3.4 to 4.3 s on 2 cores).
- Free chat with Gemma 1B can be off-topic or formal; mitigated by templates and a guard, not eliminated.
