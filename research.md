# Track A — On-Device Language Models Research

## Project objective

Identify practical on-device speech and language models for a wheelchair voice assistant that supports Arabic and English, can work without an internet connection, and can be evaluated for accuracy, latency, and resource use.

The voice pipeline has separate components:

1. **Speech-to-Text (STT):** converts microphone audio into text.
2. **Language understanding / intent recognition (LLM or rules):** determines what the user means.
3. **Safety controller:** independently validates the requested action before it reaches the wheelchair.
4. **Text-to-Speech (TTS):** speaks the response.

An LLM must never directly control motors. The safety controller should allow only explicitly approved commands and enforce obstacle, mode, speed, fault, and emergency-stop rules. Battery, mode, and obstacle status must come from the actual controller/sensors rather than being guessed by a language model.

## 1. OpenAI Whisper — Speech-to-Text

Whisper is a multilingual automatic speech recognition model. The standard `tiny`, `base`, and `small` checkpoints support multilingual transcription, including Arabic and English. The `.en` checkpoints are English-only and should not be selected for a bilingual Arabic/English project.

| Model | Parameters | Arabic | English | Offline after download |
|---|---:|---|---|---|
| Whisper Tiny | 39 million | Yes | Yes | Yes |
| Whisper Base | 74 million | Yes | Yes | Yes |
| Whisper Small | 244 million | Yes | Yes | Yes |

**Notes**
- The parameter count is not the same as the model file size in MB.
- Larger models may improve recognition but generally require more compute and memory.
- Published speed and memory figures from a particular GPU are not Raspberry Pi 5 measurements.
- We must measure command recognition accuracy and latency on the actual target hardware and with our own Egyptian Arabic / English recordings.

Official sources:
- Whisper repository and model table: https://github.com/openai/whisper
- Whisper README: https://github.com/openai/whisper/blob/main/README.md

## 2. Vosk — Speech-to-Text

Vosk is an offline speech-recognition toolkit with downloadable language-specific models. The Arabic and English models are separate, so the application needs a language-selection strategy or separate recognition paths.

| Model | Published download size | Language | Offline after download |
|---|---:|---|---|
| `vosk-model-ar-mgb2-0.4` | approximately 318 MB | Arabic | Yes |
| `vosk-model-small-en-us-0.15` | approximately 40 MB | English (US) | Yes |

**Notes**
- The sizes above are the published model download sizes and may change with model updates.
- Vosk publishes benchmark information for individual models. Those figures belong to their stated datasets and test conditions; they are not results from our wheelchair command test set.
- A published WER value must not be described as our project's accuracy or as proof that the 95% target has been reached.
- Vosk's documentation describes lightweight models as suitable for devices such as Raspberry Pi, but the exact model must still be measured on our target Pi.

Official sources:
- Vosk model list: https://alphacephei.com/vosk/models
- Vosk documentation: https://alphacephei.com/vosk/

## 3. Google Gemma 3 — Language Understanding

Gemma 3 is a family of open-weight models from Google DeepMind. It can be used for text understanding and response generation. Gemma is not an STT model: it does not replace Whisper or Vosk in the audio-to-text stage.

Candidate sizes for investigation:

| Model | Parameters | Intended role | Arabic / English |
|---|---:|---|---|
| Gemma 3 1B | 1 billion | Smaller text model | Supported at family level; project performance untested |
| Gemma 3 4B | 4 billion | Larger multimodal model | Supported at family level; project performance untested |

**Notes**
- Google documents support for more than 140 languages across Gemma 3.
- General language support does not guarantee strong Egyptian Arabic dialect recognition or reliable wheelchair intent classification.
- Local use requires downloading model weights and a compatible inference runtime.
- Actual feasibility on Raspberry Pi 5 (RAM, speed, thermal behavior) has not yet been established. Quantization and runtime choices can affect resource use.

Official sources:
- Gemma 3 overview: https://deepmind.google/models/gemma/gemma-3/
- Gemma 3 model documentation: https://ai.google.dev/gemma/docs/core/model_card_3

## 4. Initial comparison

| Model | Type | Size | Arabic | English | Offline |
|---|---|---:|---|---|---|
| Whisper Tiny | STT | 39M parameters | Yes | Yes | Yes |
| Whisper Base | STT | 74M parameters | Yes | Yes | Yes |
| Whisper Small | STT | 244M parameters | Yes | Yes | Yes |
| Vosk Arabic | STT | ~318 MB download | Yes | No | Yes |
| Vosk English small | STT | ~40 MB download | No | Yes (US) | Yes |
| Gemma 3 1B | LLM | 1B parameters | Supported* | Supported* | Yes, with local runtime* |
| Gemma 3 4B | LLM | 4B parameters | Supported* | Supported* | Yes, with local runtime* |

`*` Supported at the model-family/documentation level; actual task performance and target-device feasibility remain untested.

## 5. Preliminary shortlist (not a final winner)

1. **Whisper Tiny:** useful first bilingual STT baseline because it is the smallest of the selected Whisper checkpoints.
2. **Whisper Base:** compare accuracy/latency trade-offs against Tiny.
3. **Vosk Arabic and English:** compare a lightweight, offline, language-specific alternative.
4. **Gemma 3 1B:** investigate local intent understanding, subject to hardware feasibility.
5. **Gemma 3 4B:** larger comparison candidate if available hardware can run it.

This is a research shortlist only. No model has been tested for this project yet, so no measured accuracy, latency, CPU, RAM, or final recommendation is claimed.

## 6. Required project tests

Use the same bilingual command set and recording conditions for every candidate. Record at least:
- Arabic, English, and mixed-language commands.
- Quiet and noisy-room recordings.
- STT transcription quality (WER where applicable).
- Intent / command-to-action accuracy.
- Average and P95 command-to-response latency.
- CPU, RAM, model size, and offline behavior.
- Reliability during a continuous 10-minute run.
- Unsafe-command rejection and emergency-stop non-bypass tests.

**Safety requirement:** all model outputs must pass through an independent allowlist-based safety controller. Emergency stop must be independent of the AI/cloud path and must never be disabled or bypassed by a voice model.

## 7. Official references

1. OpenAI Whisper: https://github.com/openai/whisper
2. Vosk models: https://alphacephei.com/vosk/models
3. Vosk documentation: https://alphacephei.com/vosk/
4. Google DeepMind Gemma 3: https://deepmind.google/models/gemma/gemma-3/
5. Google AI Gemma 3 model card: https://ai.google.dev/gemma/docs/core/model_card_3
