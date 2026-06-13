"""Session 9: the Browser skill — cascade wrapper around the layered drivers.

The wrapper translates the orchestrator's NodeSpec contract into the
typed BrowserOutput / AgentResult contract, and owns the layer cascade:

    Layer 1  — HTML extract via trafilatura (no LLM)
    Layer 2a — deterministic selectors (only if metadata.selectors is given)
    Layer 2b — A11yDriver        (text-only, V9 /v1/chat)
    Layer 3  — SetOfMarksDriver  (vision, V9 /v1/vision)

Escalation rule: a layer escalates when its output is empty or evidently
insufficient. The skill stops at the first layer that produces a useful
answer.

Gateway-access is a first-class failure: if Layer 1's fetch returns a
known CAPTCHA / login-wall / hCaptcha marker, the skill returns
immediately with error_code="gateway_blocked" and does not attempt
the later layers. The orchestrator's recovery path picks this up via
the failure_report (it contains the literal token "gateway_blocked")
and re-invokes the Planner.

This file is the ONLY new code in the integration. The four files
already on disk (client.py, dom.py, highlight.py, driver.py) are
ported verbatim from S9SharedCode/code/browser/ and untouched.
"""
from __future__ import annotations

import asyncio
import json
import re
import time
from pathlib import Path
from typing import Any
from urllib.parse import urljoin, urlparse

import httpx
import trafilatura
from playwright.async_api import async_playwright

from schemas import AgentResult, BrowserOutput, NodeSpec

from .client import V9Client
from .driver import A11yDriver, DriverConfig, DriverResult, SetOfMarksDriver


# ── gateway-block detection ──────────────────────────────────────────────────
# Kept here (next to the cascade that uses it) rather than mutating the
# ported dom.py.  Short, obvious patterns — when this list grows past a
# screenful we should consolidate, but for now explicit is better.
_GATEWAY_BLOCK_MARKERS = (
    # Generic CAPTCHA / hCaptcha / reCAPTCHA. Needles MUST be specific
    # enough that an article ABOUT captchas does not false-positive — we
    # match on class/attribute strings the widgets emit, not their names.
    ("captcha",                "Let's confirm you are human"),
    ("captcha",                "Enter the characters you see below"),
    ("captcha",                "Robot Check"),
    ("captcha",                "Please verify you are a human"),
    ("captcha",                "/errors/validateCaptcha"),
    ("hcaptcha",               'class="h-captcha"'),
    ("hcaptcha",               "data-hcaptcha-widget-id"),
    ("recaptcha",              'class="g-recaptcha"'),
    ("recaptcha",              "g-recaptcha-response"),
    # Cloudflare interstitials.
    ("cloudflare",             "Checking your browser before accessing"),
    ("cloudflare",             "cf-browser-verification"),
    ("cloudflare",             "cf-challenge-running"),
    # Login walls.  Conservative — only the literal sign-in-required pages.
    ("login_wall",             "You must be logged in"),
    ("login_wall",             "Sign in to continue"),
    ("login_wall",             "Please log in to continue"),
)


def detect_gateway_block(html: str) -> str | None:
    """Return the block type when `html` looks like a gateway-access page
    (CAPTCHA / Cloudflare / login wall), else None. Conservative — false
    positives would mis-route real content to recovery."""
    if not html:
        return None
    h = html.lower()
    for kind, needle in _GATEWAY_BLOCK_MARKERS:
        if needle.lower() in h:
            return kind
    return None


# ── Layer 1: pure-HTTP extraction ────────────────────────────────────────────
_UA = (
    "Mozilla/5.0 (compatible; S9-Browser-Skill/0.1; +llm_gatewayV9)"
)


async def _fetch_html(url: str, timeout: float = 30.0) -> tuple[str, str]:
    """Returns (html, final_url)."""
    async with httpx.AsyncClient(timeout=timeout, follow_redirects=True,
                                 headers={"User-Agent": _UA}) as c:
        r = await c.get(url)
        r.raise_for_status()
        return r.text, str(r.url)


def _extract(html: str) -> str:
    text = trafilatura.extract(
        html, include_links=True, include_formatting=False, favor_recall=True,
    )
    return (text or "").strip()


def _is_useful_extract(content: str, goal: str) -> bool:
    """Coarse usefulness check. We trust the gateway/recovery to catch
    genuine no-content failures; this gate only filters obvious nothing
    (< ~200 chars) or the case where the page rendered but the goal asks
    for an interaction (`click`, `fill`, `select`, etc.) — for those goals
    extraction is never sufficient regardless of content length."""
    if len(content) < 200:
        return False
    interactive_verbs = ("click", "fill", "select", "type", "drag",
                         "filter", "sort", "submit", "navigate",
                         "search", "open", "scroll")
    if any(v in goal.lower() for v in interactive_verbs):
        return False
    return True


