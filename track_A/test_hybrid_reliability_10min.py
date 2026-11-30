
import os
import sys
import time
import math
import statistics
import psutil

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hybrid_classifier import classify_message

DURATION_SECONDS = 600
INTERVAL_SECONDS = 3

TEST_MESSAGES = [
    "ممكن أعرف الشحن وصل لكام؟",
    "What makes a good friendship last?",
    "Is there anything in front of me?",
    "Stop",
    "Why do people dream?",
    "I need help",
    "الكرسي شغال على الوضع اليدوي؟",
    "إيه اللي بيخلي الصداقة تستمر؟"
]

process = psutil.Process(os.getpid())

print("Loading and warming up...")
classify_message("Hello")

print("\nChecking fallback questions...")
fallback_questions = [
    "What makes a good friendship last?",
    "Why do people dream?"
]

for question in fallback_questions:
    result = classify_message(question)
    print(question, "->", result["method"])

    if result["method"] != "Gemma fallback":
        raise RuntimeError(
            "Fallback question did not trigger Gemma. Test stopped."
        )

print("\nPre-check passed. Starting 10-minute test...")

latencies = []
methods = []
errors = 0
cpu_samples = []
ram_samples = []

start = time.perf_counter()
deadline = start + DURATION_SECONDS
next_message = 0
next_run = time.perf_counter()

while time.perf_counter() < deadline:
    message = TEST_MESSAGES[next_message % len(TEST_MESSAGES)]

    try:
        result = classify_message(message)
        latency = result["latency_sec"]

        latencies.append(latency)
        methods.append(result["method"])

    except Exception as error:
        errors += 1
        print("ERROR:", error)

    ram_samples.append(process.memory_info().rss / (1024 * 1024))

    if len(latencies) % 5 == 0:
        cpu_samples.append(process.cpu_percent(interval=0.1))

    next_message += 1
    next_run += INTERVAL_SECONDS

    remaining = next_run - time.perf_counter()
    if remaining > 0:
        time.sleep(remaining)

actual_duration = time.perf_counter() - start

if latencies:
    ordered = sorted(latencies)
    p95_index = math.ceil(0.95 * len(ordered)) - 1

    print("\n========== FINAL RESULTS ==========")
    print("Actual duration:", round(actual_duration, 2), "seconds")
    print("Total requests:", len(latencies))
    print("Errors:", errors)
    print("Average latency:", round(statistics.mean(latencies), 4), "sec")
    print("P95 latency:", round(ordered[p95_index], 4), "sec")
    print("Maximum latency:", round(max(latencies), 4), "sec")
    print("Under 2 seconds:",
          sum(x < 2 for x in latencies), "/", len(latencies))
    print("Rule-based:", methods.count("Rule-based"))
    print("Gemma fallback:", methods.count("Gemma fallback"))
    print("Average CPU:", round(statistics.mean(cpu_samples), 2)
          if cpu_samples else "Not measured", "%")
    print("Maximum CPU:", round(max(cpu_samples), 2)
          if cpu_samples else "Not measured", "%")
    print("Average RAM:", round(statistics.mean(ram_samples), 2), "MB")
    print("Peak RAM:", round(max(ram_samples), 2), "MB")
else:
    print("No successful requests were recorded.")

