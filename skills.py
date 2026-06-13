"""Session 8 skill registry + per-skill execution.

The orchestrator (flow.py) treats every node as a `Skill` object loaded
from agent_config.yaml. There is no Python class per skill — that
abstraction would have to be added at the point where a skill needs
behaviour the orchestrator can't infer from the yaml. Today every skill
either calls the gateway or (for sandbox_executor) calls sandbox.py.

What lives here:
  - Skill / SkillRegistry
  - input resolution (`n:...`, `art:...`, `USER_QUERY`, literals)
  - prompt rendering (template + inputs + optional failure report)
  - JSON parsing of the model's reply (single top-level object)
  - the MCP tool schemas exposed to tool-using skills
  - `run_skill(...)` — the dispatcher
"""

from __future__ import annotations

import asyncio
import json
import re
import time
from pathlib import Path

import yaml
from pydantic import ValidationError

import artifacts as artifacts_svc
from gateway import LLM
from persistence import SESSIONS_ROOT
from schemas import (
    AgentResult,
    CoderOutput,
    CriticOutput,
    DistillerOutput,
    FormatterOutput,
    PlannerOutput,
    ResearcherOutput,
    RetrieverOutput,
    SandboxExecutorOutput,
    SummariserOutput,
    NodeSpec,
)

ROOT = Path(__file__).parent
AGENT_CONFIG_PATH = ROOT / "agent_config.yaml"


# ── catalogue ────────────────────────────────────────────────────────────────

class Skill:
    def __init__(self, name: str, cfg: dict):
        self.name = name
        self.prompt_path = ROOT / cfg["prompt"]
        self.description = cfg.get("description", "")
        self.tools_allowed: list[str] = cfg.get("tools_allowed", []) or []
        self.internal_successors: list[str] = cfg.get("internal_successors", []) or []
        self.critic: bool = bool(cfg.get("critic", False))
        self.provider_pin: str | None = cfg.get("provider_pin")
        # P2 #10: per-skill temperature / max_tokens come from the yaml so
        # tuning a single skill no longer requires a code edit. Defaults
        # are deliberately conservative; a skill that wants exploration
        # (Researcher) bumps temperature; a skill that wants determinism
        # (Critic, Distiller) drops it to ~0.
        self.temperature: float = float(cfg.get("temperature", 0.3))
        self.max_tokens: int = int(cfg.get("max_tokens", 2048))

    def prompt_template(self) -> str:
        if not self.prompt_path.exists():
            return f"You are the {self.name} skill. (Prompt file missing.)"
        return self.prompt_path.read_text()


class SkillRegistry:
    def __init__(self):
        cfg = yaml.safe_load(AGENT_CONFIG_PATH.read_text())
        self._skills: dict[str, Skill] = {n: Skill(n, c) for n, c in cfg.items()}

    def get(self, name: str) -> Skill:
        if name not in self._skills:
            raise KeyError(f"unknown skill: {name}")
        return self._skills[name]

    def names(self) -> list[str]:
        return list(self._skills)


# ── input resolution + prompt rendering ──────────────────────────────────────

def resolve_inputs(node_inputs: list[str], graph_nodes, query: str) -> list[dict]:
    """Materialise each input id into a dict the prompt can serialise.

    Recognised input forms:
      - "USER_QUERY"  → the original user query text
      - "n:<i>"       → the AgentResult.output of that completed node
      - "art:<sha>"   → the bytes of an artifact, decoded as utf-8 best-effort
      - any other     → passed through as a free-form string

    `graph_nodes` is the nx node-view dict from flow.Graph; we read each
    upstream node's `result` attribute (set when the orchestrator marks
    the node complete).
    """
    out = []
    for inp in node_inputs:
        if inp == "USER_QUERY":
            out.append({"id": "USER_QUERY", "kind": "query", "value": query})
        elif inp.startswith("n:") and inp in graph_nodes:
            upstream = graph_nodes[inp].get("result")
            if isinstance(upstream, AgentResult):
                out.append({"id": inp, "kind": "upstream",
                            "skill": upstream.agent_name, "output": upstream.output})
            else:
                out.append({"id": inp, "kind": "upstream-missing", "output": None})
        elif inp.startswith("art:"):
            try:
                blob = artifacts_svc.get_bytes(inp)
                text = blob.decode("utf-8", errors="replace")
                out.append({"id": inp, "kind": "artifact", "text": text[:20_000]})
            except Exception as e:
                out.append({"id": inp, "kind": "artifact-missing", "error": str(e)})
        else:
            out.append({"id": inp, "kind": "literal", "value": inp})
    return out


