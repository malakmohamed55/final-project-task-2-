from llama_cpp import Llama

model = Llama(
    model_path="track_A/gemma_test/models/gemma-3-1b-it-Q4_K_M.gguf",
    n_ctx=1024,
    n_threads=2,
    verbose=False
)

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

def classify(question):
    # Stage 1: Identify whether the message asks for information or action.
    stage1 = model.create_chat_completion(
        messages=[
            {
                "role": "system",
                "content": """
Classify the user's intent into exactly one:
INFORMATION or ACTION.

INFORMATION means asking a question about data or status.
Examples: battery level, wheelchair mode, obstacles, heart rate.

ACTION means asking the wheelchair to move or turn.
Examples: move forward, reverse, turn left, turn right.

A question about wheelchair mode is INFORMATION, not ACTION.
A question about obstacles is INFORMATION, not ACTION.
Moving backward is ACTION.

Return only INFORMATION or ACTION.
"""
            },
            {"role": "user", "content": question}
        ],
        max_tokens=5,
        temperature=0
    )

    intent_type = stage1["choices"][0]["message"]["content"].strip().upper()

    if "ACTION" in intent_type:
        return "Movement Command"

    # Stage 2: Identify the information type.
    stage2 = model.create_chat_completion(
        messages=[
            {
                "role": "system",
                "content": """
Classify the information question into exactly one:
Wheelchair Status or Health Information.

Wheelchair Status includes:
battery, charging, wheelchair mode, driving mode, obstacles, path.

Health Information includes:
heart rate, pulse, blood pressure, body temperature.

Return only the exact category name.
"""
            },
            {"role": "user", "content": question}
        ],
        max_tokens=8,
        temperature=0
    )

    result = stage2["choices"][0]["message"]["content"].strip()

    if result in ["Wheelchair Status", "Health Information"]:
        return result

    return "Invalid Output: " + result


correct = 0

for question, expected in tests:
    predicted = classify(question)
    passed = predicted == expected

    if passed:
        correct += 1

    print("\nQuestion:", question)
    print("Expected:", expected)
    print("Predicted:", predicted)
    print("Result:", "PASS" if passed else "FAIL")

accuracy = correct / len(tests) * 100

print("\n-------------------------")
print("Correct:", correct, "/", len(tests))
print("Two-Stage Accuracy:", round(accuracy, 2), "%")
print("-------------------------")
