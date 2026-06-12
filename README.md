# Browser Comparison Agent

This workspace packages the Session 9 browser skill into the Session 8 DAG
orchestrator for the laptop-comparison assignment.

## What it does

- Runs `Planner -> Browser -> Distiller -> Critic -> Formatter`
- Persists each run under `_s/<session_id>/`
- Generates a Markdown replay report for the latest run
- Produces a final comparison table for 3 laptops under 80000 INR

## Setup

```bash
uv sync --extra dev
uv run playwright install chromium
```

This workspace now uses the refreshed `.venv` on Python `3.12`, which is the
closest local match to the original S8/S9 shared-code dependency stack.

Start the gateway in a separate shell if you want end-to-end runs:

```bash
cd D:\Projects\EAGv3\S9\llm_gatewayV9
uv run python main.py
```

## Run

```bash
python browser_agent.py "Compare 3 laptops under 80000 INR using live browser actions"
```

Resume a session:

```bash
python browser_agent.py --resume <session_id> "Continue the comparison"
```

## Output

- `_s/<session_id>/query.txt`
- `_s/<session_id>/graph.json`
- `_s/<session_id>/nodes/*.json`
- `_s/<session_id>/browser/...` browser artifacts
- `_s/<session_id>/replay_report.md`
- `replay_report.md` latest replay copy at repo root

## Validation

Focused local validation is captured in `VALIDATION.md`.