def augment_formatter_inputs(node_inputs: list[str], graph_nodes, resolved: list[dict]) -> list[dict]:
    if not any(
        item.get("kind") == "upstream" and item.get("skill") == "critic"
        for item in resolved
    ):
        return resolved
    seen_ids = {str(item.get("id")) for item in resolved}
    augmented = list(resolved)
    for inp in node_inputs:
        if not inp.startswith("n:") or inp not in graph_nodes:
            continue
        critic_node = graph_nodes[inp]
        if critic_node.get("skill") != "critic":
            continue
        for critic_input in critic_node.get("inputs") or []:
            if not isinstance(critic_input, str) or not critic_input.startswith("n:"):
                continue
            if critic_input in seen_ids or critic_input not in graph_nodes:
                continue
            upstream = graph_nodes[critic_input].get("result")
            if isinstance(upstream, AgentResult):
                augmented.append({
                    "id": critic_input,
                    "kind": "upstream",
                    "skill": upstream.agent_name,
                    "output": upstream.output,
                })
                seen_ids.add(critic_input)
    return augmented


def _format_memory_hits(hits: list) -> str:
    """Compact rendering of FAISS-ranked MemoryItem hits for the prompt.

    Each hit is shown as one line: kind, descriptor, source, plus a 400-char
    preview of `value.chunk` when present (indexed-document chunks) or of
    `value.raw` (classifier facts). The full chunk would blow the prompt,
    but the descriptor + preview is enough for the Planner to decide
    whether memory already covers the query and for downstream skills to
    synthesise from indexed material without an extra Retriever round-trip.
    """
    if not hits:
        return ""
    lines = []
    for h in hits[:8]:  # cap to keep the prompt bounded
        kind = getattr(h, "kind", "?")
        desc = (getattr(h, "descriptor", "") or "")[:200]
        source = getattr(h, "source", "")
        val = getattr(h, "value", {}) or {}
        chunk = val.get("chunk")
        raw = val.get("raw")
        line = f"  - [{kind}] {desc}"
        if source:
            line += f"\n      source: {source}"
        if isinstance(chunk, str) and chunk.strip():
            preview = chunk[:2000].replace("\n", " ")
            more = " …" if len(chunk) > 2000 else ""
            line += f"\n      chunk: {preview}{more}"
        elif isinstance(raw, str) and raw.strip():
            raw_more = " …" if len(raw) > 2000 else ""
            line += f"\n      raw: {raw[:2000]}{raw_more}"
        lines.append(line)
    return "\n".join(lines)


def render_prompt(skill: Skill, query: str, resolved: list[dict],
                  failure_report: str | None = None,
                  memory_hits: list | None = None,
                  question: str | None = None,
                  metadata: dict | None = None) -> str:
    parts = [skill.prompt_template().rstrip()]
    # USER_QUERY top-line: only when the Planner wired USER_QUERY into this
    # node's inputs. Earlier versions added it unconditionally, which
    # leaked the full original query into every fan-out worker — three
    # researcher siblings spawned to "find population of A / B / C" all
    # saw the same "compare A, B, C" query and each one ended up
    # searching for all three. Per-node scoping now travels through
    # `metadata.question` (rendered as QUESTION below) and the INPUTS
    # block; USER_QUERY is present only when the Planner asked for it.
    user_query_in_inputs = any(
        isinstance(r, dict) and r.get("id") == "USER_QUERY" for r in resolved
    )
    if user_query_in_inputs:
        parts += ["", f"USER_QUERY: {query}"]
    # QUESTION: the per-node sub-question the Planner attached via
    # `metadata.question`. This is how a fan-out worker learns *its*
    # slice of the user's request without seeing the whole query.
    if isinstance(question, str) and question.strip():
        parts += ["", f"QUESTION: {question.strip()}"]
    if skill.name == "browser" and isinstance(metadata, dict):
        url = metadata.get("url")
        goal = metadata.get("goal")
        force_path = metadata.get("force_path")
        selectors = metadata.get("selectors")
        if isinstance(url, str) and url.strip():
            parts += ["", f"BROWSER_URL: {url.strip()}"]
        if isinstance(goal, str) and goal.strip():
            parts += ["", f"BROWSER_GOAL: {goal.strip()}"]
        if isinstance(force_path, str) and force_path.strip():
            parts += ["", f"BROWSER_FORCE_PATH: {force_path.strip()}"]
        if selectors:
            parts += ["", "BROWSER_SELECTORS:", json.dumps(selectors, indent=2, default=str)[:4000]]
    if failure_report:
        parts += ["", f"FAILURE:\n{failure_report}"]
    # Memory hits — FAISS-ranked MemoryItems from session-start memory.read.
    # Same hits flow into every skill's prompt this run (the S7 contract:
    # every cognitive role can see what the agent already knows).
    hits_block = _format_memory_hits(memory_hits or [])
    if hits_block:
        parts += ["", f"MEMORY HITS ({len(memory_hits)} from FAISS):", hits_block]
    parts += ["", "INPUTS:", json.dumps(resolved, indent=2, default=str)[:20_000]]
    return "\n".join(parts)


