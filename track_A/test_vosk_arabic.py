
import wave
import json
import time
import os
from vosk import Model, KaldiRecognizer

print("Loading Vosk Arabic model...")

model = Model("models/vosk-model-ar-mgb2-0.4")

print("Model loaded successfully!")

samples = [
    {
        "sample_id": "AR01",
        "file": "../audio/arabic_test.wav",
        "expected": "يا كرسي اتحرك قدام"
    },
    {
        "sample_id": "AR02",
        "file": "../audio/arabic_test2.wav",
        "expected": "يا كرسي، قولي نسبة البطارية كام"
    },
    {
        "sample_id": "AR03",
        "file": "../audio/arabic_test3.wav",
        "expected": "يا كرسي، اتحرك لورا"
    },
    {
        "sample_id": "AR04",
        "file": "../audio/arabic_test4.wav",
        "expected": "يا كرسي، إنت شغال على أنهي وضع؟"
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

output_file = "vosk_arabic_results.json"

with open(output_file, "w", encoding="utf-8") as file:
    json.dump(results, file, ensure_ascii=False, indent=4)

print("\nArabic Vosk testing completed!")
print("Total samples tested:", len(results))
print("Results saved to:", output_file)

print("Results saved to vosk_arabic_results.json")
