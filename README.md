# Harness Engineering Demo

The same local model, the same bug, and a harness built one layer at a time.

**Agent = Model + Harness**

## The bug

A cart should give a 10% discount, but it subtracts ₹10 instead.
A ₹500 cart shows ₹490 when it should show ₹450.

## Requirements

- Python 3.9+
- [Ollama](https://ollama.com), installed and running
- A model with tool calling (default: `qwen3:8b`)

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
ollama pull qwen3:8b
python reset.py                # creates shop/ with the buggy code
```

## Run the journey

| Step | Command | What it shows |
|---|---|---|
| 1. Model only | `python harness_blind_genius.py` | It can't see your files |
| 2. Tools and loop | `python harness_hands.py` | It can read and edit, but nothing is checked |
| 3. Verification | `python harness.py 3` | Tests run and errors go back to the model |
| 4. Guardrails | `python harness.py 4` | Tests are read-only and you approve writes |
| 5. Memory | `python harness.py 5` | Progress is saved between runs |

Run `python reset.py` between steps.
To see memory work, run level 5 twice without resetting.

## Measure it

```bash
python eval.py 3     # also try 4 and 5
```

This runs the task 10 times and counts the passes. It resets `shop/` before
each run and approves writes automatically, so use it only on this demo project.

## Extras

- `reviewer.py`: a second model call with fresh context reviews the code
- `mcp_server.py`: a small MCP server that exposes the cart code. Connect it
  from an MCP client; `harness.py` doesn't use it.

## Files

```text
requirements.txt          dependencies
reset.py                  creates and restores shop/
harness_blind_genius.py   model only
harness_hands.py          tools and agent loop
harness.py                levels 3 to 5
eval.py                   10-run score
reviewer.py               subagent demo
mcp_server.py             MCP demo
shop/cart.py              the buggy code
shop/test_cart.py         the tests
shop/AGENTS.md            project rules
shop/PROGRESS.md          memory, written at level 5
shop/trace.jsonl          log of every action
```

## Safety

This is a teaching demo, not a secure sandbox. `harness.py` and `eval.py` run
model-written code on your machine. Use a container or a throwaway VM with no
network if you want real isolation.

## Troubleshooting

| Problem | Try |
|---|---|
| Nothing prints for a long time | Check `ollama ps`. On CPU, use `qwen3:4b` and change the model name in the code |
| Connection error | Open the Ollama app or run `ollama serve` |
| Error about `think` | `pip install -U ollama` |

## Run

pip install -r requirements.txt   # inside your venv
python reset.py
python harness_blind_genius.py
python harness_hands.py
python reset.py
python harness.py 3               # then 4 and 5, resetting as needed
python eval.py 3