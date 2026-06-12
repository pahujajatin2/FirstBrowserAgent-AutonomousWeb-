from __future__ import annotations

from flow import Graph
from recovery import plan_recovery
from schemas import AgentResult


def _add_completed(graph: Graph, skill: str, output: dict) -> str:
    node_id = graph.add_node(skill, inputs=[])
    graph.g.nodes[node_id]["status"] = "complete"
    graph.g.nodes[node_id]["result"] = AgentResult(
        success=True,
        agent_name=skill,
        output=output,
        elapsed_s=0.1,
    )
    return node_id


def _add_failed(graph: Graph, skill: str, error: str) -> str:
    node_id = graph.add_node(skill, inputs=[])
    graph.g.nodes[node_id]["status"] = "failed"
    graph.g.nodes[node_id]["result"] = AgentResult(
        success=False,
        agent_name=skill,
        error=error,
        elapsed_s=0.1,
    )
    return node_id


def _simulate_recovery_block(graph: Graph, failed_node_id: str) -> str:
    failed = graph.g.nodes[failed_node_id]
    decision = plan_recovery(
        failed_skill=failed["skill"],
        error_text=failed["result"].error or "",
        failed_node_id=failed_node_id,
    )
    assert decision.action == "replan"
    prior_complete = [
        node
        for node, data in graph.g.nodes(data=True)
        if data.get("status") == "complete"
        and data["skill"] not in ("planner", "critic")
        and isinstance(data.get("result"), AgentResult)
    ]
    recovery_inputs = ["USER_QUERY"] + prior_complete
    return graph.add_node(
        "planner",
        inputs=recovery_inputs,
        metadata={
            "failure_report": decision.failure_report,
            "recovers": failed_node_id,
            "recovery_reason": decision.reason,
            "prior_complete": prior_complete,
        },
    )


def test_recovery_planner_carries_prior_complete_siblings():
    graph = Graph()
    seed = _add_completed(graph, "planner", {"rationale": "seed"})
    ok_a = _add_completed(graph, "researcher", {"question": "A", "findings": "A data"})
    ok_b = _add_completed(graph, "researcher", {"question": "B", "findings": "B data"})
    failed = _add_failed(graph, "researcher", "search backend returned nothing")

    recovery = _simulate_recovery_block(graph, failed)
    inputs = graph.g.nodes[recovery]["inputs"]

    assert inputs[0] == "USER_QUERY"
    assert ok_a in inputs
    assert ok_b in inputs
    assert failed not in inputs
    assert seed not in inputs
    assert graph.g.nodes[recovery]["metadata"]["prior_complete"] == [ok_a, ok_b]
    preds = set(graph.g.predecessors(recovery))
    assert ok_a in preds and ok_b in preds


def test_recovery_planner_excludes_critics_from_prior_complete():
    graph = Graph()
    _add_completed(graph, "planner", {"rationale": "seed"})
    ok_researcher = _add_completed(graph, "researcher", {"findings": "..."})
    critic = _add_completed(graph, "critic", {"verdict": "pass"})
    failed = _add_failed(graph, "researcher", "fetch_url returned empty body")

    recovery = _simulate_recovery_block(graph, failed)
    inputs = graph.g.nodes[recovery]["inputs"]

    assert ok_researcher in inputs
    assert critic not in inputs


def test_recovery_planner_with_no_prior_successes_falls_back_to_user_query_only():
    graph = Graph()
    _add_completed(graph, "planner", {"rationale": "seed"})
    failed = _add_failed(graph, "researcher", "no usable findings returned")

    recovery = _simulate_recovery_block(graph, failed)
    inputs = graph.g.nodes[recovery]["inputs"]

    assert inputs == ["USER_QUERY"]
    assert graph.g.nodes[recovery]["metadata"]["prior_complete"] == []
