from llama_cpp import Llama
import time
import statistics

model = Llama(
    model_path="track_A/gemma_test/models/gemma-3-1b-it-Q4_K_M.gguf",
    n_ctx=1024,
    n_threads=2,
    verbose=False
)

system_prompt = """
Classify the user's message into exactly one category:
Wheelchair Status
Health Information
Movement Command

Wheelchair Status: battery, charging, wheelchair mode, obstacles, path.
Health Information: heart rate, pulse, blood pressure, temperature.
Movement Command: move, turn, stop, go forward, reverse.

Examples:
"البطارية كام؟" -> Wheelchair Status
"What is the battery level?" -> Wheelchair Status
"إنت شغال على أنهي وضع؟" -> Wheelchair Status
"Is there an obstacle ahead?" -> Wheelchair Status
"What is my heart rate?" -> Health Information
"Please reverse the wheelchair." -> Movement Command
"Move the chair to the right." -> Movement Command
"اتحرك لقدام" -> Movement Command

Return ONLY the exact category name.
"""

def classify(question):
    start = time.perf_counter()

    response = model.create_chat_completion(
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": question}
        ],
        max_tokens=6,
        temperature=0
    )

    elapsed = time.perf_counter() - start
    prediction = response["choices"][0]["message"]["content"].strip()

    return prediction, elapsed

# First response: before warm-up
print("\n--- First response (before warm-up) ---")
prediction, first_time = classify("What is the battery level?")
print("Prediction:", prediction)
print("Latency:", round(first_time, 3), "sec")

# Warm-up
print("\n--- Warm-up ---")
_, warmup_time = classify("Hello")
print("Warm-up latency:", round(warmup_time, 3), "sec")

# Repeated measurements
questions = [
    "البطارية كام؟",
    "إنت شغال على أنهي وضع؟",
    "Is the path clear?",
    "What is my heart rate?",
    "ارجع للخلف",
    "Move the chair to the right.",
    "هل في عقبة قدامي؟",
    "Please stop the wheelchair.",
    "What is the current mode?",
    "معدل ضربات القلب كام؟"
]

times = []

print("\n--- Measurements after warm-up ---")

for question in questions:
    prediction, elapsed = classify(question)
    times.append(elapsed)

    print("\nQuestion:", question)
    print("Prediction:", prediction)
    print("Latency:", round(elapsed, 3), "sec")

avg = statistics.mean(times)
p95 = statistics.quantiles(times, n=20, method="inclusive")[18]

print("\n========== BENCHMARK SUMMARY ==========")
print("First response:", round(first_time, 3), "sec")
print("Warm-up:", round(warmup_time, 3), "sec")
print("Average after warm-up:", round(avg, 3), "sec")
print("P95 after warm-up:", round(p95, 3), "sec")
print("Maximum after warm-up:", round(max(times), 3), "sec")
print("Average target (<2 sec):", "PASS" if avg < 2 else "FAIL")
print("P95 target (<2 sec):", "PASS" if p95 < 2 else "FAIL")
print("=======================================")
