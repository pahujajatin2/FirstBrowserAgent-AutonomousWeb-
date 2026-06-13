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

## Browser Layers

The Browser skill uses a cheapest-correct-path cascade. Each layer has a
different cost and capability profile:

| Layer | Purpose | When Used | Evidence in This Workspace |
| --- | --- | --- | --- |
| Layer 1: Extract | Cheap static fetch with `httpx` + `trafilatura`; no browser and no LLM. | Static pages where the user only needs readable content and no visible interaction. | Implemented as the first Browser path. Interactive assignment queries intentionally skip it because they require search/open/filter actions. |
| Layer 2A: Deterministic | Playwright browser automation with selectors and generic page heuristics; no LLM action planning. | Search pages, filters, sortable/catalog pages, product/model/detail-page workflows where DOM links and text are usable. | Successful assignment and stress runs below used `path: deterministic`. |
| Layer 2B: A11y | Playwright accessibility tree plus text LLM decisions. | Dynamic pages where deterministic selectors are insufficient but semantic controls are exposed to screen readers. | Implemented fallback; artifacts appear under `_s/<session_id>/browser/.../a11y/` when invoked. Not needed for the successful final runs because Layer 2A completed. |
| Layer 3: Vision/SoM | Screenshot with set-of-marks plus VLM. | Canvas-heavy or visually driven pages where the accessibility tree is not enough. | Implemented final fallback. Not needed for the successful final runs; reserved for blocked/non-semantic UI cases. |

## Successful Browser Sessions

Latest successful validation runs:

| Query | Session | Browser Path | Replay Evidence |
| --- | --- | --- | --- |
| Compare 3 laptops under 80000 INR on Reliance Digital. | `s8-695ac054` | `deterministic` / Layer 2A, 6 browser turns | `_s/s8-695ac054/replay_report.md` |
| Compare 5 AI coding tools by free plan and paid plan. | `s8-15dbc9af` | `deterministic` / Layer 2A, 13 browser turns | `_s/s8-15dbc9af/replay_report.md` |
| Compare top 3 Hugging Face text-generation models sorted by likes. | `s8-81189a5e` | `deterministic` / Layer 2A, 9 browser turns | `_s/s8-81189a5e/replay_report.md` |
| Compare 5 CNC/VMC training institutes in Bangalore. | `s8-5c0a8e4d` | `deterministic` / Layer 2A, 13 browser turns | `_s/s8-5c0a8e4d/replay_report.md` |

These runs confirm the Browser-first assignment path: visible browser actions
were recorded, replay reports were generated, and MCP tools were used only for
discovery/verification support where helpful.

## Validation

Focused local validation is captured in `VALIDATION.md`.
