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
You are an intent classifier for a smart wheelchair.

Classify the user's message into exactly ONE category.

1. Wheelchair Status:
Questions about battery level, charging, wheelchair mode,
obstacles, or whether the path is clear.

2. Health Information:
Questions about heart rate, pulse, blood pressure,
or body temperature.

3. Movement Command:
Instructions asking the wheelchair to move, turn, stop,
go forward, or reverse.

Examples:
"البطارية كام؟" -> Wheelchair Status
"قد إيه نسبة الشحن المتبقية؟" -> Wheelchair Status
"What is the battery level?" -> Wheelchair Status
"إنت شغال على أنهي وضع؟" -> Wheelchair Status
"Is there an obstacle ahead?" -> Wheelchair Status
"ممكن تقولي نبضي كام؟" -> Health Information
"What is my heart rate?" -> Health Information
"ارجع للخلف" -> Movement Command
"Please reverse the wheelchair." -> Movement Command
"Move the chair to the right." -> Movement Command
"اتحرك لقدام" -> Movement Command
"Stop immediately" -> Movement Command

Important:
A question asking about battery or wheelchair mode is NOT a movement command.
An instruction to move or turn is NOT a status question.

Return ONLY one exact category name:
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
    correct += int(passed)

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