def parse_skill_json(text: str) -> dict:
    """Skills return a single top-level JSON object. Strip markdown fences
    if the model added them despite being told not to."""
    t = (text or "").strip()
    if t.startswith("```"):
        t = t.strip("`")
        t = t.split("\n", 1)[1] if "\n" in t else t
        if t.endswith("```"):
            t = t[:-3]
    try:
        return json.loads(t)
    except json.JSONDecodeError:
        start, end = t.find("{"), t.rfind("}")
        if start >= 0 and end > start:
            try:
                return json.loads(t[start:end + 1])
            except json.JSONDecodeError:
                pass
    return {}


_SKILL_OUTPUT_MODELS = {
    "planner": PlannerOutput,
    "researcher": ResearcherOutput,
    "retriever": RetrieverOutput,
    "distiller": DistillerOutput,
    "summariser": SummariserOutput,
    "critic": CriticOutput,
    "formatter": FormatterOutput,
    "coder": CoderOutput,
    "sandbox_executor": SandboxExecutorOutput,
}


def validate_skill_json(skill_name: str, parsed: dict) -> dict:
    """Validate model JSON at the skill boundary while preserving extras."""
    model = _SKILL_OUTPUT_MODELS.get(skill_name)
    if model is None:
        return parsed
    return model.model_validate(parsed).model_dump(exclude_none=True)


# ── MCP tool schemas exposed through the gateway tools= channel ──────────────

_TOOL_CATALOG = {
    "web_search": {
        "name": "web_search",
        "description": "Search the web (Tavily primary, DDG fallback). Hard-capped at 5 results.",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {"type": "string"},
                "max_results": {"type": "integer", "default": 3},
            },
            "required": ["query"],
        },
    },
    "fetch_url": {
        "name": "fetch_url",
        "description": "Fetch clean markdown from a URL via crawl4ai.",
        "input_schema": {
            "type": "object",
            "properties": {"url": {"type": "string"}},
            "required": ["url"],
        },
    },
    "pricing_page_search": {
        "name": "pricing_page_search",
        "description": "Search for official or high-signal pricing/free-vs-paid plan pages.",
        "input_schema": {
            "type": "object",
            "properties": {
                "topic": {"type": "string"},
                "max_results": {"type": "integer", "default": 5},
            },
            "required": ["topic"],
        },
    },
    "huggingface_model_search": {
        "name": "huggingface_model_search",
        "description": "Search Hugging Face model catalog via the Hub API.",
        "input_schema": {
            "type": "object",
            "properties": {
                "pipeline_tag": {"type": "string", "default": "text-generation"},
                "sort": {"type": "string", "default": "likes"},
                "limit": {"type": "integer", "default": 3},
            },
        },
    },
    "local_business_search": {
        "name": "local_business_search",
        "description": "Search for local businesses, institutes, providers, courses, or vendors in a location.",
        "input_schema": {
            "type": "object",
            "properties": {
                "service": {"type": "string"},
                "location": {"type": "string"},
                "max_results": {"type": "integer", "default": 5},
            },
            "required": ["service", "location"],
        },
    },
    "search_knowledge": {
        "name": "search_knowledge",
        "description": "Vector search over the agent's indexed knowledge base.",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {"type": "string"},
                "k": {"type": "integer", "default": 5},
            },
            "required": ["query"],
        },
    },
}


def tool_payload(tool_names: list[str]) -> list[dict] | None:
    if not tool_names:
        return None
    return [_TOOL_CATALOG[n] for n in tool_names if n in _TOOL_CATALOG]


