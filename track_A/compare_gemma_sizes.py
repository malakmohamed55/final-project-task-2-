import os, time, urllib.request
from llama_cpp import Llama
base = "/workspaces/final-project-task-2-/track_A/"
big = base + "models/gemma-3-4b-it-Q4_K_M.gguf"
if not os.path.exists(big):
    print("downloading Gemma 4B (about 2.5GB)...", flush=True)
    os.makedirs(base + "models", exist_ok=True)
    urllib.request.urlretrieve("https://huggingface.co/ggml-org/gemma-3-4b-it-GGUF/resolve/main/gemma-3-4b-it-Q4_K_M.gguf", big)
SYS = "أنت مساعد ودود لشخص مسن على كرسي متحرك. رد بالعربي المصري البسيط في جملتين على الأكتر، وجاوب على اللي اتسأل بالظبط. ما تذكرش أرقام ولا قراءات للكرسي. لو السؤال بالإنجليزي رد بالإنجليزي."
Q = ["احكيلي عن مصر", "إيه رأيك في الأكل المصري؟", "عايزة أتكلم عن أحفادي", "كام درجة الحرارة؟", "Tell me about Egypt", "What is a good hobby?"]
models = [("gemma-1b", base + "gemma_test/models/gemma-3-1b-it-Q4_K_M.gguf"), ("gemma-4b", big)]
for name, path in models:
    m = Llama(model_path=path, n_ctx=1024, n_threads=2, verbose=False)
    for u in Q:
        t0 = time.perf_counter()
        r = m.create_chat_completion(messages=[{"role": "system", "content": SYS}, {"role": "user", "content": u}], max_tokens=80, temperature=0.3)
        print("[" + name + "] " + str(round(time.perf_counter() - t0, 1)) + "s | " + u + " -> " + r["choices"][0]["message"]["content"].strip(), flush=True)
    del m
