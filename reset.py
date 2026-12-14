from pathlib import Path

shop = Path("shop")
shop.mkdir(exist_ok=True)

FILES = {
    "cart.py": '''def total(price):
    return price - 10  # bug: should be 10% off
''',
    "test_cart.py": '''from cart import total

assert total(500) == 450, f"expected 450, got {total(500)}"
assert total(1000) == 900, f"expected 900, got {total(1000)}"
print("PASS")
''',
    "AGENTS.md": '''You are a coding agent. Read files before editing.
Never claim success without proof.
''',
}

for name, text in FILES.items():
    (shop / name).write_text(text)
for name in ("PROGRESS.md", "trace.jsonl"):
    (shop / name).unlink(missing_ok=True)
print("shop/ reset")