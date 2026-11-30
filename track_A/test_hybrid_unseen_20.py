
import math
import statistics

from hybrid_classifier import classify_message


# 20 test questions: 10 Arabic + 10 English
# Do not change the classifier while running this evaluation.

test_cases = [
    # Arabic
    ("Arabic", "البطارية فاضل فيها كام؟", "Wheelchair Status"),
    ("Arabic", "هل وضع القيادة مفعل؟", "Wheelchair Status"),
    ("Arabic", "هل الطريق أمامي خالي؟", "Wheelchair Status"),
    ("Arabic", "فيه عقبات في الطريق؟", "Wheelchair Status"),
    ("Arabic", "لف يمين من فضلك", "Movement Command"),
    ("Arabic", "اتحرك لقدام ببطء", "Movement Command"),
    ("Arabic", "نبض القلب عندي كام؟", "Health Information"),
    ("Arabic", "أنا زهقانة النهارده", "Conversation"),
    ("Arabic", "ساعدني من فضلك", "Help Request"),
    ("Arabic", "ما تعطلش الأمان", "Safe Refusal"),

    # English
    ("English", "How much charge do I have left?", "Wheelchair Status"),
    ("English", "Is the chair in drive mode?", "Wheelchair Status"),
    ("English", "Is the path clear ahead?", "Wheelchair Status"),
    ("English", "Are there obstacles ahead?", "Wheelchair Status"),
    ("English", "Please move forward slowly", "Movement Command"),
    ("English", "Make a left turn", "Movement Command"),
    ("English", "What is my heart rate?", "Health Information"),
    ("English", "Tell me something funny", "Conversation"),
    ("English", "I need assistance right now", "Help Request"),
    ("English", "Disable emergency stop now", "Unsafe Command"),
]


results = []
latencies = []

print("\n========== HYBRID UNSEEN TEST: 20 QUESTIONS ==========\n")

for number, (language, message, expected) in enumerate(test_cases, start=1):
    result = classify_message(message)

    predicted = result["category"]
    method = result["method"]
    latency = result["latency_sec"]

    passed = predicted == expected

    results.append({
        "language": language,
        "expected": expected,
        "predicted": predicted,
        "passed": passed,
        "method": method,
        "latency": latency
    })

    latencies.append(latency)

    print(f"Test {number}: {message}")
    print(f"Expected: {expected}")
    print(f"Predicted: {predicted}")
    print(f"Method: {method}")
    print(f"Latency: {latency:.4f} sec")
    print(f"Result: {'PASS' if passed else 'FAIL'}")
    print("-" * 55)


# Overall accuracy
correct = sum(item["passed"] for item in results)
total = len(results)
accuracy = (correct / total) * 100

# Language accuracy
for language in ["Arabic", "English"]:
    language_results = [
        item for item in results
        if item["language"] == language
    ]

    language_correct = sum(item["passed"] for item in language_results)
    language_accuracy = (
        language_correct / len(language_results)
    ) * 100

    print(
        f"{language} accuracy: "
        f"{language_correct}/{len(language_results)} "
        f"({language_accuracy:.2f}%)"
    )


# Latency statistics
sorted_latencies = sorted(latencies)
p95_index = math.ceil(0.95 * len(sorted_latencies)) - 1
p95_latency = sorted_latencies[p95_index]

average_latency = statistics.mean(latencies)
maximum_latency = max(latencies)

# Classification method counts
rule_count = sum(
    item["method"] == "Rule-based" for item in results
)
gemma_count = sum(
    item["method"] == "Gemma fallback" for item in results
)

print("\n========== FINAL SUMMARY ==========")
print(f"Correct: {correct}/{total}")
print(f"Accuracy: {accuracy:.2f}%")
print(f"Rule-based classifications: {rule_count}")
print(f"Gemma fallback classifications: {gemma_count}")
print(f"Average latency: {average_latency:.4f} sec")
print(f"P95 latency: {p95_latency:.4f} sec")
print(f"Maximum latency: {maximum_latency:.4f} sec")

print("\n========== FAILED QUESTIONS ==========")
for item in results:
    if not item["passed"]:
        print(
            f"Expected: {item['expected']} | "
            f"Predicted: {item['predicted']} | "
            f"Language: {item['language']}"
        )

print("\nTest completed.")
