from pathlib import Path
import ollama

MODEL = "qwen3:8b"
TASK = "The cart in cart.py should give a 10% discount, but it doesn't. Fix it."
ROOT = Path("shop").resolve()

def safe(path):
    p = (ROOT / path).resolve()
    if not p.is_relative_to(ROOT):
        raise ValueError("path is outside the project")
    return p

def read_file(path: str) -> str:
    """Read a file in the project.

    Args:
        path: file name, for example cart.py
    """
    return safe(path).read_text()

def write_file(path: str, content: str) -> str:
    """Replace the whole content of a file in the project.

    Args:
        path: file name, for example cart.py
        content: the full new content of the file
    """
    safe(path).write_text(content)
    return "saved"

TOOLS = {"read_file": read_file, "write_file": write_file}

messages = [{"role": "user", "content": TASK}]
print("TASK:", TASK, flush=True)

for step in range(1, 9):  # the agent loop
    print(f"\n[step {step}] thinking...", flush=True)
    msg = ollama.chat(model=MODEL, messages=messages,
                      tools=list(TOOLS.values()), think=False).message
    messages.append(msg)

    if not msg.tool_calls:  # no more requests: the model is finished
        print("MODEL:", msg.content)
        break

    for call in msg.tool_calls:
        name, args = call.function.name, call.function.arguments
        print(f"TOOL: {name}({args.get('path')})", flush=True)
        try:
            result = TOOLS[name](**args)
        except Exception as e:
            result = f"ERROR: {e!r}"
        print(result)
        messages.append({"role": "tool", "tool_name": name, "content": result})
else:
    print("Stopped: step limit reached.")