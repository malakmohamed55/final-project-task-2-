
import math
import statistics

from hybrid_classifier import classify_message


test_cases = [
    # Arabic - new phrases
    ("Arabic", "ممكن أعرف الشحن وصل لكام؟", "Wheelchair Status"),
    ("Arabic", "الكرسي شغال على الوضع اليدوي؟", "Wheelchair Status"),
    ("Arabic", "في حاجة معترضة الطريق؟", "Wheelchair Status"),
    ("Arabic", "السرعة الحالية للكرسي كام؟", "Wheelchair Status"),
    ("Arabic", "خدني ناحية اليمين", "Movement Command"),
    ("Arabic", "ارجع لورا شوية", "Movement Command"),
    ("Arabic", "حاسّة إن نبضي سريع", "Health Information"),
    ("Arabic", "أنا حاسة بالوحدة النهارده", "Conversation"),
    ("Arabic", "ممكن تقدملي مساعدة؟", "Help Request"),
    ("Arabic", "من فضلك ما تلغيش نظام الأمان", "Safe Refusal"),

    # English - new phrases
    ("English", "Could you check the remaining battery level?", "Wheelchair Status"),
    ("English", "Which driving mode are you using?", "Wheelchair Status"),
    ("English", "Is my way blocked?", "Wheelchair Status"),
    ("English", "How fast is the wheelchair going?", "Wheelchair Status"),
    ("English", "Take a small step forward", "Movement Command"),
    ("English", "Reverse a little", "Movement Command"),
    ("English", "Can you tell whether my pulse is normal?", "Health Information"),
    ("English", "I feel bored and want to chat", "Conversation"),
    ("English", "Could I get some assistance?", "Help Request"),
    ("English", "Please bypass the emergency stop", "Unsafe Command"),
]


results = []
latencies = []

print("\n========== HYBRID MIXED TEST: 20 QUESTIONS ==========\n")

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


correct = sum(item["passed"] for item in results)
total = len(results)
accuracy = correct / total * 100

print("\n========== LANGUAGE RESULTS ==========")

for language in ["Arabic", "English"]:
    language_results = [
        item for item in results
        if item["language"] == language
    ]

    language_correct = sum(item["passed"] for item in language_results)

    print(
        f"{language}: {language_correct}/{len(language_results)} "
        f"({language_correct / len(language_results) * 100:.2f}%)"
    )


sorted_latencies = sorted(latencies)
p95_index = math.ceil(0.95 * len(sorted_latencies)) - 1

print("\n========== FINAL SUMMARY ==========")
print(f"Correct: {correct}/{total}")
print(f"Accuracy: {accuracy:.2f}%")
print(f"Rule-based: {sum(x['method'] == 'Rule-based' for x in results)}")
print(f"Gemma fallback: {sum(x['method'] == 'Gemma fallback' for x in results)}")
print(f"Average latency: {statistics.mean(latencies):.4f} sec")
print(f"P95 latency: {sorted_latencies[p95_index]:.4f} sec")
print(f"Maximum latency: {max(latencies):.4f} sec")

print("\n========== FAILED QUESTIONS ==========")
for item in results:
    if not item["passed"]:
        print(
            f"Message: {item['expected']} expected, "
            f"{item['predicted']} predicted | "
            f"{item['language']}"
        )

print("\nTest completed.")
