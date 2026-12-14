import ollama

MODEL = "qwen3:8b"
TASK = "My shopping cart should give a 10% discount, but it doesn't. Fix it."

print("TASK:", TASK)
print("\nWaiting for the model...", flush=True)

stream = ollama.chat(
    model=MODEL,
    messages=[{"role": "user", "content": TASK}],
    think=False,
    stream=True,
)

for chunk in stream:
    print(chunk.message.content, end="", flush=True)
print()