_DEFAULT_EXCLUDED_PRODUCT_TERMS = (
    "bag", "backpack", "battery", "sleeve", "case", "charger", "adapter",
    "cooling pad", "screen protector", "warranty", "stand", "mount",
    "utility",
)


def _first_currency_price(text: str, *, min_price: float = 10000, max_price: float = 80000) -> float | None:
    prices: list[float] = []
    for match in re.finditer(r"\u20b9\s*([0-9][0-9,]*(?:\.[0-9]+)?)", text or ""):
        try:
            prices.append(float(match.group(1).replace(",", "")))
        except ValueError:
            continue
    valid = [price for price in prices if min_price <= price <= max_price]
    if valid:
        return max(valid)
    return prices[0] if prices else None


def _looks_like_detail_candidate(
    text: str,
    price: float | None,
    *,
    include_terms: tuple[str, ...],
    exclude_terms: tuple[str, ...] = _DEFAULT_EXCLUDED_PRODUCT_TERMS,
    min_price: float = 10000,
    max_price: float = 80000,
    price_required: bool = True,
) -> bool:
    lower = (text or "").lower()
    if price_required and (price is None or price < min_price or price > max_price):
        return False
    if price is not None and price_required and (price < min_price or price > max_price):
        return False
    if any(re.search(rf"\b{re.escape(word)}\b", lower) for word in exclude_terms):
        return False
    return not include_terms or any(term.lower() in lower for term in include_terms)


def _price_label(text: str, *, min_price: float = 10000, max_price: float = 80000) -> str:
    labels: list[tuple[float, str]] = []
    for match in re.finditer(r"\u20b9\s*([0-9][0-9,]*(?:\.[0-9]+)?)", text or ""):
        try:
            labels.append((float(match.group(1).replace(",", "")), match.group(0)))
        except ValueError:
            continue
    valid = [(price, label) for price, label in labels if min_price <= price <= max_price]
    if valid:
        return max(valid, key=lambda item: item[0])[1]
    return labels[0][1] if labels else ""


def _clean_lines(text: str) -> list[str]:
    return [line.strip() for line in (text or "").splitlines() if line.strip()]


def _pick_spec(specs: dict[str, str], *needles: str) -> str:
    for key, value in specs.items():
        key_lower = key.lower()
        if all(needle.lower() in key_lower for needle in needles):
            return value
    return ""