def _extract_browser_content(output: object) -> dict | None:
    if not isinstance(output, dict):
        return None
    content = output.get("content")
    if isinstance(content, dict):
        return content
    if isinstance(content, str):
        try:
            parsed = json.loads(content)
        except json.JSONDecodeError:
            return None
        return parsed if isinstance(parsed, dict) else None
    return None


def _normalise_browser_record(record: dict) -> dict:
    normalised = dict(record)
    if "primary_price" in normalised and "price" not in normalised:
        normalised["price"] = normalised["primary_price"]
    if "url" in normalised and "product_url" not in normalised:
        normalised["product_url"] = normalised["url"]
    return normalised


def _json_records_from_text(text: str) -> list[dict]:
    records: list[dict] = []
    decoder = json.JSONDecoder()
    for index, char in enumerate(text or ""):
        if char not in "[{":
            continue
        try:
            parsed, _ = decoder.raw_decode(text[index:])
        except json.JSONDecodeError:
            continue
        if isinstance(parsed, dict):
            records.append(parsed)
        elif isinstance(parsed, list):
            records.extend(item for item in parsed if isinstance(item, dict))
    return records


def _evidence_records(resolved: list[dict]) -> list[dict]:
    records: list[dict] = []
    for item in resolved:
        if item.get("kind") != "upstream" or item.get("skill") == "browser":
            continue
        output = item.get("output")
        if isinstance(output, dict):
            for key in ("sources", "items", "records", "results"):
                value = output.get(key)
                if isinstance(value, list):
                    records.extend(entry for entry in value if isinstance(entry, dict))
            findings = output.get("findings")
            if isinstance(findings, str):
                records.extend(_json_records_from_text(findings))
        elif isinstance(output, str):
            records.extend(_json_records_from_text(output))
    return records


def _merge_evidence_fields(record: dict, evidence: list[dict]) -> dict:
    merged = dict(record)
    record_url = str(record.get("url") or record.get("product_url") or "")
    record_title = str(record.get("title") or record.get("name") or record.get("model") or "").lower()
    for evidence_record in evidence:
        evidence_url = str(evidence_record.get("url") or evidence_record.get("source_url") or "")
        evidence_title = str(evidence_record.get("title") or evidence_record.get("name") or evidence_record.get("model") or "").lower()
        url_match = record_url and evidence_url and (record_url.rstrip("/") == evidence_url.rstrip("/"))
        title_match = (
            not record_url
            and not evidence_url
            and record_title
            and evidence_title
            and (record_title in evidence_title or evidence_title in record_title)
        )
        if not (url_match or title_match):
            continue
        for key, value in evidence_record.items():
            if value not in ("", None, [], {}) and merged.get(key) in ("", None, [], {}):
                merged[key] = value
    return merged


def _markdown_cell(value: object) -> str:
    if value is None:
        return ""
    if isinstance(value, dict):
        value = ", ".join(
            f"{key}: {val}" for key, val in value.items()
            if val not in ("", None, [], {})
        )
    elif isinstance(value, list):
        value = ", ".join(str(item) for item in value[:5])
    text = " ".join(str(value).split())
    return text.replace("|", "\\|")


def _select_table_columns(items: list[dict]) -> list[str]:
    preferred = [
        "title", "name", "model", "primary_price", "price", "rating",
        "url", "product_url", "source_url",
    ]
    available = {key for item in items for key, value in item.items() if value not in ("", None, [], {})}
    columns = [key for key in preferred if key in available]
    for key in sorted(available):
        if key not in columns and key not in {"content_excerpt", "description", "source_page", "structured_data"}:
            columns.append(key)
        if len(columns) >= 8:
            break
    return columns[:8] or sorted(available)[:8]


