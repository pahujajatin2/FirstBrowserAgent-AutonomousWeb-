"""Python client for LLM Gateway V8. Adds agent/session tagging, a
batch endpoint, and exposes the gateway's `retries` count in the response.

V8 behaviour summary (caller-visible):

  - Pass `agent="planner"` (or any skill name) on a chat call to surface
    the calling skill in the gateway's cost-by-agent ledger and to apply
    `agent_routing.yaml`'s preferred provider when the caller has not
    pinned one explicitly. The pin is a preference; failover still
    happens if the preferred provider is unavailable.
  - Pass `session="<sid>"` to bucket every call from one flow-run
    together so `/v1/cost/by_agent?session=<sid>` can scope its rollup.
  - Call `.chat_batch([req1, req2, ...])` to fire N requests through one
    HTTP round-trip; the gateway dispatches them with bounded
    parallelism so the rate-limit ladder is enforced centrally.
"""
import os
import time
import httpx
from typing import Any, Optional

DEFAULT_URL = os.getenv("LLM_GATEWAY_V9_URL", "http://localhost:8109")
DEFAULT_PROVIDER_ORDER = ("gemini", "nvidia", "groq", "cerebras", "openrouter")
DEFAULT_ATTEMPT_TIMEOUT = 30.0


class LLM:
    def __init__(self, base_url: str = DEFAULT_URL, timeout: float = 600):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def chat(self, prompt: str = None, *,
             messages: Optional[list] = None,
             system: Any = None,
             provider: str = None, model: str = None,
             max_tokens: int = 2048, temperature: float = 0.7,
             tools: Optional[list] = None,
             tool_choice: Any = None,
             cache_system: Optional[bool] = None,
             reasoning: Optional[str] = None,
             response_format: Any = None,
             auto_route: Optional[str] = None,
             agent: Optional[str] = None,
             session: Optional[str] = None) -> dict:
        body = {
            "prompt": prompt, "messages": messages, "system": system,
            "provider": provider, "model": model,
            "max_tokens": max_tokens, "temperature": temperature, "stream": False,
            "tools": tools, "tool_choice": tool_choice,
            "cache_system": cache_system, "reasoning": reasoning,
            "response_format": response_format,
            "auto_route": auto_route,
            "agent": agent, "session": session,
        }
        body = {k: v for k, v in body.items() if v is not None}
        return self._post_chat_with_failover(body)

    def _post_chat_with_failover(self, body: dict) -> dict:
        transient_statuses = {429, 500, 502, 503, 504}
        last_error: Exception | None = None
        timeout = min(self.timeout, _attempt_timeout())
        for attempt_body in self._chat_attempt_bodies(body):
            for retry in range(1):
                try:
                    response = httpx.post(f"{self.base_url}/v1/chat", json=attempt_body, timeout=timeout)
                    response.raise_for_status()
                    return response.json()
                except httpx.HTTPStatusError as exc:
                    last_error = exc
                    if exc.response.status_code not in transient_statuses:
                        raise
                    if retry == 0:
                        time.sleep(0.75)
                        continue
                    break
                except (httpx.TimeoutException, httpx.TransportError) as exc:
                    last_error = exc
                    if retry == 0:
                        time.sleep(0.75)
                        continue
                    break
        if last_error:
            raise last_error
        raise RuntimeError("gateway chat failed without a response")

    def _chat_attempt_bodies(self, body: dict) -> list[dict]:
        explicit_provider = body.get("provider")
        order = _provider_order()
        attempts = []
        if explicit_provider or not os.getenv("LLM_ORDER"):
            attempts.append(dict(body))
        if explicit_provider:
            candidates = [provider for provider in order if provider != explicit_provider]
        else:
            candidates = order
        existing = {explicit_provider} if explicit_provider else {None}
        for provider in candidates:
            if not provider or provider in existing:
                continue
            candidate = dict(body)
            candidate["provider"] = provider
            attempts.append(candidate)
            existing.add(provider)
        return attempts

    def chat_batch(self, calls: list[dict], max_concurrency: int = 4) -> list[dict]:
        """Submit N chat requests to the gateway in a single round-trip.
        Each entry in `calls` is a dict matching ChatRequest. Returns the
        list of responses in input order; failed calls are returned as
        `{"error": ..., "status_code": ...}` rather than raising."""
        body = {"calls": calls, "max_concurrency": max_concurrency}
        r = httpx.post(f"{self.base_url}/v1/chat/batch", json=body, timeout=self.timeout)
        r.raise_for_status()
        return r.json().get("results", [])

    def capabilities(self):
        return httpx.get(f"{self.base_url}/v1/capabilities", timeout=30).json()

    def cost_by_agent(self, session: Optional[str] = None) -> dict:
        params = {"session": session} if session else {}
        r = httpx.get(f"{self.base_url}/v1/cost/by_agent", params=params, timeout=30)
        r.raise_for_status()
        return r.json()

    def embed(self, text: str,
              task_type: str = "retrieval_document",
              provider: Optional[str] = None) -> dict:
        """Returns {provider, model, embedding, dim, latency_ms, attempted}."""
        body = {"text": text, "task_type": task_type}
        if provider:
            body["provider"] = provider
        r = httpx.post(f"{self.base_url}/v1/embed", json=body, timeout=self.timeout)
        r.raise_for_status()
        return r.json()


def ask(prompt: str, provider: str = None, **kw) -> str:
    return LLM().chat(prompt, provider=provider, **kw)["text"]


def _provider_order() -> list[str]:
    raw = os.getenv("LLM_ORDER") or ",".join(DEFAULT_PROVIDER_ORDER)
    return [
        item.strip().strip("\"'")
        for item in raw.split(",")
        if item.strip().strip("\"'")
    ]


def _attempt_timeout() -> float:
    raw = os.getenv("LLM_GATEWAY_ATTEMPT_TIMEOUT", str(DEFAULT_ATTEMPT_TIMEOUT))
    try:
        return max(5.0, float(raw))
    except ValueError:
        return DEFAULT_ATTEMPT_TIMEOUT


if __name__ == "__main__":
    import sys
    p = sys.argv[1] if len(sys.argv) > 1 else None
    print(ask("Say hello in one short line.", provider=p))
