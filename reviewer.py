from pathlib import Path
import ollama

code = Path("shop/cart.py").read_text()

review = ollama.chat(
    model="qwen3:8b",
    messages=[
        {"role": "system", "content": "You review code. Be strict and brief."},
        {"role": "user", "content": f"Should give a 10% discount:\n{code}"},
    ],
    think=False,
)
print(review.message.content)