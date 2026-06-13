"""Framework-free client for llm_gatewayV9.

Plain httpx — no LangChain, no provider SDKs. The shipped Browser skill
talks to the gateway over HTTP, the same way every other S-session skill
does. Provider rotation, retries, agent tagging are the gateway's job.

Two methods: `vision()` hits /v1/vision for Layer-3 set-of-marks calls,
`chat()` hits /v1/chat for Layer-2b a11y-text calls (no image, cheaper,
doesn't require a vision-capable provider). `cost_by_agent()` queries the
gateway's V8 ledger so tests can pull real numbers.
"""
from __future__ import annotations

from dataclasses import dataclass
import asyncio
import os
from typing import Any, Optional

import httpx

DEFAULT_PROVIDER_ORDER = ("gemini", "nvidia", "groq", "cerebras", "openrouter", "github")
DEFAULT_ATTEMPT_TIMEOUT = 30.0


@dataclass
class GatewayResult:
    """Normalised reply from either /v1/vision or /v1/chat."""
    parsed: dict | None
    text: str
    provider: str
    model: str
    latency_ms: int
    input_tokens: int
    output_tokens: int


# Back-compat alias — the early SoM driver imports `VisionResult`.
VisionResult = GatewayResult


class V9Client:
    """One client, two methods: vision() and chat(). Both speak to V9."""
    def __init__(
        self,
        base_url: str = "http://localhost:8109",
        agent: str = "s9_browser",
        timeout: float = 120.0,
        session: Optional[str] = None,
    ):
        self.base_url = base_url.rstrip("/")
        self.agent = agent
        self.timeout = timeout
        # Default session tag for ledger attribution. Per-call overrides win.
        self.session = session

    @staticmethod
    def _normalise(d: dict) -> GatewayResult:
        return GatewayResult(
            parsed=d.get("parsed"),
            text=d.get("text") or "",
            provider=d.get("provider", ""),
            model=d.get("model", ""),
            latency_ms=int(d.get("latency_ms") or 0),
            input_tokens=int(d.get("input_tokens") or 0),
            output_tokens=int(d.get("output_tokens") or 0),
        )

    async def vision(
        self,
        image_data_url: str,
        prompt: str,
        *,
        schema: Optional[dict] = None,
        schema_name: str = "out",
        system: Optional[str] = None,
        max_tokens: int = 1024,
        session: Optional[str] = None,
        model: Optional[str] = None,
        provider: Optional[str] = None,
    ) -> GatewayResult:
        body: dict[str, Any] = {
            "image": image_data_url,
            "prompt": prompt,
            "max_tokens": max_tokens,
            "temperature": 0.0,
            "agent": self.agent,
        }
        if schema:        body["schema"] = schema
        if schema:        body["schema_name"] = schema_name
        if system:        body["system"] = system
        s = session or self.session
        if s:             body["session"] = s
        if model:         body["model"] = model
        if provider:      body["provider"] = provider

        data = await self._post_with_failover("/v1/vision", body)
        return self._normalise(data)

    async def chat(
        self,
        prompt: str,
        *,
        schema: Optional[dict] = None,
        schema_name: str = "out",
        system: Optional[str] = None,
        max_tokens: int = 1024,
        session: Optional[str] = None,
        model: Optional[str] = None,
        provider: Optional[str] = None,
    ) -> GatewayResult:
        """Plain text-only call. Used by the Layer-2b a11y driver: legend +
        goal in, action JSON out. Skipping the image cuts ~1K input tokens
        per turn vs vision()."""
        body: dict[str, Any] = {
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": max_tokens,
            "temperature": 0.0,
            "agent": self.agent,
        }
        if schema:
            body["response_format"] = {
                "type": "json_schema", "schema": schema,
                "name": schema_name, "strict": True,
            }
        if system:    body["system"] = system
        s = session or self.session
        if s:         body["session"] = s
        if model:     body["model"] = model
        if provider:  body["provider"] = provider

        data = await self._post_with_failover("/v1/chat", body)
        return self._normalise(data)

    async def _post_with_failover(self, path: str, body: dict[str, Any]) -> dict:
        transient_statuses = {429, 500, 502, 503, 504}
        last_error: Exception | None = None
        timeout = min(self.timeout, _attempt_timeout())
        async with httpx.AsyncClient(timeout=timeout) as client:
            for attempt_body in _attempt_bodies(body):
                try:
                    response = await client.post(f"{self.base_url}{path}", json=attempt_body)
                    response.raise_for_status()
                    return response.json()
                except httpx.HTTPStatusError as exc:
                    last_error = exc
                    if exc.response.status_code not in transient_statuses:
                        raise
                except (httpx.TimeoutException, httpx.TransportError) as exc:
                    last_error = exc
                await asyncio.sleep(0.5)
        if last_error:
            raise last_error
        raise RuntimeError(f"gateway request failed for {path}")

    async def cost_by_agent(self, agent: Optional[str] = None,
                            session: Optional[str] = None) -> dict:
        """Pull the V9 ledger for this agent/session — tests use it to
        report real numbers rather than wall-clock estimates."""
        params: dict[str, Any] = {}
        if agent:   params["agent"] = agent
        if session: params["session"] = session
        async with httpx.AsyncClient(timeout=self.timeout) as c:
            r = await c.get(f"{self.base_url}/v1/cost/by_agent", params=params)
            r.raise_for_status()
            return r.json()


# Back-compat alias.
V9VisionClient = V9Client


def _provider_order() -> list[str]:
    raw = os.getenv("LLM_ORDER") or ",".join(DEFAULT_PROVIDER_ORDER)
    return [item.strip().strip("\"'") for item in raw.split(",") if item.strip().strip("\"'")]


def _attempt_timeout() -> float:
    raw = os.getenv("LLM_GATEWAY_ATTEMPT_TIMEOUT", str(DEFAULT_ATTEMPT_TIMEOUT))
    try:
        return max(5.0, float(raw))
    except ValueError:
        return DEFAULT_ATTEMPT_TIMEOUT


def _attempt_bodies(body: dict[str, Any]) -> list[dict[str, Any]]:
    attempts = [dict(body)]
    explicit = body.get("provider")
    existing = {explicit} if explicit else {None}
    for provider in _provider_order():
        if not provider or provider in existing:
            continue
        candidate = dict(body)
        candidate["provider"] = provider
        attempts.append(candidate)
        existing.add(provider)
    return attempts
