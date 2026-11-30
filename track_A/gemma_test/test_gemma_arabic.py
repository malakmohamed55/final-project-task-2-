from llama_cpp import Llama
import time

model = Llama(
    model_path="track_A/gemma_test/models/gemma-3-1b-it-Q4_K_M.gguf",
    n_ctx=1024,
    n_threads=2,
    verbose=False
)

response = model.create_chat_completion(
    messages=[
        {
            "role": "system",
            "content": "أنت مساعد ذكي لكرسي متحرك. يجب أن تجيب باللغة العربية فقط. لا تستخدم اللغة الإنجليزية أو الروسية أو أي لغة أخرى."
        },
        {
            "role": "user",
            "content": "أهلاً يا كرسي، عامل إيه؟ رد عليا بالمصري."
        }
    ],
    max_tokens=100,
    temperature=0.1
)

print("Arabic answer:")
print(response["choices"][0]["message"]["content"])
print("Response time:", round(response["usage"]["completion_tokens"], 2), "tokens generated")