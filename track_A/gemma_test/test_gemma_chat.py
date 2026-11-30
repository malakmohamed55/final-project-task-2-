from llama_cpp import Llama
import time

MODEL_PATH = "track_A/gemma_test/models/gemma-3-1b-it-Q4_K_M.gguf"

print("Loading Gemma 3 1B...")

model = Llama(
    model_path=MODEL_PATH,
    n_ctx=1024,
    n_threads=2,
    verbose=False
)

tests = [
    ("Arabic", "أهلاً يا كرسي، عامل إيه؟"),
    ("English", "Hello wheelchair, how are you?")
]

for language, question in tests:
    print("\nLanguage:", language)
    print("Question:", question)

    start = time.perf_counter()

    response = model.create_chat_completion(
        messages=[
            {
                "role": "system",
                "content": "You are a friendly wheelchair AI companion. Reply briefly in the user's language. Never invent sensor readings."
            },
            {"role": "user", "content": question}
        ],
        max_tokens=100,
        temperature=0.2
    )

    elapsed = time.perf_counter() - start

    print("Answer:", response["choices"][0]["message"]["content"])
    print(f"Response time: {elapsed:.2f} seconds")

print("\nGemma test completed.")