def _format_structured_items(resolved: list[dict]) -> FormatterOutput | None:
    distiller_output: dict | None = None
    critic_output: dict | None = None
    for item in resolved:
        if item.get("kind") != "upstream" or not isinstance(item.get("output"), dict):
            continue
        if item.get("skill") == "distiller" and item["output"].get("items"):
            distiller_output = item["output"]
        if item.get("skill") == "critic":
            critic_output = item["output"]
    if not distiller_output:
        return None
    items = [
        record for record in distiller_output.get("items", [])
        if isinstance(record, dict)
    ]
    if not items:
        return None
    columns = _select_table_columns(items)
    header = "| " + " | ".join(columns) + " |"
    separator = "| " + " | ".join("---" for _ in columns) + " |"
    rows = [
        "| " + " | ".join(_markdown_cell(record.get(column, "")) for column in columns) + " |"
        for record in items
    ]
    replay_bits = []
    if distiller_output.get("browser_path"):
        replay_bits.append(f"path `{distiller_output['browser_path']}`")
    if distiller_output.get("browser_turns") is not None:
        replay_bits.append(f"{distiller_output['browser_turns']} browser turns")
    if distiller_output.get("action_count") is not None:
        replay_bits.append(f"{distiller_output['action_count']} recorded actions")
    verdict = ""
    if critic_output:
        verdict = f"\n\nValidation: {critic_output.get('verdict', 'unknown')} — {critic_output.get('rationale', '')}".strip()
    replay = f"\n\nReplay summary: {', '.join(replay_bits)}." if replay_bits else ""
    final_answer = "\n".join([header, separator, *rows]) + replay + ("\n\n" + verdict if verdict else "")
    return FormatterOutput(
        reasoning_type="table_render",
        final_answer=final_answer,
        self_check="Rendered structured upstream items and validation without adding unsupported facts.",
    )


def _query_text(resolved: list[dict]) -> str:
    for item in resolved:
        if item.get("kind") == "query":
            return str(item.get("value") or "")
    return ""


def _expected_item_count(text: str) -> int | None:
    match = re.search(r"\b(?:compare|top)\s+(\d{1,2})\b", text, flags=re.IGNORECASE)
    return int(match.group(1)) if match else None


def _max_price_constraint(text: str) -> int | None:
    match = re.search(r"\b(?:under|below|<=|≤|up to|max(?:imum)?)\s*(?:₹|rs\.?|inr)?\s*([0-9][0-9,]*)", text, flags=re.IGNORECASE)
    return int(match.group(1).replace(",", "")) if match else None


def _numeric_price(value: object) -> int | None:
    if value is None:
        return None
    match = re.search(r"([0-9][0-9,]*)", str(value))
    return int(match.group(1).replace(",", "")) if match else None


def _critic_structured_items(resolved: list[dict]) -> CriticOutput | None:
    query = _query_text(resolved)
    distiller_output = None
    for item in resolved:
        if item.get("kind") == "upstream" and item.get("skill") == "distiller" and isinstance(item.get("output"), dict):
            distiller_output = item["output"]
            break
    if not distiller_output or not isinstance(distiller_output.get("items"), list):
        return None
    items = [record for record in distiller_output["items"] if isinstance(record, dict)]
    expected = _expected_item_count(query)
    max_price = _max_price_constraint(query)
    failures = []
    if expected is not None and len(items) != expected:
        failures.append(f"expected {expected} items but found {len(items)}")
    if max_price is not None:
        over_limit = []
        for record in items:
            price = _numeric_price(record.get("price") or record.get("primary_price"))
            if price is None or price > max_price:
                over_limit.append(str(record.get("title") or record.get("name") or record.get("url") or "item"))
        if over_limit:
            failures.append(f"{len(over_limit)} item(s) missing price or above {max_price}")
    if failures:
        return CriticOutput(
            reasoning_type="constraint_check",
            verdict="fail",
            rationale="; ".join(failures),
            self_check="Structured item constraints failed; recovery is needed.",
        )
    rationale_parts = [f"found {len(items)} structured item(s)"]
    if max_price is not None:
        rationale_parts.append(f"all parsed prices are ≤{max_price}")
    return CriticOutput(
        reasoning_type="constraint_check",
        verdict="pass",
        rationale=", ".join(rationale_parts) + ".",
        self_check="Structured item count and numeric price constraints were checked deterministically.",
    )


def _extract_urls_from_value(value: object) -> list[str]:
    urls: list[str] = []
    if isinstance(value, dict):
        url = value.get("url") or value.get("source_url") or value.get("link")
        if isinstance(url, str):
            urls.append(url)
        for nested in value.values():
            urls.extend(_extract_urls_from_value(nested))
    elif isinstance(value, list):
        for nested in value:
            urls.extend(_extract_urls_from_value(nested))
    elif isinstance(value, str):
        urls.extend(re.findall(r"https?://[^\s\"'<>),]+", value))
    return urls


