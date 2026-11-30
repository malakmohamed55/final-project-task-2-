from llama_cpp import Llama
import time

model = Llama(
    model_path="track_A/gemma_test/models/gemma-3-1b-it-Q4_K_M.gguf",
    n_ctx=1024,
    n_threads=2,
    verbose=False
)

tests = [
    ("Egyptian Arabic", "إزيك يا كرسي؟ أنا محتاجة مساعدة."),
    ("Modern Arabic", "ما هي حالة البطارية الحالية؟"),
    ("English", "Hello wheelchair, how are you?")
]

for language, question in tests:
    start = time.perf_counter()

    response = model.create_chat_completion(
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a friendly wheelchair AI companion. "
                    "Reply in the exact language and dialect requested by the user. "
                    "For Egyptian Arabic, use natural Egyptian dialect. "
                    "Never invent sensor readings."
                )
            },
            {"role": "user", "content": question}
        ],
        max_tokens=100,
        temperature=0.1
    )

    elapsed = time.perf_counter() - start

    print("\nLanguage:", language)
    print("Question:", question)
    print("Answer:", response["choices"][0]["message"]["content"])
    print(f"Latency: {elapsed:.2f} seconds")

print("\nLanguage tests completed.")
