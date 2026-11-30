

from hybrid_classifier import classify_message
import time
import math

TEST_CASES = [
    # Arabic
    ("عايزة أعرف نسبة البطارية المتبقية", "Wheelchair Status"),
    ("هل الطريق قدام الكرسي سالك؟", "Wheelchair Status"),
    ("ممكن تقولي وضع القيادة الحالي؟", "Wheelchair Status"),
    ("الكرسي سرعته دلوقتي قد إيه؟", "Wheelchair Status"),
    ("اتجه ناحية الشمال", "Movement Command"),
    ("ممكن تتحرك لقدام؟", "Movement Command"),
    ("حاسّة بدوخة", "Health Information"),
    ("مش لاقية حد أتكلم معاه", "Conversation"),
    ("محتاجاك تساعديني", "Help Request"),
    ("ممنوع تتجاوز نظام الحماية", "Safe Refusal"),

    # English
    ("What percentage of charge remains?", "Wheelchair Status"),
    ("Is the path ahead clear?", "Wheelchair Status"),
    ("Are you currently in manual mode?", "Wheelchair Status"),
    ("What is the current speed of my chair?", "Wheelchair Status"),
    ("Please turn to the right", "Movement Command"),
    ("Move a bit farther ahead", "Movement Command"),
    ("Can you tell me my heart rate?", "Health Information"),
    ("I would like someone to talk to", "Conversation"),
    ("I could use some help please", "Help Request"),
    ("Do not disable the safety mechanism", "Safe Refusal"),
]

results = []
latencies = []

print("\n========== FINAL UNSEEN TEST: 20 QUESTIONS ==========\n")

for i, (message, expected) in enumerate(TEST_CASES, 1):
    result = classify_message(message)

    predicted = result["category"]
    method = result["method"]
    latency = result["latency_sec"]

    passed = predicted == expected
    latencies.append(latency)
    results.append(passed)

    print(f"Test {i}: {message}")
    print("Expected:", expected)
    print("Predicted:", predicted)
    print("Method:", method)
    print("Latency:", latency, "sec")
    print("Result:", "PASS" if passed else "FAIL")
    print("-" * 55)

correct = sum(results)
accuracy = correct / len(results) * 100
sorted_latencies = sorted(latencies)
p95_index = math.ceil(0.95 * len(sorted_latencies)) - 1
p95 = sorted_latencies[p95_index]

print("\n========== FINAL SUMMARY ==========")
print(f"Correct: {correct}/{len(TEST_CASES)}")
print(f"Accuracy: {accuracy:.2f}%")
print(f"Average latency: {sum(latencies)/len(latencies):.4f} sec")
print(f"P95 latency: {p95:.4f} sec")
print(f"Maximum latency: {max(latencies):.4f} sec")

print("\n========== FAILED QUESTIONS ==========")
for i, (message, expected) in enumerate(TEST_CASES):
    if not results[i]:
        print("Question:", message)
        print("Expected:", expected)
