from __future__ import annotations

import networkx as nx

import persistence
from schemas import AgentResult, NodeState


def test_session_store_round_trip(tmp_path, monkeypatch):
    monkeypatch.setattr(persistence, "SESSIONS_ROOT", tmp_path / "_s")

    store = persistence.SessionStore("sess-1")
    store.write_query("Compare 3 laptops under 80000")

    graph = nx.DiGraph()
    graph.add_node(
        "n:1",
        skill="formatter",
        inputs=["USER_QUERY"],
        status="complete",
        result=AgentResult(
            success=True,
            agent_name="formatter",
            output={"final_answer": "table"},
            elapsed_s=1.2,
        ),
    )
    store.write_graph(graph)

    store.write_node(
        NodeState(
            node_id="n:1",
            skill="formatter",
            status="complete",
            inputs=["USER_QUERY"],
            result=AgentResult(
                success=True,
                agent_name="formatter",
                output={"final_answer": "table"},
                elapsed_s=1.2,
            ),
            prompt_sent="prompt",
            started_at=10.0,
            completed_at=11.0,
        )
    )

    assert store.read_query() == "Compare 3 laptops under 80000"

    loaded_graph = store.read_graph()
    assert loaded_graph is not None
    loaded_result = loaded_graph.nodes["n:1"]["result"]
    assert isinstance(loaded_result, AgentResult)
    assert loaded_result.output["final_answer"] == "table"

    loaded_nodes = store.read_all_nodes()
    assert len(loaded_nodes) == 1
    assert loaded_nodes[0].prompt_sent == "prompt"
