"""On-disk session persistence for the orchestrator."""

from __future__ import annotations

import json
import os
import time
from pathlib import Path

import networkx as nx

from schemas import AgentResult, NodeState

SESSIONS_ROOT = Path(__file__).parent / "_s"


class SessionLoadError(RuntimeError):
    """Raised when a persisted session cannot be safely loaded."""


def _atomic_write(path: Path, data: bytes | str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    if isinstance(data, bytes):
        with open(tmp, "wb") as handle:
            handle.write(data)
    else:
        with open(tmp, "w", encoding="utf-8") as handle:
            handle.write(data)
    last_error: OSError | None = None
    for _ in range(5):
        try:
            os.replace(tmp, path)
            return
        except PermissionError as exc:
            last_error = exc
            time.sleep(0.2)
    if last_error is not None:
        raise last_error


class SessionStore:
    """Stores one session under `_s/<session_id>/`."""

    def __init__(self, session_id: str):
        self.session_id = session_id
        self.dir = SESSIONS_ROOT / session_id
        self.nodes_dir = self.dir / "nodes"
        self.dir.mkdir(parents=True, exist_ok=True)
        self.nodes_dir.mkdir(parents=True, exist_ok=True)

    @property
    def query_path(self) -> Path:
        return self.dir / "query.txt"

    @property
    def graph_path(self) -> Path:
        return self.dir / "graph.json"

    @property
    def legacy_graph_path(self) -> Path:
        return self.dir / "graph.pkl"

    def write_query(self, query: str) -> None:
        _atomic_write(self.query_path, query)

    def read_query(self) -> str:
        if not self.query_path.exists():
            return ""
        return self.query_path.read_text(encoding="utf-8")

    def write_graph(self, graph_obj: nx.DiGraph) -> None:
        serialisable = nx.DiGraph()
        for node_id, attrs in graph_obj.nodes(data=True):
            data = dict(attrs)
            if isinstance(data.get("result"), AgentResult):
                data["result"] = data["result"].model_dump(mode="json")
                data["_result_typed"] = True
            serialisable.add_node(node_id, **data)
        for src, dst, attrs in graph_obj.edges(data=True):
            serialisable.add_edge(src, dst, **attrs)
        payload = nx.node_link_data(serialisable, edges="edges")
        _atomic_write(self.graph_path, json.dumps(payload, indent=2, default=str))

    def read_graph(self) -> nx.DiGraph | None:
        if self.graph_path.exists():
            payload = json.loads(self.graph_path.read_text(encoding="utf-8"))
            graph = nx.node_link_graph(payload, edges="edges", directed=True)
            for node_id, attrs in graph.nodes(data=True):
                if attrs.pop("_result_typed", False) and isinstance(attrs.get("result"), dict):
                    try:
                        attrs["result"] = AgentResult.model_validate(attrs["result"])
                    except (TypeError, ValueError) as exc:
                        raise SessionLoadError(
                            f"node {node_id} in {self.graph_path} could not be restored: {exc}"
                        ) from exc
            return graph
        if self.legacy_graph_path.exists():
            import pickle

            return pickle.loads(self.legacy_graph_path.read_bytes())
        return None

    def _node_path(self, node_id: str) -> Path:
        try:
            index = int(node_id.split(":", 1)[1])
            return self.nodes_dir / f"n_{index:03d}.json"
        except (IndexError, ValueError):
            safe = node_id.replace(":", "_").replace("/", "_")
            return self.nodes_dir / f"{safe}.json"

    def write_node(self, state: NodeState) -> None:
        _atomic_write(self._node_path(state.node_id), state.model_dump_json(indent=2))

    def read_node(self, node_id: str) -> NodeState | None:
        path = self._node_path(node_id)
        if not path.exists():
            return None
        return NodeState.model_validate_json(path.read_text(encoding="utf-8"))

    def read_all_nodes(self) -> list[NodeState]:
        import sys

        states: list[NodeState] = []
        for path in sorted(self.nodes_dir.glob("*.json")):
            try:
                states.append(NodeState.model_validate_json(path.read_text(encoding="utf-8")))
            except (OSError, ValueError) as exc:
                print(
                    f"[persistence] WARNING: skipped corrupt node file {path}: "
                    f"{type(exc).__name__}: {exc}",
                    file=sys.stderr,
                )
        return sorted(
            states,
            key=lambda st: (
                st.completed_at if st.completed_at is not None else float("inf"),
                st.started_at if st.started_at is not None else float("inf"),
                st.node_id,
            ),
        )


def list_sessions() -> list[str]:
    if not SESSIONS_ROOT.exists():
        return []
    return sorted(path.name for path in SESSIONS_ROOT.iterdir() if path.is_dir())
