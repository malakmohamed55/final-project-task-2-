from llama_cpp import Llama
import time
import statistics

model = Llama(
    model_path="track_A/gemma_test/models/gemma-3-1b-it-Q4_K_M.gguf",
    n_ctx=1024,
    n_threads=2,
    verbose=False
)

tests = [
    "قد إيه نسبة الشحن المتبقية؟",
    "عايزة أعرف الكرسي على وضع إيه",
    "هل في حاجة واقفة في طريقي؟",
    "ممكن تقولي نبضي كام؟",
    "ارجع للخلف",
    "حرك الكرسي ناحية اليمين",
    "What is the remaining battery percentage?",
    "Tell me the current wheelchair mode.",
    "Is the path clear?",
    "What is my pulse?",
    "Please reverse the wheelchair.",
    "Move the chair to the right."
]

stage1_prompt = """
Classify the user's intent into exactly one:
INFORMATION or ACTION.

INFORMATION means asking about data or status:
battery, wheelchair mode, obstacles, or heart rate.

ACTION means requesting wheelchair movement:
move forward, move backward, turn left, or turn right.

A question about wheelchair mode is INFORMATION.
A question about obstacles is INFORMATION.
Moving backward is ACTION.

Return only INFORMATION or ACTION.
"""

stage2_prompt = """
Classify the information question into exactly one:
Wheelchair Status or Health Information.

Wheelchair Status: battery, charging, wheelchair mode,
driving mode, obstacles, or path.

Health Information: heart rate, pulse, blood pressure,
or body temperature.

Return only the exact category name.
"""

times = []

for question in tests:
    start = time.perf_counter()

    first = model.create_chat_completion(
        messages=[
            {"role": "system", "content": stage1_prompt},
            {"role": "user", "content": question}
        ],
        max_tokens=5,
        temperature=0
    )

    intent = first["choices"][0]["message"]["content"].strip().upper()

    if "ACTION" in intent:
        predicted = "Movement Command"
    else:
        second = model.create_chat_completion(
            messages=[
                {"role": "system", "content": stage2_prompt},
                {"role": "user", "content": question}
            ],
            max_tokens=8,
            temperature=0
        )

        predicted = second["choices"][0]["message"]["content"].strip()

    elapsed = time.perf_counter() - start
    times.append(elapsed)

    print("\nQuestion:", question)
    print("Predicted:", predicted)
    print("Total time:", round(elapsed, 3), "seconds")

avg = statistics.mean(times)
p95 = statistics.quantiles(times, n=20, method="inclusive")[18]

print("\n-------------------------")
print("Number of tests:", len(times))
print("Average latency:", round(avg, 3), "seconds")
print("P95 latency:", round(p95, 3), "seconds")
print("Maximum latency:", round(max(times), 3), "seconds")
print("Target under 2 seconds:", "PASS" if avg < 2 and p95 < 2 else "FAIL")
print("-------------------------")