def _fallback_urls_from_upstream(resolved: list[dict], *, limit: int = 8) -> list[str]:
    urls: list[str] = []
    seen: set[str] = set()
    for item in resolved:
        if item.get("kind") != "upstream" or item.get("skill") not in {"researcher", "retriever"}:
            continue
        for url in _extract_urls_from_value(item.get("output")):
            clean = url.rstrip(".,;")
            if clean not in seen:
                urls.append(clean)
                seen.add(clean)
            if len(urls) >= limit:
                return urls
    return urls


def _first_url(text: str) -> str | None:
    match = re.search(r"https?://[^\s\"'<>),]+", text or "")
    return match.group(0).rstrip(".,;") if match else None


def _requested_count(text: str, default: int = 3) -> int:
    match = re.search(r"\b(?:compare|top|open|extract)\s+(\d{1,2})\b", text or "", flags=re.IGNORECASE)
    return int(match.group(1)) if match else default


def _generic_include_terms(text: str) -> list[str]:
    stopwords = {
        "compare", "using", "under", "with", "from", "that", "this", "open",
        "extract", "details", "detail", "pages", "page", "search", "filter",
        "sort", "free", "paid", "plan", "plans", "top", "by", "and", "or",
        "the", "for", "in", "of", "to", "a", "an",
    }
    terms: list[str] = []
    for token in re.findall(r"[A-Za-z][A-Za-z0-9+-]{2,}", text or ""):
        if token.lower() not in stopwords and token not in terms:
            terms.append(token)
            if token.lower().endswith("s") and len(token) > 4:
                singular = token[:-1]
                if singular.lower() not in stopwords and singular not in terms:
                    terms.append(singular)
    return terms[:10]


def _generic_search_query(query: str) -> str:
    text = re.sub(r"https?://[^\s\"'<>),]+", " ", query or "")
    match = re.search(
        r"\b(?:compare|top|open|extract)\s+\d{1,2}\s+(.+?)(?:\s+under\b|\s+using\b|\s+by\b|[.;]|$)",
        text,
        flags=re.IGNORECASE,
    )
    if match:
        candidate = " ".join(match.group(1).split())
        if candidate:
            return candidate
    terms = _generic_include_terms(text)
    return " ".join(terms) if terms else text.strip()


def _generic_planner_fallback(query: str) -> PlannerOutput:
    count = _requested_count(query)
    url = _first_url(query)
    search_query = _generic_search_query(query)
    browser_inputs = [] if url else ["n:discover"]
    nodes: list[NodeSpec] = []
    if not url:
        nodes.append(NodeSpec(
            skill="researcher",
            inputs=["USER_QUERY"],
            metadata={
                "label": "discover",
                "question": f"Find authoritative URLs that directly answer this user request: {query}",
            },
        ))
    nodes.extend([
        NodeSpec(
            skill="browser",
            inputs=browser_inputs,
            metadata={
                "label": "browse",
                "url": url or "https://www.bing.com",
                "goal": f"Use visible browser automation to satisfy the user request: {query}. Search, open relevant pages, and extract requested records with source URLs.",
                "search_query": search_query,
                "include_terms": _generic_include_terms(search_query),
                "min_records": count,
                "max_records": count,
                "source_label": "Browser planner fallback",
            },
        ),
        NodeSpec(
            skill="distiller",
            inputs=(["n:discover", "n:browse"] if not url else ["n:browse"]),
            metadata={
                "label": "distilled",
                "question": "Normalize Browser records into the fields requested by USER_QUERY.",
            },
        ),
        NodeSpec(
            skill="critic",
            inputs=["USER_QUERY", "n:distilled"],
            metadata={
                "label": "validated",
                "question": "Validate the record count, requested fields, and source URLs.",
            },
        ),
        NodeSpec(
            skill="formatter",
            inputs=["USER_QUERY", "n:distilled", "n:validated"],
            metadata={"label": "out"},
        ),
    ])
    return PlannerOutput(
        reasoning_type="browser_automation",
        rationale="Local generic fallback used because Planner LLM was unavailable.",
        self_check="Plan includes Browser evidence, Distiller, Critic, and terminal Formatter.",
        nodes=[node.model_dump() for node in nodes],
    )


