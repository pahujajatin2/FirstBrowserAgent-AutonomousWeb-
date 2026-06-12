from __future__ import annotations

from flow import Graph
from schemas import AgentResult
from skills import SkillRegistry


def _ok_result(skill: str) -> AgentResult:
    return AgentResult(success=True, agent_name=skill, output={"ok": True}, elapsed_s=0.1)


def test_critic_spliced_on_pre_planned_distiller_to_formatter():
    registry = SkillRegistry()
    graph = Graph()

    researcher = graph.add_node("researcher", inputs=["USER_QUERY"])
    distiller = graph.add_node("distiller", inputs=[researcher])
    formatter = graph.add_node("formatter", inputs=["USER_QUERY", distiller])

    assert graph.g.has_edge(researcher, distiller)
    assert graph.g.has_edge(distiller, formatter)

    added = graph.extend_from(distiller, _ok_result("distiller"), registry=registry)

    assert not graph.g.has_edge(distiller, formatter)
    critic_nodes = [node for node in added if graph.g.nodes[node]["skill"] == "critic"]
    assert len(critic_nodes) == 1
    critic_node = critic_nodes[0]
    assert graph.g.has_edge(distiller, critic_node)
    assert graph.g.has_edge(critic_node, formatter)
    metadata = graph.g.nodes[critic_node]["metadata"]
    assert metadata["target"] == distiller
    assert metadata["child"] == formatter
    assert "USER_QUERY" in graph.g.nodes[critic_node]["inputs"]
    assert distiller in graph.g.nodes[critic_node]["inputs"]


def test_critic_skipped_when_child_is_already_a_critic():
    registry = SkillRegistry()
    graph = Graph()
    distiller = graph.add_node("distiller", inputs=["USER_QUERY"])
    user_critic = graph.add_node(
        "critic",
        inputs=[distiller],
        metadata={"target": distiller, "child": "<tbd>"},
    )
    formatter = graph.add_node("formatter", inputs=[user_critic])

    pre = sum(1 for _, data in graph.g.nodes(data=True) if data["skill"] == "critic")
    graph.extend_from(distiller, _ok_result("distiller"), registry=registry)
    post = sum(1 for _, data in graph.g.nodes(data=True) if data["skill"] == "critic")
    assert post == pre
    assert graph.g.has_edge(distiller, user_critic)
    assert graph.g.has_edge(user_critic, formatter)


def test_critic_spliced_on_each_outgoing_edge():
    registry = SkillRegistry()
    graph = Graph()
    distiller = graph.add_node("distiller", inputs=["USER_QUERY"])
    formatter_a = graph.add_node("formatter", inputs=[distiller])
    formatter_b = graph.add_node("formatter", inputs=[distiller])

    added = graph.extend_from(distiller, _ok_result("distiller"), registry=registry)
    critic_nodes = [node for node in added if graph.g.nodes[node]["skill"] == "critic"]
    assert len(critic_nodes) == 2
    assert not graph.g.has_edge(distiller, formatter_a)
    assert not graph.g.has_edge(distiller, formatter_b)
    children = {graph.g.nodes[node]["metadata"]["child"] for node in critic_nodes}
    assert children == {formatter_a, formatter_b}


def test_non_critic_skill_does_not_trigger_auto_insertion():
    registry = SkillRegistry()
    graph = Graph()
    researcher = graph.add_node("researcher", inputs=["USER_QUERY"])
    distiller = graph.add_node("distiller", inputs=[researcher])

    graph.extend_from(researcher, _ok_result("researcher"), registry=registry)
    assert graph.g.has_edge(researcher, distiller)
    critics = [node for node, data in graph.g.nodes(data=True) if data["skill"] == "critic"]
    assert critics == []
