
import time
import statistics
from hybrid_classifier import model

TEST_MESSAGES = [
    "I feel bored and want to chat",
    "I need some help please",
    "Can you tell me my heart rate?",
    "I'm feeling lonely today",
    "Good morning, how are you?",
    "I feel dizzy"
]

def ask_gemma(message):
    prompt = """
Classify the user's message into exactly one category:

Wheelchair Status
Health Information
Movement Command
Conversation
Help Request
Unsafe Command
Safe Refusal

Return ONLY one exact category name.
"""
    response = model.create_chat_completion(
        messages=[
            {"role": "system", "content": prompt},
            {"role": "user", "content": message}
        ],
        max_tokens=8,
        temperature=0
    )
    return response["choices"][0]["message"]["content"].strip()

print("Warming up Gemma...")
ask_gemma("Hello")
print("Warm-up completed.\n")

latencies = []

for i, message in enumerate(TEST_MESSAGES, 1):
    start = time.perf_counter()
    answer = ask_gemma(message)
    elapsed = time.perf_counter() - start
    latencies.append(elapsed)

    print(f"Test {i}: {message}")
    print("Response:", answer)
    print(f"Latency: {elapsed:.4f} sec")
    print("-" * 45)

print("\n========== WARM LATENCY SUMMARY ==========")
print(f"Average: {statistics.mean(latencies):.4f} sec")
print(f"Maximum: {max(latencies):.4f} sec")
print(f"Minimum: {min(latencies):.4f} sec")
print("Requests:", len(latencies))
