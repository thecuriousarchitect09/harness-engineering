import json, subprocess, sys
from pathlib import Path
import ollama

MODEL = "qwen3:8b"
LEVEL = int(sys.argv[1]) if len(sys.argv) > 1 else 5
ROOT = Path("shop").resolve()
PROGRESS, TRACE = ROOT / "PROGRESS.md", ROOT / "trace.jsonl"
EDITABLE, MAX_STEPS = {"cart.py"}, 10
TASK = "The cart in cart.py should give a 10% discount, but it doesn't. Fix it."

def safe(path):
    p = (ROOT / path).resolve()
    if not p.is_relative_to(ROOT):
        raise ValueError("path is outside the project")
    return p

def read_file(path: str) -> str:
    """Read a file. The project has cart.py and test_cart.py."""
    return safe(path).read_text()[:4000]

def write_file(path: str, content: str) -> str:
    """Replace the whole content of a file."""
    p = safe(path)
    if LEVEL >= 4:  # guardrails
        if p.name not in EDITABLE:
            return "BLOCKED: you may only edit cart.py. Tests are read-only."
        print(content)
        if input(f"Allow write to {path}? [y/N] ") != "y":
            return "BLOCKED: the human said no."
    p.write_text(content)
    return "saved"

def run_tests():  # verification
    r = subprocess.run([sys.executable, "test_cart.py"], cwd=ROOT,
                       capture_output=True, text=True, timeout=30)
    return r.returncode == 0, (r.stdout + r.stderr)[-1500:]

def log(**event):  # observability
    print("  ", event, flush=True)
    with TRACE.open("a") as f:
        f.write(json.dumps(event) + "\n")

def note(text):  # memory
    if LEVEL >= 5:
        with PROGRESS.open("a") as f:
            f.write("- " + text + "\n")

def run(task):
    tools = {"read_file": read_file, "write_file": write_file}
    system = (ROOT / "AGENTS.md").read_text()  # project rules
    if LEVEL >= 5 and PROGRESS.exists():
        system += "\nEarlier progress:\n" + PROGRESS.read_text()[-2000:]
    messages = [{"role": "system", "content": system},
                {"role": "user", "content": task}]

    for step in range(1, MAX_STEPS + 1):  # agent loop with a hard limit
        for old in messages[:-6]:  # trim stale tool output
            if isinstance(old, dict) and old["role"] == "tool":
                old["content"] = "[old output trimmed]"
        print(f"[step {step}] thinking...", flush=True)
        msg = ollama.chat(model=MODEL, messages=messages,
                          tools=list(tools.values()), think=False).message
        messages.append(msg)

        if not msg.tool_calls:  # the model says it is finished
            passed, output = run_tests()
            log(step=step, check="tests", passed=passed)
            if passed:
                note(f"Passed: {task}")
                return "Done. Tests pass."
            note(f"Tests failed: {output.strip().splitlines()[-1]}")
            messages.append({"role": "user",
                             "content": f"Tests fail:\n{output}\nFix cart.py."})
            continue

        for call in msg.tool_calls:
            name, args = call.function.name, call.function.arguments
            try:
                result = tools[name](**args)
            except Exception as e:  # errors go back to the model
                result = f"ERROR: {e!r}"
            log(step=step, tool=name, result=result[:200])
            if name == "write_file":
                note(f"write {args.get('path')}: {result}")
            messages.append({"role": "tool", "tool_name": name, "content": result})

    return "Stopped: step limit reached. A human should look."

if __name__ == "__main__":
    print(run(TASK))