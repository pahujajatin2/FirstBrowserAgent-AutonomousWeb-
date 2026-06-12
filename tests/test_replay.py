from __future__ import annotations

import networkx as nx

import persistence
import replay
from schemas import AgentResult, NodeState


class _FakeLLM:
    def cost_by_agent(self, session=None):
        return {"session": session, "agents": {"browser": {"calls": 2, "usd": 0.0}}}


def test_format_replay_includes_assignment_sections(tmp_path, monkeypatch):
    sessions_root = tmp_path / "_s"
    monkeypatch.setattr(persistence, "SESSIONS_ROOT", sessions_root)
    monkeypatch.setattr(replay, "SESSIONS_ROOT", sessions_root)
    monkeypatch.setattr(replay, "LLM", _FakeLLM)

    store = persistence.SessionStore("sess-2")
    store.write_query("Compare 3 laptops under 80000")

    graph = nx.DiGraph()
    graph.add_node("n:1", skill="planner", inputs=["USER_QUERY"], metadata={"label": "plan"}, status="complete")
    graph.add_node("n:2", skill="browser", inputs=[], metadata={"label": "shop"}, status="complete")
    graph.add_node("n:3", skill="distiller", inputs=["n:2"], metadata={"label": "distilled"}, status="complete")
    graph.add_node("n:4", skill="formatter", inputs=["USER_QUERY", "n:3"], metadata={"label": "out"}, status="complete")
    graph.add_edge("n:1", "n:2")
    graph.add_edge("n:2", "n:3")
    graph.add_edge("n:3", "n:4")
    store.write_graph(graph)

    store.write_node(
        NodeState(
            node_id="n:2",
            skill="browser",
            status="complete",
            result=AgentResult(
                success=True,
                agent_name="browser",
                output={
                    "url": "https://example.com",
                    "goal": "search and compare",
                    "path": "a11y",
                    "turns": 3,
                    "actions": [
                        {"turn": 1, "actions": [{"kind": "search"}], "outcome": "searched"},
                        {"turn": 2, "actions": [{"kind": "filter"}], "outcome": "filtered"},
                    ],
                    "final_url": "https://example.com/item",
                },
            ),
            completed_at=2.0,
        )
    )
    store.write_node(
        NodeState(
            node_id="n:3",
            skill="distiller",
            status="complete",
            result=AgentResult(
                success=True,
                agent_name="distiller",
                output={
                    "items": [
                        {"brand": "A", "model": "One", "price_inr": "79999"},
                        {"brand": "B", "model": "Two", "price_inr": "75999"},
                        {"brand": "C", "model": "Three", "price_inr": "69999"},
                    ],
                    "browser_path": "a11y",
                    "browser_turns": 3,
                    "action_count": 3,
                    "notes": "Taken from product pages.",
                },
            ),
            completed_at=3.0,
        )
    )
    store.write_node(
        NodeState(
            node_id="n:4",
            skill="formatter",
            status="complete",
            result=AgentResult(
                success=True,
                agent_name="formatter",
                output={"final_answer": "| Brand & Model | Price |\n| --- | --- |\n| A One | 79999 |"},
            ),
            completed_at=4.0,
        )
    )

    artifact = sessions_root / "sess-2" / "browser" / "run1" / "a11y" / "turn_01_dom.txt"
    artifact.parent.mkdir(parents=True, exist_ok=True)
    artifact.write_text("state log", encoding="utf-8")

    report = replay.format_replay("sess-2")

    assert "# Replay Report: sess-2" in report
    assert "## Original User Goal" in report
    assert "## Planner DAG" in report
    assert "## Browser Path Chosen" in report
    assert "- path: a11y" in report
    assert "turn_01_dom.txt" in report
    assert "A One" in report
    assert "## Architecture Note" in report


def test_comparison_answer_adds_rating_aware_recommendation():
    answer = replay._comparison_answer(
        [
            {"Title": "A", "Price": "₹70,000", "Rating": "4.1"},
            {"Title": "B", "Price": "₹65,000", "Rating": "4.6"},
            {"Title": "C", "Price": "₹60,000", "Rating": "0"},
        ]
    )

    assert "Recommendation Verdict" in answer
    assert "Recommended: highest rating" in answer
    assert "Recommended: B based on the strongest available rating (4.6)" in answer


def test_comparison_answer_calls_out_missing_rating_verdict():
    answer = replay._comparison_answer(
        [
            {"Title": "A", "Price": "₹70,000", "Rating": "0"},
            {"Title": "B", "Price": "₹65,000", "Rating": "0"},
        ]
    )

    assert "Rating verdict: source ratings are zero or unavailable" in answer
    assert "Tentative pick: B based on the lowest available price" in answer
