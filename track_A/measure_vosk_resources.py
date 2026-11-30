
import os
import sys
import json
import wave
import time
import threading
import psutil
from vosk import Model, KaldiRecognizer

LANGUAGES = {
    "ar": {
        "model": "models/vosk-model-ar-mgb2-0.4",
        "audio": [
            "../audio/arabic_test.wav",
            "../audio/arabic_test2.wav",
            "../audio/arabic_test3.wav",
            "../audio/arabic_test4.wav"
        ]
    },
    "en": {
        "model": "models/vosk-model-small-en-us-0.15",
        "audio": [
            "../audio/english_test.wav",
            "../audio/english_test2.wav",
            "../audio/english_test3.wav",
            "../audio/english_test4.wav"
        ]
    }
}

if len(sys.argv) != 2 or sys.argv[1] not in LANGUAGES:
    print("Usage: python measure_vosk_resources.py ar OR en")
    sys.exit(1)

language = sys.argv[1]
config = LANGUAGES[language]

process = psutil.Process(os.getpid())
stop_monitor = threading.Event()

memory_samples = []
cpu_samples = []

def monitor_resources():
    process.cpu_percent(interval=None)

    while not stop_monitor.is_set():
        try:
            memory_samples.append(
                process.memory_info().rss / (1024 * 1024)
            )
            cpu_samples.append(process.cpu_percent(interval=None))
        except psutil.Error:
            break

        stop_monitor.wait(0.1)

monitor = threading.Thread(target=monitor_resources)
monitor.start()

print(f"Loading Vosk {language.upper()} model...")
start_loading = time.perf_counter()

model = Model(config["model"])

loading_time = time.perf_counter() - start_loading
print(f"Model loaded in {loading_time:.2f} seconds")

results = []

for audio_path in config["audio"]:
    print(f"Testing: {audio_path}")

    with wave.open(audio_path, "rb") as audio:
        if audio.getnchannels() != 1:
            raise ValueError(f"{audio_path} must be mono audio")

        sample_rate = audio.getframerate()
        recognizer = KaldiRecognizer(model, sample_rate)

        start = time.perf_counter()

        while True:
            data = audio.readframes(4000)
            if not data:
                break
            recognizer.AcceptWaveform(data)

        recognizer.FinalResult()
        elapsed = time.perf_counter() - start

    results.append({
        "audio": os.path.basename(audio_path),
        "processing_time_sec": round(elapsed, 3)
    })

    print(f"Processing time: {elapsed:.3f} seconds")

stop_monitor.set()
monitor.join()

summary = {
    "language": "Arabic" if language == "ar" else "English",
    "model": config["model"],
    "loading_time_sec": round(loading_time, 3),
    "peak_ram_mb": round(max(memory_samples), 2) if memory_samples else None,
    "average_cpu_percent": round(
        sum(cpu_samples) / len(cpu_samples), 2
    ) if cpu_samples else None,
    "max_cpu_percent": round(max(cpu_samples), 2) if cpu_samples else None,
    "audio_results": results
}

output_file = f"vosk_{language}_resources.json"

with open(output_file, "w", encoding="utf-8") as file:
    json.dump(summary, file, ensure_ascii=False, indent=4)

print("\nResource measurement completed!")
print(json.dumps(summary, ensure_ascii=False, indent=4))
print(f"\nSaved to {output_file}")
