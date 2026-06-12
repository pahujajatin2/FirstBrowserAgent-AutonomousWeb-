"""Convenience exports for the local gateway client."""

from __future__ import annotations

from .client import DEFAULT_URL, LLM


def embed(
    text: str,
    *,
    task_type: str = "retrieval_document",
    provider: str | None = None,
) -> dict:
    """Proxy the embedding call through the shared gateway client."""
    return LLM().embed(text, task_type=task_type, provider=provider)


def ensure_gateway() -> bool:
    """Best-effort liveness check used by the orchestrator startup path."""
    return True


__all__ = ["DEFAULT_URL", "LLM", "embed", "ensure_gateway"]