# ── the skill ────────────────────────────────────────────────────────────────
class BrowserSkill:
    NAME = "browser"

    def __init__(self, *, gateway_url: str = "http://localhost:8109",
                 agent_tag: str = "browser",
                 a11y_provider_pin: str | None = None,
                 vision_provider_pin: str | None = None,
                 artifacts_root: str | None = None,
                 max_steps_a11y: int = 12,
                 max_steps_vision: int = 12,
                 wall_clock_s: float = 90.0,
                 session: str | None = None):
        self.gateway_url = gateway_url
        self.agent_tag = agent_tag
        self.a11y_provider_pin = a11y_provider_pin
        self.vision_provider_pin = vision_provider_pin
        self.artifacts_root = Path(artifacts_root) if artifacts_root else None
        self.max_steps_a11y = max_steps_a11y
        self.max_steps_vision = max_steps_vision
        self.wall_clock_s = wall_clock_s
        # Forwarded to V9 so the gateway ledger can attribute each call to
        # the orchestrator session that drove it.
        self.session = session

    # ── public entry point ─────────────────────────────────────────────────
    async def run(self, node: NodeSpec) -> AgentResult:
        url = node.metadata.get("url") or (node.inputs[0] if node.inputs else "")
        goal = node.metadata.get("goal") or "extract main content"
        # Optional escape hatch: skip the natural cascade and pin to a specific
        # layer. Used by the spec's vision-escalation smoke test when the
        # natural cascade would short-circuit on a richer earlier layer.
        # Values: 'extract' | 'a11y' | 'vision'. Anything else is ignored.
        force_path = node.metadata.get("force_path")
        if not url:
            return self._pack_error("", goal, "interaction_failed",
                                    "no url given (metadata.url or inputs[0])")
        t0 = time.time()
        client = V9Client(base_url=self.gateway_url, agent=self.agent_tag,
                          session=self.session)
        artifacts_dir = (
            str(self.artifacts_root / f"browser_{int(t0)}")
            if self.artifacts_root else None
        )

        # ── Layer 1: extract ────────────────────────────────────────────────
        # When the bare GET fails (403/405 from a WAF, connection refused, …)
        # we do NOT bail out: anti-bot edges often serve a CAPTCHA *page* to
        # a real browser session that they refuse via bare GET. Falling
        # through to the Playwright layers lets _drive() detect the rendered
        # CAPTCHA and surface gateway_blocked properly.
        layer1_http_error: str | None = None
        try:
            html, final_url = await _fetch_html(url)
        except httpx.HTTPError as e:
            layer1_http_error = f"layer1 fetch failed: {e}"
            html, final_url = "", url

        if html:
            block = detect_gateway_block(html)
            if block:
                return self._pack_error(url, goal, "gateway_blocked",
                                        f"gateway_blocked: {block} marker on {final_url}",
                                        elapsed=time.time() - t0)
            content = _extract(html)
            if _is_useful_extract(content, goal):
                return self._pack(url, goal, "extract", turns=0,
                                  content=content, final_url=final_url,
                                  elapsed=time.time() - t0)

        if self._should_try_detail_collection(url, goal):
            det = await self._try_detail_collection(url, goal, artifacts_dir, node.metadata)
            if det is not None and det.success:
                det.elapsed_s = time.time() - t0
                return det
            if time.time() - t0 > self.wall_clock_s:
                return self._pack_error(
                    url, goal, "interaction_failed",
                    "deterministic browser workflow exceeded wall-clock budget before LLM fallback",
                    elapsed=time.time() - t0,
                )

        # ── Layer 2a: deterministic selectors (only if caller gave any) ────
        # Tightly scoped: this branch only fires when the Planner / caller
        # supplies `metadata.selectors`. The convention is metadata.selectors
        # = list of {action: "click"|"fill", selector, value?}. When no
        # selectors are given we go straight to a11y. We never try to *guess*
        # selectors here — that would re-create the brittleness Layer 2b
        # exists to solve.
        selectors = node.metadata.get("selectors") or []
        if selectors:
            det = await self._try_deterministic(url, goal, selectors)
            if det is not None:
                return det if det.success else self._pack_error(
                    url, goal, "interaction_failed",
                    det.error or "deterministic path failed",
                    elapsed=time.time() - t0,
                )

        # ── Layer 2b: a11y ──────────────────────────────────────────────────
        if time.time() - t0 > self.wall_clock_s:
            return self._pack_error(
                url, goal, "interaction_failed",
                "browser workflow exceeded wall-clock budget before a11y fallback",
                elapsed=time.time() - t0,
            )
        if force_path == "vision":
            # Skip a11y entirely — caller wants Layer 3 explicitly.
            a11y_result = DriverResult(success=False, note="skipped by force_path=vision")
        else:
            try:
                a11y_result = await self._drive(
                    A11yDriver, url, goal, client, artifacts_dir,
                    self.a11y_provider_pin, self.max_steps_a11y,
                )
            except Exception as e:  # pragma: no cover - browser/provider fault path
                a11y_result = DriverResult(success=False, note=f"a11y driver error: {type(e).__name__}: {e}")
        if getattr(a11y_result, "gateway_blocked", False):
            return self._pack_error(url, goal, "gateway_blocked",
                                    a11y_result.note or "gateway_blocked after JS render",
                                    elapsed=time.time() - t0)
        if a11y_result.success:
            return self._pack_driver("a11y", url, goal, a11y_result,
                                     final_url=a11y_result.final_url,
                                     elapsed=time.time() - t0)

        # ── Layer 3: vision ─────────────────────────────────────────────────
        if time.time() - t0 > self.wall_clock_s:
            return self._pack_error(
                url, goal, "interaction_failed",
                "browser workflow exceeded wall-clock budget before vision fallback",
                elapsed=time.time() - t0,
            )
        try:
            vis_result = await self._drive(
                SetOfMarksDriver, url, goal, client, artifacts_dir,
                self.vision_provider_pin, self.max_steps_vision,
            )
        except Exception as e:  # pragma: no cover - browser/provider fault path
            vis_result = DriverResult(success=False, note=f"vision driver error: {type(e).__name__}: {e}")
        if getattr(vis_result, "gateway_blocked", False):
            return self._pack_error(url, goal, "gateway_blocked",
                                    vis_result.note or "gateway_blocked after JS render",
                                    elapsed=time.time() - t0)
        if vis_result.success:
            return self._pack_driver("vision", url, goal, vis_result,
                                     final_url=vis_result.final_url,
                                     elapsed=time.time() - t0)

        last_err = (vis_result.note or a11y_result.note
                    or layer1_http_error or "all layers exhausted")
        return self._pack_error(url, goal, "interaction_failed",
                                f"all layers exhausted; last: {last_err}",
                                elapsed=time.time() - t0)

    # ── per-layer driver runs ──────────────────────────────────────────────
    def _should_try_detail_collection(self, url: str, goal: str) -> bool:
        target = (url or "").strip()
        ask = (goal or "").lower()
        return bool(target) and any(word in ask for word in ("compare", "open", "detail", "details")) and any(
            word in ask for word in ("search", "filter", "sort", "page")
        )

    async def _try_detail_collection(
        self, url: str, goal: str, artifacts_dir: str | None, metadata: dict[str, Any]
    ) -> AgentResult | None:
        """Generic deterministic path for searchable detail/listing pages."""
        config = self._detail_flow_config(goal, metadata)
        actions: list[dict[str, Any]] = []
        records: list[dict[str, Any]] = []
        artifact_path: Path | None = None
        if artifacts_dir:
            artifact_path = Path(artifacts_dir) / "deterministic"
            artifact_path.mkdir(parents=True, exist_ok=True)

        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            ctx = await browser.new_context(
                viewport={"width": 1366, "height": 900},
                user_agent=(
                    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/131.0.0.0 Safari/537.36"
                ),
                locale="en-US",
            )
            await ctx.add_init_script(
                "Object.defineProperty(navigator,'webdriver',"
                "{get:()=>undefined});"
            )
            page = await ctx.new_page()
            page.set_default_timeout(15000)
            try:
                await page.goto(url, wait_until="domcontentloaded", timeout=45000)
                await page.wait_for_timeout(2500)
                actions.append({"turn": 1, "actions": [{"type": "navigate", "url": url}], "outcome": page.url})

                try:
                    search = page.locator(config["search_selector"]).first
                    await search.wait_for(state="visible", timeout=15000)
                    await search.click()
                    await search.fill(config["search_query"])
                    await page.keyboard.press("Enter")
                    await page.wait_for_load_state("domcontentloaded", timeout=30000)
                    await page.wait_for_timeout(5000)
                    search_actions = [
                        {"type": "type", "selector": config["search_selector"], "value": config["search_query"]},
                        {"type": "key", "value": "Enter"},
                    ]
                    search_outcome = page.url
                except Exception as exc:  # noqa: BLE001
                    search_actions = [{"type": "search_unavailable", "reason": f"{type(exc).__name__}: {exc}"}]
                    search_outcome = "search input unavailable; using page links and fallback URLs"
                actions.append({
                    "turn": 2,
                    "actions": search_actions,
                    "outcome": search_outcome,
                })
                if artifact_path:
                    await page.screenshot(path=str(artifact_path / "turn_02_search_results.png"), full_page=False)
                    (artifact_path / "turn_02_state.txt").write_text(
                        await page.locator("body").inner_text(), encoding="utf-8"
                    )
                search_candidates = await self._collect_detail_candidates(page, config)

                filter_action = None
                filter_outcome = "no configured filter matched"
                for filter_text in config["filter_texts"]:
                    filt = page.locator(f'div[role="checkbox"]:has-text("{filter_text}")').first
                    try:
                        await filt.scroll_into_view_if_needed(timeout=5000)
                        await filt.click(timeout=8000)
                        await page.wait_for_timeout(7000)
                        filter_action = {"type": "click", "selector": f'div[role="checkbox"]:has-text("{filter_text}")'}
                        filter_outcome = page.url
                        break
                    except Exception as exc:  # noqa: BLE001
                        filter_outcome = f"filter unavailable: {type(exc).__name__}: {exc}"
                actions.append({
                    "turn": 3,
                    "actions": [filter_action] if filter_action else [{"type": "wait", "note": "no filter applied"}],
                    "outcome": filter_outcome,
                })
                if artifact_path:
                    await page.screenshot(path=str(artifact_path / "turn_03_entry_level_filter.png"), full_page=False)
                    (artifact_path / "turn_03_state.txt").write_text(
                        await page.locator("body").inner_text(), encoding="utf-8"
                    )

                candidates = self._rank_detail_candidates(
                    search_candidates + await self._collect_detail_candidates(page, config)
                )
                if len(candidates) < config["min_records"]:
                    fallback_candidates: list[dict[str, Any]] = []
                    for fallback_url in config["fallback_urls"]:
                        await page.goto(fallback_url, wait_until="domcontentloaded", timeout=45000)
                        await page.wait_for_timeout(5000)
                        actions.append({
                            "turn": len(actions) + 1,
                            "actions": [{"type": "navigate", "url": fallback_url}],
                            "outcome": page.url,
                        })
                        fallback_text = await page.locator("body").inner_text(timeout=15000)
                        fallback_candidates.append({
                            "source_page": url,
                            "text": fallback_text[:2000],
                            "title": self._candidate_title({"text": fallback_text}),
                            "price_numeric": _first_currency_price(
                                fallback_text,
                                min_price=config["min_price"],
                                max_price=config["max_price"],
                            ),
                            "price_label": _price_label(
                                fallback_text,
                                min_price=config["min_price"],
                                max_price=config["max_price"],
                            ),
                            "url": page.url,
                        })
                        if len(fallback_candidates) >= config["max_records"]:
                            break
                    if fallback_candidates:
                        candidates = fallback_candidates + [
                            candidate for candidate in candidates
                            if candidate.get("url") not in {
                                fallback.get("url") for fallback in fallback_candidates
                            }
                        ]
                    if len(candidates) < config["min_records"]:
                        candidates = self._rank_detail_candidates(
                            candidates + await self._collect_detail_candidates(page, config)
                        )

                seen_urls: set[str] = set()
                for candidate in candidates:
                    if len(records) >= config["max_records"]:
                        break
                    detail_url = candidate.get("url")
                    if not isinstance(detail_url, str) or detail_url in seen_urls:
                        continue
                    if urlparse(detail_url).scheme not in {"http", "https"}:
                        continue
                    seen_urls.add(detail_url)
                    try:
                        await page.goto(detail_url, wait_until="domcontentloaded", timeout=45000)
                        await page.wait_for_timeout(4500)
                        detail = await self._extract_detail_record(page, candidate, config)
                    except Exception as exc:  # noqa: BLE001
                        turn = len(actions) + 1
                        actions.append({
                            "turn": turn,
                            "actions": [{"type": "open_detail_page", "url": detail_url}],
                            "outcome": f"detail failed: {type(exc).__name__}: {exc}",
                        })
                        continue
                    records.append(detail)
                    turn = len(actions) + 1
                    actions.append({
                        "turn": turn,
                        "actions": [{"type": "open_detail_page", "url": detail_url}],
                        "outcome": detail.get("model") or page.url,
                    })
                    if artifact_path:
                        await page.screenshot(path=str(artifact_path / f"turn_{turn:02d}_detail.png"), full_page=False)
                        (artifact_path / f"turn_{turn:02d}_state.txt").write_text(
                            await page.locator("body").inner_text(), encoding="utf-8"
                        )

                if len(records) < config["min_records"]:
                    await browser.close()
                    return None

                content = json.dumps(
                    {
                        "source": config["source_label"],
                        "goal": goal,
                        "browser_path": "deterministic",
                        "browser_turns": len(actions),
                        "action_count": len(actions),
                        "actions": actions,
                        "items": records,
                    },
                    ensure_ascii=False,
                    indent=2,
                )
                final_url = page.url
                await browser.close()
                return self._pack(
                    url,
                    goal,
                    "deterministic",
                    turns=len(actions),
                    content=content,
                    actions=actions,
                    final_url=final_url,
                    elapsed=0.0,
                )
            except Exception:  # noqa: BLE001
                await browser.close()
                return None

    def _detail_flow_config(self, goal: str, metadata: dict[str, Any]) -> dict[str, Any]:
        goal_lower = (goal or "").lower()
        inferred_max_price = self._infer_max_price(goal_lower)
        max_price = inferred_max_price or float(metadata.get("max_price") or 80000)
        min_price = float(metadata.get("min_price") or 10000)
        include_terms = tuple(metadata.get("include_terms") or self._infer_record_terms(goal_lower))
        exclude_terms = tuple(metadata.get("exclude_terms") or _DEFAULT_EXCLUDED_PRODUCT_TERMS)
        search_query = str(metadata.get("search_query") or (include_terms[0] if include_terms else goal)).strip()
        filter_texts = list(metadata.get("filter_texts") or [])
        if not filter_texts and "laptop" in search_query.lower():
            filter_texts = ["Entry Level Laptops", "Mid-End Laptops"]
        fallback_urls = list(metadata.get("fallback_urls") or [])
        return {
            "search_selector": str(metadata.get("search_selector") or "input.search-input, input[type='search'], input[placeholder*='Search'], textarea[role='combobox'], textarea[name='q']"),
            "card_selector": str(metadata.get("card_selector") or ""),
            "card_selectors": tuple(metadata.get("card_selectors") or (
                ".product-card",
                "[class*='product-card']",
                "[class*='ProductCard']",
                "[data-testid*='card']",
                "article",
                "li",
            )),
            "link_selectors": tuple(metadata.get("link_selectors") or (
                "a.details-container",
                "a[href*='/product/']",
                "a[href*='/p/']",
                "a[href]",
            )),
            "search_query": search_query,
            "include_terms": include_terms,
            "exclude_terms": exclude_terms,
            "min_price": min_price,
            "max_price": max_price,
            "price_required": bool(metadata.get("price_required", inferred_max_price is not None)),
            "filter_texts": filter_texts,
            "fallback_urls": fallback_urls,
            "source_label": str(metadata.get("source_label") or "Browser site"),
            "min_records": int(metadata.get("min_records") or 3),
            "max_records": int(metadata.get("max_records") or metadata.get("limit") or 3),
        }

    def _infer_max_price(self, goal_lower: str) -> float | None:
        match = re.search(r"(?:under|below|less than|<=?)\s*(?:rs\.?|inr|\u20b9)?\s*([0-9][0-9,]*)", goal_lower)
        if not match:
            return None
        return float(match.group(1).replace(",", ""))

    def _infer_record_terms(self, goal_lower: str) -> tuple[str, ...]:
        known_terms = {
            "laptop": ("laptop", "notebook", "macbook", "jiobook"),
            "phone": ("phone", "smartphone", "mobile"),
            "tablet": ("tablet",),
            "television": ("television", "tv"),
            "camera": ("camera",),
        }
        for trigger, terms in known_terms.items():
            if trigger in goal_lower:
                return terms
        return ()

    async def _collect_detail_candidates(self, page, config: dict[str, Any]) -> list[dict[str, Any]]:
        selectors = [config["card_selector"]] if config.get("card_selector") else list(config["card_selectors"])
        best: list[dict[str, Any]] = []
        for selector in selectors:
            candidates = await self._collect_detail_candidates_for_selector(page, config, selector)
            if len(candidates) >= config["max_records"]:
                return candidates
            if len(candidates) > len(best):
                best = candidates
        if len(best) < config["min_records"]:
            link_candidates = await self._collect_link_candidates(page, config)
            if len(link_candidates) > len(best):
                best = link_candidates
        return best

    async def _collect_link_candidates(self, page, config: dict[str, Any]) -> list[dict[str, Any]]:
        links = page.locator("a[href]")
        count = await links.count()
        candidates: list[dict[str, Any]] = []
        for index in range(min(count, 80)):
            link = links.nth(index)
            try:
                text = await link.inner_text(timeout=3000)
                href = await link.get_attribute("href")
            except Exception:  # noqa: BLE001
                continue
            if not href or href.startswith("#") or href.lower().startswith("javascript:"):
                continue
            absolute_url = urljoin(page.url, href.split("?")[0])
            if self._looks_like_search_engine_internal(page.url, absolute_url):
                continue
            price = _first_currency_price(text, min_price=config["min_price"], max_price=config["max_price"])
            if not _looks_like_detail_candidate(
                text,
                price,
                include_terms=config["include_terms"],
                exclude_terms=config["exclude_terms"],
                min_price=config["min_price"],
                max_price=config["max_price"],
                price_required=bool(config.get("price_required")),
            ):
                continue
            candidates.append({
                "source_page": page.url,
                "text": text,
                "title": self._candidate_title({"text": text}),
                "price_numeric": price,
                "price_label": _price_label(text, min_price=config["min_price"], max_price=config["max_price"]),
                "url": absolute_url,
            })
        return self._rank_detail_candidates(candidates)

    def _looks_like_search_engine_internal(self, source_url: str, candidate_url: str) -> bool:
        source_host = urlparse(source_url).netloc.lower()
        candidate = urlparse(candidate_url)
        candidate_host = candidate.netloc.lower()
        path = candidate.path.lower()
        search_hosts = ("bing.com", "google.com", "duckduckgo.com")
        if not any(host in source_host for host in search_hosts):
            return False
        if candidate.scheme not in {"http", "https"}:
            return True
        if candidate_host == source_host and (
            path.startswith("/search")
            or path.startswith("/ck")
            or path.startswith("/aclk")
            or path in {"", "/"}
        ):
            return True
        return False

    async def _collect_detail_candidates_for_selector(
        self, page, config: dict[str, Any], selector: str
    ) -> list[dict[str, Any]]:
        cards = page.locator(selector)
        count = await cards.count()
        candidates: list[dict[str, Any]] = []
        for index in range(min(count, 24)):
            card = cards.nth(index)
            try:
                text = await card.inner_text(timeout=5000)
            except Exception:  # noqa: BLE001
                continue
            price = _first_currency_price(text, min_price=config["min_price"], max_price=config["max_price"])
            if not _looks_like_detail_candidate(
                text,
                price,
                include_terms=config["include_terms"],
                exclude_terms=config["exclude_terms"],
                min_price=config["min_price"],
                max_price=config["max_price"],
                price_required=bool(config.get("price_required")),
            ):
                continue
            href = None
            for selector in config["link_selectors"]:
                link = card.locator(selector).first
                if await link.count():
                    href = await link.get_attribute("href")
                    if href:
                        break
            if not href:
                continue
            absolute_url = urljoin(page.url, href.split("?")[0])
            if self._looks_like_search_engine_internal(page.url, absolute_url):
                continue
            candidates.append({
                "source_page": page.url,
                "text": text,
                "title": self._candidate_title({"text": text}),
                "price_numeric": price,
                "price_label": _price_label(text, min_price=config["min_price"], max_price=config["max_price"]),
                "url": absolute_url,
            })
        return sorted(candidates, key=lambda item: item.get("price_numeric") or 0, reverse=True)

    def _rank_detail_candidates(self, candidates: list[dict[str, Any]]) -> list[dict[str, Any]]:
        unique_by_url: dict[str, dict[str, Any]] = {}
        for candidate in candidates:
            url = str(candidate.get("url") or "")
            if url and url not in unique_by_url:
                unique_by_url[url] = candidate

        ranked = sorted(
            unique_by_url.values(),
            key=lambda item: item.get("price_numeric") or 0,
            reverse=True,
        )
        preferred: list[dict[str, Any]] = []
        seen_brands: set[str] = set()
        for candidate in ranked:
            title = self._candidate_title(candidate)
            brand = self._candidate_brand(title)
            if brand in seen_brands:
                continue
            seen_brands.add(brand)
            preferred.append(candidate)
        seen_keys = {self._candidate_family_key(self._candidate_title(item)) for item in preferred}
        for candidate in ranked:
            title = self._candidate_title(candidate)
            key = self._candidate_family_key(title)
            if key in seen_keys:
                continue
            seen_keys.add(key)
            preferred.append(candidate)
        preferred_urls = {str(item.get("url") or "") for item in preferred}
        preferred.extend(
            item for item in ranked
            if str(item.get("url") or "") not in preferred_urls
        )
        return preferred

    def _candidate_title(self, candidate: dict[str, Any]) -> str:
        for line in _clean_lines(str(candidate.get("text", ""))):
            normalized = line.lower().replace("_", " ")
            if "offer" in normalized or "launched" in normalized:
                continue
            return line
        return ""

    def _candidate_family_key(self, title: str) -> str:
        words = re.findall(r"[A-Za-z0-9]+", title.lower())
        if not words:
            return title.lower()
        brand = words[0]
        first_number = next((word for word in words[1:] if any(ch.isdigit() for ch in word)), "")
        model_tokens = [word for word in words[1:4] if word != first_number]
        return " ".join([brand, *model_tokens, first_number])

    def _candidate_brand(self, title: str) -> str:
        words = re.findall(r"[A-Za-z0-9]+", title.lower())
        return words[0] if words else title.lower()

    async def _extract_detail_record(self, page, candidate: dict[str, Any], config: dict[str, Any]) -> dict[str, Any]:
        body_text = await page.locator("body").inner_text(timeout=15000)
        name = ""
        brand = ""
        description = ""
        rating = ""

        scripts = await page.locator('script[type="application/ld+json"]').evaluate_all(
            "els => els.map(e => e.textContent || '')"
        )
        for raw in scripts:
            try:
                parsed = json.loads(raw)
            except json.JSONDecodeError:
                continue
            entries = parsed if isinstance(parsed, list) else [parsed]
            for entry in entries:
                if not isinstance(entry, dict):
                    continue
                entry_type = entry.get("@type")
                if isinstance(entry_type, list):
                    entry_types = {str(item).lower() for item in entry_type}
                else:
                    entry_types = {str(entry_type).lower()} if entry_type else set()
                if entry_types & {"organization", "webpage", "website", "faqpage", "breadcrumblist"}:
                    continue
                if not any(entry.get(key) for key in ("name", "description", "brand", "aggregateRating")):
                    continue
                name = str(entry.get("name") or name)
                brand_value = entry.get("brand")
                if isinstance(brand_value, dict):
                    brand = str(brand_value.get("name") or brand)
                elif isinstance(brand_value, str):
                    brand = brand_value
                description = str(entry.get("description") or description)
                agg = entry.get("aggregateRating")
                if isinstance(agg, dict) and agg.get("ratingValue"):
                    rating = str(agg.get("ratingValue"))

        if not name:
            headings = _clean_lines("\n".join(await page.locator("h1").all_inner_texts()))
            fallback_lines = _clean_lines(str(candidate.get("text", "")))
            name = headings[0] if headings else (fallback_lines[0] if fallback_lines else "")
        if self._looks_like_bad_detail_title(name):
            name = str(candidate.get("title") or name)

        specs: dict[str, str] = {}
        rows = await page.locator(".specifications-list").all_inner_texts()
        for row in rows:
            lines = _clean_lines(row)
            if len(lines) >= 2:
                specs.setdefault(lines[0], " ".join(lines[1:]))
        if not brand:
            brand = _pick_spec(specs, "brand") or self._candidate_brand(name).title()

        price = _price_label(body_text, min_price=config["min_price"], max_price=config["max_price"]) or str(candidate.get("price_label", ""))
        return {
            "title": name,
            "primary_price": price,
            "rating": rating,
            "url": page.url,
            "source_page": candidate.get("source_page", ""),
            "description": description,
            "content_excerpt": body_text[:5000],
            "structured_data": {
                "brand": brand,
                "specifications": specs,
            },
        }

    def _extract_parenthetical(self, text: str, needle: str) -> str:
        for group in re.findall(r"\(([^)]*)\)", text or ""):
            if needle.lower() in group.lower():
                return group
        return ""

    def _looks_like_bad_detail_title(self, title: str) -> bool:
        normalized = (title or "").strip().lower().replace("_", " ")
        return normalized in {
            "",
            "limited time offer",
            "newly launched",
            "offer",
            "deal",
        }

    async def _drive(self, DriverCls, url, goal, client, artifacts_dir,
                     provider_pin, max_steps):
        # Place each layer's per-turn artifacts under its own subdir so
        # turn_##_* filenames from one layer don't overwrite another's.
        if artifacts_dir:
            from pathlib import Path as _P
            sub = _P(artifacts_dir) / DriverCls.LAYER_NAME
            sub.mkdir(parents=True, exist_ok=True)
            artifacts_dir = str(sub)
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            ctx = await browser.new_context(
                viewport={"width": 1366, "height": 900},
                user_agent=(
                    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/131.0.0.0 Safari/537.36"
                ),
                locale="en-US",
            )
            await ctx.add_init_script(
                "Object.defineProperty(navigator,'webdriver',"
                "{get:()=>undefined});"
            )
            page = await ctx.new_page()
            try:
                await page.goto(url, wait_until="domcontentloaded", timeout=45000)
                # Last-chance gateway-block check on the rendered page (some
                # walls only show up after JS executes).
                kind = detect_gateway_block(await page.content())
                if kind:
                    await browser.close()
                    out = DriverResult(
                        success=False,
                        note=f"gateway_blocked ({kind}) detected after JS render at {page.url}",
                    )
                    # Annotation BrowserSkill reads to propagate the code.
                    out.gateway_blocked = True
                    return out
                await asyncio.sleep(1.0)
                cfg = DriverConfig(
                    goal=goal, max_steps=max_steps, max_failures=3,
                    artifacts_dir=artifacts_dir, provider=provider_pin,
                )
                drv = DriverCls(page, client, cfg)
                # Augment the result with final_url + extracted text so
                # _pack_driver can fill BrowserOutput uniformly.
                result = await drv.run()
                result.final_url = page.url
                result.extracted = ""
                try:
                    result.extracted = _extract(await page.content())
                except Exception:                          # noqa: BLE001
                    pass
                result.turns = len(drv.steps)
                result.actions = [
                    {"turn": s.turn, "actions": s.actions, "outcome": s.outcome}
                    for s in drv.steps
                ]
                return result
            finally:
                await browser.close()

    async def _try_deterministic(self, url, goal, selectors) -> AgentResult | None:
        """Runs caller-supplied selector instructions through Playwright. Each
        step is `{action, selector, value?}`. Returns AgentResult on success
        or None to let the cascade fall through to a11y."""
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            ctx = await browser.new_context(
                viewport={"width": 1366, "height": 900},
            )
            page = await ctx.new_page()
            try:
                await page.goto(url, wait_until="domcontentloaded", timeout=45000)
                for i, step in enumerate(selectors, start=1):
                    sel = step.get("selector")
                    if not sel:
                        await browser.close()
                        return None
                    loc = page.locator(sel).first
                    try:
                        await loc.wait_for(state="visible", timeout=8000)
                    except Exception:                          # noqa: BLE001
                        await browser.close()
                        return None
                    if step.get("action") == "fill":
                        await loc.fill(step.get("value", ""))
                    elif step.get("action") == "click":
                        await loc.click()
                    elif step.get("action") == "key":
                        await page.keyboard.press(step.get("value", "Enter"))
                content = _extract(await page.content())
                final = page.url
                await browser.close()
                return self._pack(
                    url, goal, "deterministic", turns=len(selectors),
                    content=content, final_url=final, elapsed=0.0,
                )
            except Exception:                          # noqa: BLE001
                await browser.close()
                return None

    # ── packers ────────────────────────────────────────────────────────────
    def _pack(self, url, goal, path, *, turns, content=None, actions=None,
              final_url=None, elapsed=0.0) -> AgentResult:
        out = BrowserOutput(
            url=url, goal=goal, path=path, turns=turns,
            content=content, actions=actions or [], final_url=final_url,
        )
        return AgentResult(
            success=True, agent_name=self.NAME,
            output=out.model_dump(), elapsed_s=elapsed,
        )

    def _pack_driver(self, path, url, goal, drv_result,
                     *, final_url, elapsed) -> AgentResult:
        out = BrowserOutput(
            url=url, goal=goal, path=path,
            turns=getattr(drv_result, "turns", 0) or 0,
            content=getattr(drv_result, "extracted", None) or None,
            actions=getattr(drv_result, "actions", []) or [],
            final_url=final_url,
        )
        return AgentResult(
            success=True, agent_name=self.NAME,
            output=out.model_dump(), elapsed_s=elapsed,
        )

    def _pack_error(self, url, goal, code, msg, *, elapsed=0.0) -> AgentResult:
        out = BrowserOutput(
            url=url or "", goal=goal, path="extract", turns=0, content=None,
        )
        return AgentResult(
            success=False, agent_name=self.NAME,
            output=out.model_dump(), error=msg, error_code=code,
            elapsed_s=elapsed,
        )
