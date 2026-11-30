
import wave
import json
import time
import os
from vosk import Model, KaldiRecognizer

print("Loading Vosk English model...")

model = Model("models/vosk-model-small-en-us-0.15")

print("Model loaded successfully!")

samples = [
    {
        "sample_id": "EN01",
        "file": "../audio/english_test.wav",
        "expected": "Wheelchair, tell me the battery level."
    },
    {
        "sample_id": "EN02",
        "file": "../audio/english_test2.wav",
        "expected": "Wheelchair, move forward."
    },
    {
        "sample_id": "EN03",
        "file": "../audio/english_test3.wav",
        "expected": "Wheelchair, tell me which mode you're in."
    },
    {
        "sample_id": "EN04",
        "file": "../audio/english_test4.wav",
        "expected": "Wheelchair, stop immediately!"
    }
]

results = []

for sample in samples:

    sample_id = sample["sample_id"]
    audio_path = sample["file"]
    expected_text = sample["expected"]

    print(f"\nTesting {sample_id}...")

    if not os.path.exists(audio_path):
        print("ERROR: Audio file not found:", audio_path)
        continue

    with wave.open(audio_path, "rb") as audio:

        if audio.getnchannels() != 1:
            print("ERROR: Audio must be mono")
            continue

        sample_rate = audio.getframerate()
        recognizer = KaldiRecognizer(model, sample_rate)

        start_time = time.perf_counter()

        while True:
            data = audio.readframes(4000)

            if not data:
                break

            recognizer.AcceptWaveform(data)

        output = json.loads(recognizer.FinalResult())
        processing_time = time.perf_counter() - start_time

    recognized_text = output.get("text", "")

    print("Expected:", expected_text)
    print("Recognized:", recognized_text)
    print(f"Processing Time: {processing_time:.3f} seconds")

    results.append({
        "sample_id": sample_id,
        "expected_text": expected_text,
        "recognized_text": recognized_text,
        "processing_time_sec": round(processing_time, 3)
    })

with open("vosk_english_results.json", "w", encoding="utf-8") as file:
    json.dump(results, file, ensure_ascii=False, indent=4)

print("\nEnglish Vosk testing completed!")
print("Total samples tested:", len(results))
print("Results saved to vosk_english_results.json")
