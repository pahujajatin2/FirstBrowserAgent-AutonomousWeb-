"""Gateway tool-use loop backed by the local MCP server."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from gateway import LLM

MCP_SERVER = Path(__file__).parent / "mcp_server.py"
MAX_TOOL_HOPS = 6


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

    server_params = StdioServerParameters(command=sys.executable, args=[str(MCP_SERVER)])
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
                    messages.append(
                        {
                            "role": "tool",
                            "tool_call_id": tool_call.get("id", ""),
                            "content": result_text[:8_000],
                        }
                    )
    return last_reply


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