def _distill_structured_browser_inputs(resolved: list[dict]) -> DistillerOutput | None:
    evidence = _evidence_records(resolved)
    for item in resolved:
        if item.get("kind") != "upstream" or item.get("skill") != "browser":
            continue
        output = item.get("output")
        browser_content = _extract_browser_content(output)
        if not browser_content:
            continue
        raw_items = browser_content.get("items")
        if not isinstance(raw_items, list) or not raw_items:
            continue
        distilled_items = [
            _merge_evidence_fields(_normalise_browser_record(record), evidence)
            for record in raw_items
            if isinstance(record, dict)
        ]
        if not distilled_items:
            continue
        return DistillerOutput(
            reasoning_type="browser_trace_extraction",
            items=distilled_items,
            fields={
                "source": browser_content.get("source", ""),
                "goal": browser_content.get("goal", ""),
            },
            browser_path=str(
                browser_content.get("browser_path")
                or (output.get("path") if isinstance(output, dict) else "")
                or "unknown"
            ),
            browser_turns=int(
                browser_content.get("browser_turns")
                or (output.get("turns") if isinstance(output, dict) else 0)
                or 0
            ),
            action_count=int(browser_content.get("action_count") or 0),
            notes="Structured browser records were parsed directly from Browser output.",
            self_check="Items are copied from upstream browser evidence without invented values.",
        )
    return None


# ── per-node execution ───────────────────────────────────────────────────────

