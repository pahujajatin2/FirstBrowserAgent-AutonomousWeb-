"""Gateway tool-use loop backed by the local MCP server."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from gateway import LLM

MCP_SERVER = Path(__file__).parent / "mcp_server.py"
MAX_TOOL_HOPS = 4
TOOL_RESULT_CHAR_LIMIT = 3500


async def _dispatch_tool(session: ClientSession, name: str, args: dict) -> str:
    try:
        result = await session.call_tool(name, arguments=args)
    except Exception as exc:
        return json.dumps({"error": f"{type(exc).__name__}: {exc}"})
    parts: list[str] = []
    for chunk in getattr(result, "content", None) or []:
        text = getattr(chunk, "text", None)
        parts.append(text if text is not None else str(chunk))
    return "\n".join(parts) if parts else ""


async def run_with_tools(
    *,
    prompt: str,
    tools_payload: list[dict],
    agent: str,
    session_id: str,
    provider_pin: str | None = None,
    max_tokens: int = 2048,
    temperature: float = 0.3,
) -> dict:
    messages: list[dict] = [{"role": "user", "content": prompt}]
    last_reply: dict = {}
    tool_evidence: list[dict] = []

    server_params = StdioServerParameters(command=sys.executable, args=[str(MCP_SERVER)])
    try:
        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as mcp:
                await mcp.initialize()
                for _ in range(MAX_TOOL_HOPS + 1):
                    reply = await _chat(
                        messages=messages,
                        tools=tools_payload,
                        agent=agent,
                        session_id=session_id,
                        provider_pin=provider_pin,
                        max_tokens=max_tokens,
                        temperature=temperature,
                    )
                    last_reply = reply
                    tool_calls = reply.get("tool_calls") or []
                    if not tool_calls:
                        if agent == "researcher" and tool_evidence and _researcher_reply_is_empty(reply):
                            return _researcher_evidence_reply(
                                prompt,
                                tool_evidence,
                                ValueError("empty researcher synthesis after tool use"),
                            )
                        return reply
                    messages.append(
                        {
                            "role": "assistant",
                            "content": reply.get("text", "") or "",
                            "tool_calls": tool_calls,
                        }
                    )
                    for tool_call in tool_calls:
                        result_text = await _dispatch_tool(
                            mcp,
                            tool_call["name"],
                            tool_call.get("arguments") or {},
                        )
                        compact_result = _compact_tool_result(tool_call["name"], result_text)
                        tool_evidence.append(
                            {
                                "tool": tool_call["name"],
                                "arguments": tool_call.get("arguments") or {},
                                "result": compact_result,
                            }
                        )
                        messages.append(
                            {
                                "role": "tool",
                                "tool_call_id": tool_call.get("id", ""),
                                "content": compact_result,
                            }
                        )
    except BaseException as exc:
        if agent == "researcher" and tool_evidence:
            return _researcher_evidence_reply(prompt, tool_evidence, exc)
        if agent == "researcher":
            return _researcher_direct_search_reply(prompt, exc)
        raise
    if agent == "researcher" and tool_evidence:
        return _researcher_evidence_reply(
            prompt,
            tool_evidence,
            RuntimeError("researcher reached maximum tool hops before final synthesis"),
        )
    return last_reply


def _compact_tool_result(name: str, result_text: str) -> str:
    try:
        payload = json.loads(result_text)
    except json.JSONDecodeError:
        return result_text[:TOOL_RESULT_CHAR_LIMIT]

    if name in {"web_search", "pricing_page_search", "local_business_search"} and isinstance(payload, list):
        compact = []
        for item in payload[:5]:
            if not isinstance(item, dict):
                continue
            compact.append(
                {
                    "title": item.get("title") or item.get("name") or "",
                    "url": item.get("url") or item.get("href") or "",
                    "snippet": str(item.get("content") or item.get("snippet") or item.get("body") or "")[:600],
                }
            )
        return json.dumps(compact, ensure_ascii=False)

    if name == "huggingface_model_search" and isinstance(payload, list):
        compact = []
        for item in payload[:10]:
            if not isinstance(item, dict):
                continue
            compact.append(
                {
                    "model": item.get("model", ""),
                    "likes": item.get("likes"),
                    "downloads": item.get("downloads"),
                    "pipeline_tag": item.get("pipeline_tag", ""),
                    "url": item.get("url", ""),
                    "tags": item.get("tags", [])[:8] if isinstance(item.get("tags"), list) else [],
                }
            )
        return json.dumps(compact, ensure_ascii=False)

    if name == "fetch_url" and isinstance(payload, dict):
        compact = {
            "url": payload.get("url", ""),
            "status": payload.get("status", ""),
            "content_type": payload.get("content_type", ""),
            "text": str(payload.get("text") or "")[:2500],
        }
        return json.dumps(compact, ensure_ascii=False)

    return json.dumps(payload, ensure_ascii=False)[:TOOL_RESULT_CHAR_LIMIT]


def _researcher_evidence_reply(prompt: str, tool_evidence: list[dict], exc: BaseException) -> dict:
    sources: list[dict] = []
    evidence_blocks: list[str] = []
    for evidence in tool_evidence:
        result = str(evidence.get("result") or "")
        evidence_blocks.append(
            f"{evidence.get('tool')}({json.dumps(evidence.get('arguments') or {}, ensure_ascii=False)}):\n{result}"
        )
        sources.extend(_sources_from_tool_result(result))
    payload = {
        "reasoning_type": "source_discovery",
        "question": _extract_prompt_line(prompt, "QUESTION") or _extract_prompt_line(prompt, "USER_QUERY"),
        "sources": _dedupe_sources(sources),
        "findings": "\n\n".join(evidence_blocks)[:12_000],
        "self_check": (
            "Returned compact tool evidence because final researcher synthesis failed after tools ran: "
            f"{type(exc).__name__}: {str(exc)[:240]}"
        ),
    }
    return {"provider": "tool_evidence", "text": json.dumps(payload, ensure_ascii=False)}


def _researcher_reply_is_empty(reply: dict) -> bool:
    payload = _parse_json_object(reply.get("text") or "")
    if payload is None:
        return False
    findings = str(payload.get("findings") or "").strip()
    sources = payload.get("sources") or []
    return not findings and not sources


def _parse_json_object(text: str) -> dict | None:
    value = (text or "").strip()
    if value.startswith("```"):
        value = value.strip("`")
        value = value.split("\n", 1)[1] if "\n" in value else value
        if value.endswith("```"):
            value = value[:-3]
    try:
        parsed = json.loads(value)
        return parsed if isinstance(parsed, dict) else None
    except json.JSONDecodeError:
        start, end = value.find("{"), value.rfind("}")
        if start >= 0 and end > start:
            try:
                parsed = json.loads(value[start:end + 1])
                return parsed if isinstance(parsed, dict) else None
            except json.JSONDecodeError:
                return None
    return None


def _researcher_direct_search_reply(prompt: str, exc: BaseException) -> dict:
    question = _extract_prompt_line(prompt, "QUESTION") or _extract_prompt_line(prompt, "USER_QUERY")
    try:
        tool_name, args, results = _direct_tool_for_question(question)
        compact = _compact_tool_result(tool_name, json.dumps(results, ensure_ascii=False))
        evidence = [{"tool": tool_name, "arguments": args, "result": compact}]
        return _researcher_evidence_reply(prompt, evidence, exc)
    except Exception as search_exc:
        payload = {
            "reasoning_type": "not_found",
            "question": question,
            "sources": [],
            "findings": "(not found)",
            "self_check": (
                "Researcher could not call the gateway or direct web_search: "
                f"{type(exc).__name__}: {str(exc)[:160]}; "
                f"{type(search_exc).__name__}: {str(search_exc)[:160]}"
            ),
        }
        return {"provider": "tool_evidence", "text": json.dumps(payload, ensure_ascii=False)}


def _tool_allowed(tools_payload: list[dict], name: str) -> bool:
    return any(tool.get("name") == name for tool in tools_payload)


def _direct_tool_for_question(question: str) -> tuple[str, dict, list[dict]]:
    normalized = question.lower()
    if "hugging face" in normalized or "huggingface" in normalized:
        from mcp_server import huggingface_model_search

        args = {"pipeline_tag": "text-generation", "sort": "likes", "limit": 3}
        return "huggingface_model_search", args, huggingface_model_search(**args)
    if "pricing" in normalized or "paid plan" in normalized or "free plan" in normalized:
        from mcp_server import pricing_page_search

        args = {"topic": question, "max_results": 5}
        return "pricing_page_search", args, pricing_page_search(**args)
    if (
        "bangalore" in normalized
        or "institute" in normalized
        or "training" in normalized
        or "near " in normalized
    ):
        from mcp_server import local_business_search

        args = {"service": question, "location": "Bangalore", "max_results": 5}
        return "local_business_search", args, local_business_search(**args)
    from mcp_server import web_search

    args = {"query": question, "max_results": 5}
    return "web_search", args, web_search(**args)


def _sources_from_tool_result(result: str) -> list[dict]:
    try:
        payload = json.loads(result)
    except json.JSONDecodeError:
        return []
    items = payload if isinstance(payload, list) else [payload]
    sources = []
    for item in items:
        if isinstance(item, dict) and item.get("url"):
            sources.append({"url": item.get("url"), "title": item.get("title", "")})
    return sources


def _extract_prompt_line(prompt: str, label: str) -> str:
    marker = f"{label}:"
    start = prompt.find(marker)
    if start < 0:
        return ""
    return prompt[start + len(marker):].strip().splitlines()[0].strip()


def _dedupe_sources(sources: list[dict]) -> list[dict]:
    seen = set()
    unique = []
    for source in sources:
        url = source.get("url")
        if not url or url in seen:
            continue
        seen.add(url)
        unique.append(source)
    return unique[:8]


async def _chat(*, messages, tools, agent, session_id, provider_pin, max_tokens, temperature) -> dict:
    import asyncio

    return await asyncio.to_thread(
        LLM().chat,
        messages=messages,
        tools=tools,
        tool_choice="auto",
        agent=agent,
        session=session_id,
        provider=provider_pin,
        max_tokens=max_tokens,
        temperature=temperature,
    )
