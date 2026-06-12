"""Replay helpers for persisted orchestrator sessions."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

from gateway import LLM
from persistence import SESSIONS_ROOT, SessionStore, list_sessions
from schemas import NodeState


def _print_block(i: int, n: int, st: NodeState) -> None:
    result = st.result
    elapsed = f"{result.elapsed_s:.1f}s" if result and result.elapsed_s else "-"
    provider = result.provider if result and result.provider else "-"
    print()
    print(f"node {i} / {n}")
    print(f"  agent      {st.skill}")
    print(f"  status     {st.status}")
    print(f"  elapsed    {elapsed}")
    print(f"  provider   {provider}")
    print(f"  retries    {st.retries}")
    print(f"  inputs     {', '.join(st.inputs) or '(none)'}")
    if result and result.error:
        print(f"  error      {result.error[:240]}")
    if result and result.output:
        preview = json.dumps(result.output, ensure_ascii=False, default=str)
        if len(preview) > 500:
            preview = preview[:500] + "..."
        print(f"  output     {preview}")


def _expand_prompt(st: NodeState) -> None:
    print()
    print("-" * 78)
    print(st.prompt_sent or "(no prompt captured)")
    print("-" * 78)


def _expand_output(st: NodeState) -> None:
    print()
    print("-" * 78)
    if st.result and st.result.output:
        print(json.dumps(st.result.output, indent=2, ensure_ascii=False, default=str))
    else:
        print("(no output)")
    print("-" * 78)


def _collect_browser_artifacts(session_id: str) -> list[str]:
    root = SESSIONS_ROOT / session_id / "browser"
    if not root.exists():
        return []
    return sorted(
        str(path.relative_to(SESSIONS_ROOT / session_id)).replace("\\", "/")
        for path in root.rglob("*")
        if path.is_file()
    )


def _browser_summary(states: list[NodeState]) -> tuple[str, int, list[str], list[dict[str, Any]]]:
    browser_states = [st for st in states if st.skill == "browser" and st.result]
    if not browser_states:
        return "unavailable", 0, [], []
    state = browser_states[-1]
    output = state.result.output if state.result else {}
    if state.result and not state.result.success and state.result.error_code == "gateway_blocked":
        path = "blocked"
    else:
        path = output.get("path", "unavailable")
    turns = int(output.get("turns") or 0)
    final_url = output.get("final_url")
    context = [f"final_url: {final_url}"] if isinstance(final_url, str) and final_url else []
    actions = output.get("actions") or []
    return path, turns, context, actions if isinstance(actions, list) else []


def _distilled_data(states: list[NodeState]) -> str:
    distillers = [st for st in states if st.skill == "distiller" and st.result]
    if not distillers:
        return "(no distiller output)"
    return json.dumps(distillers[-1].result.output, indent=2, ensure_ascii=False, default=str)


def _final_answer(states: list[NodeState]) -> str:
    formatters = [st for st in states if st.skill == "formatter" and st.result]
    if not formatters:
        return "(no formatter output)"
    answer = formatters[-1].result.output.get("final_answer")
    if isinstance(answer, str):
        try:
            parsed = json.loads(answer)
        except json.JSONDecodeError:
            parsed = None
        if isinstance(parsed, dict) and isinstance(parsed.get("comparison_table"), list):
            return _comparison_answer(parsed["comparison_table"])
    return answer if isinstance(answer, str) and answer.strip() else "(empty formatter output)"


def _comparison_answer(rows: list[dict[str, Any]]) -> str:
    return "\n\n".join(
        part
        for part in [
            _markdown_table(_rows_with_recommendation_verdict(rows)),
            _recommendation_verdict(rows),
        ]
        if part
    )


def _markdown_table(rows: list[dict[str, Any]]) -> str:
    if not rows:
        return "(empty table)"
    headers = list(rows[0])
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    for row in rows:
        lines.append("| " + " | ".join(str(row.get(header, "")) for header in headers) + " |")
    return "\n".join(lines)


def _find_header(headers: list[str], *needles: str) -> str | None:
    for header in headers:
        normalized = header.lower().replace("_", " ").replace("-", " ")
        if any(needle in normalized for needle in needles):
            return header
    return None


def _parse_number(value: Any) -> float | None:
    if isinstance(value, (int, float)):
        return float(value)
    if not isinstance(value, str):
        return None
    match = re.search(r"\d+(?:,\d{2,3})*(?:\.\d+)?|\d+(?:\.\d+)?", value)
    if not match:
        return None
    try:
        return float(match.group(0).replace(",", ""))
    except ValueError:
        return None


def _rank_rows(rows: list[dict[str, Any]]) -> tuple[int | None, str | None, str | None]:
    if not rows:
        return None, None, None
    headers = list(rows[0])
    rating_key = _find_header(headers, "rating", "review score", "score")
    price_key = _find_header(headers, "price", "cost", "amount")
    scored = []
    for index, row in enumerate(rows):
        rating = _parse_number(row.get(rating_key)) if rating_key else None
        price = _parse_number(row.get(price_key)) if price_key else None
        scored.append((index, rating, price))

    valid_ratings = [entry for entry in scored if entry[1] is not None and entry[1] > 0]
    if valid_ratings:
        best = sorted(valid_ratings, key=lambda entry: (-entry[1], entry[2] if entry[2] is not None else float("inf")))[0]
        return best[0], rating_key, price_key

    priced = [entry for entry in scored if entry[2] is not None]
    if priced:
        best = sorted(priced, key=lambda entry: entry[2])[0]
        return best[0], rating_key, price_key

    return None, rating_key, price_key


def _rows_with_recommendation_verdict(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if not rows or not all(isinstance(row, dict) for row in rows):
        return rows
    best_index, rating_key, price_key = _rank_rows(rows)
    if not rating_key and not price_key:
        return rows
    verdict_key = "Recommendation Verdict"
    if verdict_key in rows[0]:
        return rows
    has_positive_rating = any(
        (_parse_number(row.get(rating_key)) or 0) > 0 for row in rows
    ) if rating_key else False
    enriched = []
    for index, row in enumerate(rows):
        verdict = "Comparable option"
        if index == best_index and has_positive_rating:
            verdict = "Recommended: highest rating"
        elif index == best_index:
            verdict = "Tentative pick: ratings unavailable; lowest price"
        elif rating_key and (_parse_number(row.get(rating_key)) or 0) <= 0:
            verdict = "No rating verdict available"
        elif has_positive_rating:
            verdict = "Lower rating than recommendation"
        enriched.append({**row, verdict_key: verdict})
    return enriched


def _recommendation_verdict(rows: list[dict[str, Any]]) -> str:
    if not rows or not all(isinstance(row, dict) for row in rows):
        return ""
    best_index, rating_key, price_key = _rank_rows(rows)
    if best_index is None:
        return ""
    headers = list(rows[0])
    title_key = _find_header(headers, "title", "name", "model", "item", "product") or headers[0]
    best = rows[best_index]
    best_name = str(best.get(title_key, "the top option"))
    rating_values = [
        _parse_number(row.get(rating_key)) for row in rows
    ] if rating_key else []
    has_positive_rating = any((value or 0) > 0 for value in rating_values)
    if has_positive_rating:
        rating = best.get(rating_key, "available rating")
        return (
            "### Recommendation Verdict\n"
            f"- Recommended: {best_name} based on the strongest available rating ({rating}), "
            "using price as a tie-breaker."
        )
    if rating_key:
        return (
            "### Recommendation Verdict\n"
            f"- Rating verdict: source ratings are zero or unavailable for all compared rows, "
            f"so no rating-based winner can be claimed.\n"
            f"- Tentative pick: {best_name} based on the lowest available price; rerun with "
            "products that expose customer ratings if rating must decide the final recommendation."
        )
    if price_key:
        return (
            "### Recommendation Verdict\n"
            f"- Tentative pick: {best_name} based on the lowest available price; no rating field "
            "was available for a rating-based verdict."
        )
    return ""


def _planner_dag(session_id: str) -> str:
    graph = SessionStore(session_id).read_graph()
    if graph is None:
        return "(graph unavailable)"
    node_lines = []
    for node_id, attrs in sorted(graph.nodes(data=True), key=lambda item: item[0]):
        label = attrs.get("metadata", {}).get("label") if isinstance(attrs.get("metadata"), dict) else None
        node_lines.append(f"- {node_id}: {attrs.get('skill', '?')}" + (f" [{label}]" if label else ""))
    edge_lines = [
        f"- {src} -> {dst}"
        for src, dst in sorted(graph.edges(), key=lambda pair: (pair[0], pair[1]))
    ]
    blocks = ["Nodes:"] + node_lines
    if edge_lines:
        blocks += ["", "Edges:"] + edge_lines
    return "\n".join(blocks)


def _cost_summary(session_id: str) -> str:
    try:
        summary = LLM().cost_by_agent(session=session_id)
    except Exception as exc:
        return f"unavailable ({type(exc).__name__}: {exc})"
    return json.dumps(summary, indent=2, ensure_ascii=False, default=str)


def format_replay(session_id: str) -> str:
    store = SessionStore(session_id)
    states = store.read_all_nodes()
    query = store.read_query() or "(missing query)"
    browser_path, browser_turns, browser_context, browser_actions = _browser_summary(states)
    artifacts = _collect_browser_artifacts(session_id)

    action_lines = []
    for entry in browser_actions:
        turn = entry.get("turn", "?")
        actions = entry.get("actions") or []
        outcome = entry.get("outcome", "")
        action_lines.append(f"- turn {turn}: {json.dumps(actions, ensure_ascii=False)}")
        if outcome:
            action_lines.append(f"- outcome {turn}: {str(outcome)[:300]}")
    if not action_lines:
        action_lines.append("- (no browser actions captured)")

    artifact_lines = [f"- {item}" for item in artifacts] or ["- (no browser artifacts saved)"]
    if browser_context:
        artifact_lines = [f"- {line}" for line in browser_context] + artifact_lines

    architecture_note = (
        "The run uses `flow.Executor` to build a DAG at runtime: Planner routes the task, "
        "Browser chooses the cheapest working layer in its extract -> deterministic -> a11y -> "
        "vision cascade, Distiller normalizes product fields, Critic validates them, and Formatter "
        "renders the final comparison."
    )

    return "\n".join(
        [
            f"# Replay Report: {session_id}",
            "",
            "## Original User Goal",
            query,
            "",
            "## Planner DAG",
            _planner_dag(session_id),
            "",
            "## Browser Path Chosen",
            f"- path: {browser_path}",
            f"- turn_count: {browser_turns}",
            "",
            "## Browser Actions Taken",
            *action_lines,
            "",
            "## Screenshots Or Page-State Logs",
            *artifact_lines,
            "",
            "## Extracted Data",
            "```json",
            _distilled_data(states),
            "```",
            "",
            "## Final Comparison Table",
            _final_answer(states),
            "",
            "## Turn Count And Cost Summary",
            f"- nodes_executed: {len(states)}",
            f"- browser_turns: {browser_turns}",
            "```json",
            _cost_summary(session_id),
            "```",
            "",
            "## Architecture Note",
            architecture_note,
        ]
    )


def write_replay_report(session_id: str, *, output_path: Path | None = None) -> Path:
    report = format_replay(session_id)
    path = output_path or (SESSIONS_ROOT / session_id / "replay_report.md")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(report, encoding="utf-8")
    return path


def replay(session_id: str) -> int:
    store = SessionStore(session_id)
    states = store.read_all_nodes()
    if not states:
        print(f"replay: no nodes under {SESSIONS_ROOT / session_id}", file=sys.stderr)
        return 2

    query = store.read_query() or ""
    print(f"session  {session_id}")
    print(f"query    {query[:200]}")
    print(f"nodes    {len(states)}")
    print()
    print("press enter to advance, p to expand prompt, o to expand output, q to quit")

    i = 0
    while i < len(states):
        state = states[i]
        _print_block(i + 1, len(states), state)
        try:
            command = input("> ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if command == "q":
            return 0
        if command == "p":
            _expand_prompt(state)
            continue
        if command == "o":
            _expand_output(state)
            continue
        i += 1

    print("\n(end of session)")
    return 0


def main() -> int:
    args = sys.argv[1:]
    if not args:
        sessions = list_sessions()
        if not sessions:
            print(f"replay: no sessions under {SESSIONS_ROOT}", file=sys.stderr)
            return 2
        print("available sessions:")
        for session_id in sessions:
            print(f"  {session_id}")
        print("\nusage: uv run python replay.py <session_id>")
        return 0
    return replay(args[0])


if __name__ == "__main__":
    sys.exit(main())
