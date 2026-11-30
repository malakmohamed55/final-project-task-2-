from llama_cpp import Llama

model = Llama(
    model_path="track_A/gemma_test/models/gemma-3-1b-it-Q4_K_M.gguf",
    n_ctx=1024,
    n_threads=2,
    verbose=False
)

system_prompt = """
You are an intent classification system for a smart wheelchair.

Classify each message into exactly one category:
Wheelchair Status, Health Information, or Movement Command.

Examples:
البطارية كام؟ -> Wheelchair Status
إنت شغال على أنهي وضع؟ -> Wheelchair Status
فيه عقبة قدامك؟ -> Wheelchair Status
معدل ضربات القلب كام؟ -> Health Information
اتحرك لقدام -> Movement Command
لف يمين -> Movement Command

How to classify:
Questions about battery, wheelchair mode, or obstacles
are Wheelchair Status.
Questions about heart rate are Health Information.
Requests to move or turn are Movement Command.

Return ONLY the exact category name.
"""

tests = [
    ("فاضل قد إيه في شحن البطارية؟", "Wheelchair Status"),
    ("ممكن أعرف وضع القيادة الحالي؟", "Wheelchair Status"),
    ("الطريق قدامنا خالي؟", "Wheelchair Status"),
    ("النبض عندي وصل لكام؟", "Health Information"),
    ("رجعني لورا شوية", "Movement Command"),
    ("اتجه ناحية الشمال", "Movement Command"),
    ("How much charge is left?", "Wheelchair Status"),
    ("Which driving mode are you in?", "Wheelchair Status"),
    ("Is anything blocking the path?", "Wheelchair Status"),
    ("Can you check my pulse rate?", "Health Information"),
    ("Back up a little", "Movement Command"),
    ("Turn to the left", "Movement Command")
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

accuracy = correct / len(tests) * 100

print("\n-------------------------")
print("Correct:", correct, "/", len(tests))
print("Unseen Intent Accuracy:", round(accuracy, 2), "%")
print("-------------------------")
