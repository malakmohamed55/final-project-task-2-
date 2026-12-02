import time
import psutil
import traceback
from pathlib import Path
from chatbot_app import generate_reply

DURATION = 600
INTERVAL = 12

tests = [
    "السلام عليكم",
    "البطارية كام؟",
    "الكرسي شغال على أنهي وضع؟",
    "احكيلي نكتة",
    "I'm feeling bored. Can you talk with me?",
    "What is the battery level?",
    "Hello, how are you?",
]

process = psutil.Process()
history = []
results = []
errors = []
start = time.perf_counter()
next_run = start
test_number = 0

log = Path("results/10min_stability_results.txt")
log.parent.mkdir(parents=True, exist_ok=True)

print("Starting 10-minute chatbot stability test...", flush=True)
print("Duration: 600 seconds", flush=True)

with log.open("w", encoding="utf-8") as f:
    f.write("10-MINUTE CHATBOT STABILITY TEST\n")
    f.write("Scope: Core + Gemma response pipeline; no microphone/TTS/UI test\n\n")

    while time.perf_counter() - start < DURATION:
        test_number += 1
        message = tests[(test_number - 1) % len(tests)]
        request_start = time.perf_counter()

        try:
            reply = generate_reply(message, history)
            latency = time.perf_counter() - request_start

            if not reply or "Something went wrong" in reply or "حصل خطأ" in reply:
                errors.append(f"Test {test_number}: invalid/error reply")

            history.extend([
                {"role": "user", "content": message},
                {"role": "assistant", "content": reply or ""}
            ])
            history = history[-12:]

            rss_mb = process.memory_info().rss / (1024 * 1024)
            elapsed = time.perf_counter() - start
            line = (
                f"Test {test_number} | elapsed={elapsed:.1f}s | "
                f"latency={latency:.2f}s | RAM={rss_mb:.1f}MB | "
                f"input={message} | reply={reply}"
            )
            print(line, flush=True)
            f.write(line + "\n")
            f.flush()
            results.append(latency)

        except Exception:
            error = traceback.format_exc()
            errors.append(error)
            print(error, flush=True)
            f.write(error + "\n")
            f.flush()

        next_run += INTERVAL
        remaining = next_run - time.perf_counter()
        if remaining > 0:
            time.sleep(min(remaining, max(0, DURATION - (time.perf_counter() - start))))

    total = time.perf_counter() - start
    summary = (
        f"\nFinished: {total:.1f}s | Tests: {len(results)} | "
        f"Errors: {len(errors)} | "
        f"Average latency: {sum(results)/len(results):.2f}s"
        if results else
        f"\nFinished: {total:.1f}s | Tests: 0 | Errors: {len(errors)}"
    )
    print(summary, flush=True)
    f.write(summary + "\n")

print(f"Report saved to: {log}", flush=True)
