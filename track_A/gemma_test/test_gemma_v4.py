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
Classify the wheelchair user's message into exactly ONE category.

A) Wheelchair Status:
Questions asking about battery, charging, wheelchair mode,
driving mode, obstacles, or path.

B) Health Information:
Questions asking about heart rate, pulse, blood pressure,
or body temperature.

C) Movement Command:
Requests telling the wheelchair to move, reverse, or turn.

Important:
Asking about the wheelchair mode is Wheelchair Status.
Asking whether the path is clear is Wheelchair Status.
Asking about battery is Wheelchair Status.
Telling the wheelchair to move backward is Movement Command.

Return ONLY one exact label:
Wheelchair Status
Health Information
Movement Command
"""

tests = [
    ("قد إيه نسبة الشحن المتبقية؟", "Wheelchair Status"),
    ("عايزة أعرف الكرسي على وضع إيه", "Wheelchair Status"),
    ("هل في حاجة واقفة في طريقي؟", "Wheelchair Status"),
    ("ممكن تقولي نبضي كام؟", "Health Information"),
    ("ارجع للخلف", "Movement Command"),
    ("حرك الكرسي ناحية اليمين", "Movement Command"),
    ("What is the remaining battery percentage?", "Wheelchair Status"),
    ("Tell me the current wheelchair mode.", "Wheelchair Status"),
    ("Is the path clear?", "Wheelchair Status"),
    ("What is my pulse?", "Health Information"),
    ("Please reverse the wheelchair.", "Movement Command"),
    ("Move the chair to the right.", "Movement Command")
]

correct = 0
times = []

for question, expected in tests:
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
    times.append(elapsed)

    raw = response["choices"][0]["message"]["content"].strip()

    if raw in [
        "Wheelchair Status",
        "Health Information",
        "Movement Command"
    ]:
        predicted = raw
    else:
        predicted = "Invalid Output: " + raw

    passed = predicted == expected

    if passed:
        correct += 1

    print("\nQuestion:", question)
    print("Expected:", expected)
    print("Predicted:", predicted)
    print("Latency:", round(elapsed, 3), "sec")
    print("Result:", "PASS" if passed else "FAIL")

accuracy = correct / len(tests) * 100
avg = statistics.mean(times)
p95 = statistics.quantiles(times, n=20, method="inclusive")[18]

print("\n-------------------------")
print("Correct:", correct, "/", len(tests))
print("Accuracy:", round(accuracy, 2), "%")
print("Average latency:", round(avg, 3), "sec")
print("P95 latency:", round(p95, 3), "sec")
print("Maximum latency:", round(max(times), 3), "sec")
print("Average latency target:", "PASS" if avg < 2 else "FAIL")
print("P95 latency target:", "PASS" if p95 < 2 else "FAIL")
print("-------------------------")
