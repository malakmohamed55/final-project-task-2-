from llama_cpp import Llama

model = Llama(
    model_path="track_A/gemma_test/models/gemma-3-1b-it-Q4_K_M.gguf",
    n_ctx=1024,
    n_threads=2,
    verbose=False
)

system_prompt = """
You are a strict intent classifier for a smart wheelchair.

Choose exactly ONE category:

Wheelchair Status
Health Information
Movement Command

IMPORTANT CLASSIFICATION RULES:

1. Wheelchair Status:
The user is ASKING for information about the wheelchair.
Examples:
- What is the battery level?
- How much charge is left?
- Which mode is active?
- Is there an obstacle?
- الطريق قدامنا خالي؟
- ممكن أعرف وضع القيادة؟
- فاضل شحن قد إيه؟

2. Health Information:
The user is ASKING about health measurements.
Examples:
- What is my heart rate?
- Can you check my pulse?
- النبض عندي كام؟

3. Movement Command:
The user is REQUESTING the wheelchair to perform an action.
Examples:
- Move forward.
- Move backward.
- Back up a little.
- Turn left.
- Turn right.
- اتحرك لقدام.
- ارجع لورا.
- لف شمال.

CRITICAL:
- Asking about battery is NOT a movement command.
- Asking about wheelchair mode is NOT a movement command.
- Asking about obstacles is NOT a movement command.
- Asking about heart rate is NOT a movement command.
- A request to move backward IS a movement command.
- Questions asking for information are different from commands.

Return ONLY one exact category name.
Do not add explanations or translations.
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

for question, expected in tests:
    response = model.create_chat_completion(
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": question}
        ],
        max_tokens=15,
        temperature=0
    )

    predicted = response["choices"][0]["message"]["content"].strip()
    passed = predicted == expected

    if passed:
        correct += 1

    print("\nQuestion:", question)
    print("Expected:", expected)
    print("Predicted:", predicted)
    print("Result:", "PASS" if passed else "FAIL")

print("\n-------------------------")
print("Correct:", correct, "/", len(tests))
print("Accuracy:", round(correct / len(tests) * 100, 2), "%")
print("-------------------------")