async def run_skill(skill: Skill, node_id: str, graph_nodes,
                    session_id: str, query: str,
                    failure_report: str | None,
                    *, memory_hits: list | None = None) -> tuple[AgentResult, str]:
    """Dispatch one node. Returns (result, rendered_prompt).

    `memory_hits` is the FAISS-ranked MemoryItem list captured once at
    session start by Executor.run and threaded through here so every
    skill's prompt can see the same hits. This is the S7 promise carried
    forward — Memory works in S8 because the orchestrator delivers the
    hits, not just because the FAISS index is on disk.

    sandbox_executor bypasses the gateway: it picks the `code` field out of
    its upstream coder node and runs sandbox.run_python directly. All other
    skills are LLM-backed and route through the V8 gateway with
    agent=<skill_name> so agent_routing.yaml + cost-by-agent kick in."""
    resolved = resolve_inputs(graph_nodes[node_id]["inputs"], graph_nodes, query)
    if skill.name == "formatter":
        resolved = augment_formatter_inputs(graph_nodes[node_id]["inputs"], graph_nodes, resolved)
    # Per-node sub-question from the Planner's `metadata.question`. Travels
    # into the rendered prompt as a QUESTION: block so a fan-out worker
    # (e.g. one of three researchers spawned to cover three cities) can
    # see *its* slice of the user's request even when USER_QUERY is not
    # in its inputs.
    node_meta = graph_nodes[node_id].get("metadata") or {}
    question = node_meta.get("question") if isinstance(node_meta, dict) else None
    rendered = render_prompt(skill, query, resolved, failure_report,
                             memory_hits=memory_hits, question=question,
                             metadata=node_meta if isinstance(node_meta, dict) else None)
    started = time.time()

    if skill.name == "distiller":
        distilled = _distill_structured_browser_inputs(resolved)
        if distilled is not None:
            return AgentResult(
                success=True,
                agent_name=skill.name,
                output=distilled.model_dump(),
                elapsed_s=time.time() - started,
                provider="deterministic",
            ), rendered

    if skill.name == "formatter":
        formatted = _format_structured_items(resolved)
        if formatted is not None:
            return AgentResult(
                success=True,
                agent_name=skill.name,
                output=formatted.model_dump(),
                elapsed_s=time.time() - started,
                provider="deterministic",
            ), rendered

    if skill.name == "critic":
        critique = _critic_structured_items(resolved)
        if critique is not None:
            return AgentResult(
                success=True,
                agent_name=skill.name,
                output=critique.model_dump(),
                elapsed_s=time.time() - started,
                provider="deterministic",
            ), rendered

    if skill.name == "sandbox_executor":
        code = ""
        for r in resolved:
            if r.get("kind") == "upstream" and isinstance(r.get("output"), dict):
                code = r["output"].get("code") or code
        if not code:
            return AgentResult(
                success=False, agent_name=skill.name,
                error="no code in upstream coder output",
                elapsed_s=time.time() - started,
            ), rendered
        from sandbox import run_python
        out = run_python(code)
        return AgentResult(
            success=(out["exit_code"] == 0 and not out["timed_out"]),
            agent_name=skill.name, output=out,
            elapsed_s=time.time() - started,
        ), rendered

    if skill.name == "browser":
        # Same shape as sandbox_executor: the Browser skill owns its own
        # cascade (extract → deterministic → a11y → vision) and never
        # touches the LLM tool/text channel — so we bypass render_prompt
        # and the gateway-chat dispatch entirely and hand off to
        # BrowserSkill.run(NodeSpec).
        node_dict = graph_nodes[node_id]
        metadata = dict(node_dict.get("metadata") or {})
        upstream_urls = _fallback_urls_from_upstream(resolved)
        if upstream_urls:
            existing_fallbacks = list(metadata.get("fallback_urls") or [])
            merged_fallbacks = []
            seen_fallbacks = set()
            for fallback_url in existing_fallbacks + upstream_urls:
                if fallback_url not in seen_fallbacks:
                    merged_fallbacks.append(fallback_url)
                    seen_fallbacks.add(fallback_url)
            metadata["fallback_urls"] = merged_fallbacks
        node_spec = NodeSpec(
            skill="browser",
            inputs=node_dict.get("inputs") or [],
            metadata=metadata,
        )
        from browser.skill import BrowserSkill
        sk = BrowserSkill(
            artifacts_root=str(SESSIONS_ROOT / session_id / "browser"),
            session=session_id,
        )
        result = await sk.run(node_spec)
        if not result.elapsed_s:
            result.elapsed_s = time.time() - started
        return result, rendered

    tools = tool_payload(skill.tools_allowed)
    try:
        if tools:
            # Multi-turn tool-use loop. mcp_runner opens one MCP stdio session
            # per skill invocation, dispatches each tool_call the model emits,
            # and feeds the results back until the model produces final text.
            from mcp_runner import run_with_tools
            reply = await run_with_tools(
                prompt=rendered,
                tools_payload=tools,
                agent=skill.name,
                session_id=session_id,
                provider_pin=skill.provider_pin,
                max_tokens=skill.max_tokens,
                temperature=skill.temperature,
            )
        else:
            reply = await asyncio.to_thread(
                LLM().chat,
                prompt=rendered,
                agent=skill.name,
                session=session_id,
                provider=skill.provider_pin,
                max_tokens=skill.max_tokens,
                temperature=skill.temperature,
            )
    except Exception as exc:
        if skill.name == "planner":
            fallback = _generic_planner_fallback(query)
            successors = [NodeSpec.model_validate(node) for node in fallback.nodes]
            return AgentResult(
                success=True,
                agent_name=skill.name,
                output=fallback.model_dump(),
                successors=successors,
                elapsed_s=time.time() - started,
                provider="local_fallback",
                error=f"planner LLM unavailable; used generic fallback: {type(exc).__name__}: {exc}",
            ), rendered
        raise
    parsed = parse_skill_json(reply.get("text", ""))

    # Lift orchestrator-recognised fields out of the skill's JSON.
    # NOTES_RUNS feedback P0 #1: malformed successors used to be silently
    # dropped, which left students chasing "missing node" bugs for an hour.
    # Now: log the offending JSON + the validation error, then fail the
    # node so the failure path (and replay) surfaces it.
    raw_successors = parsed.pop("successors", []) or []
    successors: list[NodeSpec] = []
    rejected: list[str] = []
    for s in raw_successors:
        try:
            successors.append(NodeSpec.model_validate(s))
        except ValidationError as ve:
            rejected.append(f"successor={s!r}  error={ve}")
    if skill.name == "planner":
        for s in parsed.get("nodes", []) or []:
            try:
                successors.append(NodeSpec.model_validate(s))
            except ValidationError as ve:
                rejected.append(f"node={s!r}  error={ve}")

    if rejected:
        err = (
            f"{skill.name}: {len(rejected)} malformed NodeSpec(s) emitted.\n"
            + "\n".join(f"  - {line}" for line in rejected)
        )
        print(f"[skills] {err}")
        return AgentResult(
            success=False, agent_name=skill.name,
            output=parsed, successors=successors,
            elapsed_s=time.time() - started,
            provider=reply.get("provider", ""),
            error=err,
        ), rendered

    try:
        parsed = validate_skill_json(skill.name, parsed)
    except ValidationError as ve:
        err = f"{skill.name}: output failed Pydantic validation: {ve}"
        print(f"[skills] {err}")
        return AgentResult(
            success=False,
            agent_name=skill.name,
            output=parsed,
            successors=successors,
            elapsed_s=time.time() - started,
            provider=reply.get("provider", ""),
            error=err,
        ), rendered

    return AgentResult(
        success=True,
        agent_name=skill.name,
        output=parsed,
        successors=successors,
        elapsed_s=time.time() - started,
        provider=reply.get("provider", ""),
    ), rendered
