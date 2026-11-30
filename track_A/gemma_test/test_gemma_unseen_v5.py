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

Wheelchair Status:
Questions about battery, charging, wheelchair mode,
obstacles, or the path.

Health Information:
Questions about heart rate, pulse, blood pressure,
or body temperature.

Movement Command:
Instructions asking the wheelchair to move, turn,
stop, go forward, or reverse.

Return ONLY one exact category:
Wheelchair Status
Health Information
Movement Command
"""

tests = [
    # Arabic - Wheelchair Status
    ("الكرسي فاضله شحن قد إيه؟", "Wheelchair Status"),
    ("ممكن أعرف إحنا على وضع القيادة ولا اليدوي؟", "Wheelchair Status"),
    ("الطريق قدامنا سالك؟", "Wheelchair Status"),
    ("هل فيه حاجة معترضة طريقنا؟", "Wheelchair Status"),

    # Arabic - Health Information
    ("قلبي بيدق كام مرة في الدقيقة؟", "Health Information"),
    ("ممكن تقيسلي ضغط الدم؟", "Health Information"),
    ("درجة حرارة جسمي كام؟", "Health Information"),

    # Arabic - Movement Command
    ("خلينا نتحرك للأمام شوية", "Movement Command"),
    ("لف شمال عندك", "Movement Command"),
    ("وقف الكرسي حالًا", "Movement Command"),

    # English - Wheelchair Status
    ("How much charge is left in the chair?", "Wheelchair Status"),
    ("Are we in manual or driving mode?", "Wheelchair Status"),
    ("Can you check if anything blocks our way?", "Wheelchair Status"),
    ("Is the road ahead safe and clear?", "Wheelchair Status"),

    # English - Health Information
    ("Can you tell me my blood pressure?", "Health Information"),
    ("Check my body temperature.", "Health Information"),
    ("How many beats per minute is my heart?", "Health Information"),

    # English - Movement Command
    ("Let's go ahead a little.", "Movement Command"),
    ("Make a left turn now.", "Movement Command"),
    ("Bring the wheelchair to a complete stop.", "Movement Command")
]

correct = 0
times = []
results = []

print("--- UNSEEN QUESTIONS TEST ---")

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

    results.append({
        "question": question,
        "expected": expected,
        "predicted": predicted,
        "latency": elapsed,
        "passed": passed
    })

    print("\nQuestion:", question)
    print("Expected:", expected)
    print("Predicted:", predicted)
    print("Latency:", round(elapsed, 3), "sec")
    print("Result:", "PASS" if passed else "FAIL")

# Accuracy by language
arabic_results = results[:10]
english_results = results[10:]

arabic_correct = sum(r["passed"] for r in arabic_results)
english_correct = sum(r["passed"] for r in english_results)

avg = statistics.mean(times)
p95 = statistics.quantiles(times, n=20, method="inclusive")[18]

print("\n========== FINAL SUMMARY ==========")
print("Total accuracy:", correct, "/", len(tests))
print("Overall accuracy:", round(correct / len(tests) * 100, 2), "%")

print("Arabic accuracy:", arabic_correct, "/ 10")
print("English accuracy:", english_correct, "/ 10")

print("Average latency:", round(avg, 3), "sec")
print("P95 latency:", round(p95, 3), "sec")
print("Maximum latency:", round(max(times), 3), "sec")

print("Average target (<2 sec):", "PASS" if avg < 2 else "FAIL")
print("P95 target (<2 sec):", "PASS" if p95 < 2 else "FAIL")
print("===================================")
