from llama_cpp import Llama

model = Llama(
    model_path="track_A/gemma_test/models/gemma-3-1b-it-Q4_K_M.gguf",
    n_ctx=1024,
    n_threads=2,
    verbose=False
)

system_prompt = """
You classify wheelchair assistant messages into exactly one category:
Wheelchair Status, Health Information, or Movement Command.

Examples:
البطارية كام؟ -> Wheelchair Status
مستوى شحن الكرسي كام؟ -> Wheelchair Status
محتاج أعرف نسبة البطارية -> Wheelchair Status
هل البطارية محتاجة شحن؟ -> Wheelchair Status
إنت شغال على أنهي وضع؟ -> Wheelchair Status
فيه عقبة قدامك؟ -> Wheelchair Status
معدل ضربات القلب كام؟ -> Health Information
اتحرك لقدام -> Movement Command
لف يمين -> Movement Command

Battery, mode, and obstacle questions are Wheelchair Status.
Heart rate questions are Health Information.
Requests to move or turn are Movement Command.

Return only the exact category name.
"""

tests = [
    ("البطارية كام؟", "Wheelchair Status"),
    ("مستوى شحن الكرسي كام؟", "Wheelchair Status"),
    ("محتاج أعرف نسبة البطارية", "Wheelchair Status"),
    ("هل البطارية محتاجة شحن؟", "Wheelchair Status"),
    ("كم تبقى من شحن الكرسي؟", "Wheelchair Status"),
    ("هل لازم أشحن الكرسي؟", "Wheelchair Status"),
    ("معدل ضربات القلب كام؟", "Health Information"),
    ("اتحرك لقدام", "Movement Command"),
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

print("\nCorrect:", correct, "/", len(tests))
print("Accuracy:", round(correct / len(tests) * 100, 2), "%")
