
import math
import statistics
from hybrid_classifier import classify_message

TEST_MESSAGES = [
    "How much battery is left?",
    "Please move forward",
    "I feel lonely and want to talk",
    "Can you tell me my heart rate?",
    "I need some assistance",
    "Good morning, how are you?",
    "Is there an obstacle ahead?",
    "Turn left please",
    "I'm feeling bored today",
    "What mode are you using?"
]

print("Warming up Hybrid Classifier...")
classify_message("Hello")
print("Warm-up completed.\n")

latencies = []
methods = []

print("========== HYBRID WARM LATENCY TEST ==========\n")

for i, message in enumerate(TEST_MESSAGES, 1):
    result = classify_message(message)

    latency = result["latency_sec"]
    latencies.append(latency)
    methods.append(result["method"])

    print(f"Test {i}: {message}")
    print("Category:", result["category"])
    print("Method:", result["method"])
    print(f"Latency: {latency:.4f} sec")
    print("-" * 45)

sorted_times = sorted(latencies)
p95_index = math.ceil(0.95 * len(sorted_times)) - 1

print("\n========== FINAL SUMMARY ==========")
print("Requests:", len(latencies))
print(f"Average latency: {statistics.mean(latencies):.4f} sec")
print(f"P95 latency: {sorted_times[p95_index]:.4f} sec")
print(f"Maximum latency: {max(latencies):.4f} sec")
print("Rule-based:", methods.count("Rule-based"))
print("Gemma fallback:", methods.count("Gemma fallback"))
print("Under 2 seconds:", sum(t < 2 for t in latencies), "/", len(latencies))

