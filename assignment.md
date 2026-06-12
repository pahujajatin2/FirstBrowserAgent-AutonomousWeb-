Base Code: D:\Projects\EAGv3\S9\S9SharedCode
Gateway Base Code:D:\Projects\EAGv3\S9\llm_gatewayV9

Headless login to web page can be done using pythn script before executing assignment.
###############
Design choices:
The shipped Browser skill uses Playwright, Pillow, httpx, trafilatura, and the V9 gateway client. No agentic frameworks.
The force_path knob exists for two reasons: debugging (to exercise a specific layer during testing) and the rare production case where the caller already knows from context that vision is required (for example, a downstream skill that produced a screenshot artifact and wants the Browser to act on it). The natural cascade is the default. The knob is opt-in metadata.
The driver code under S9/code/browser/ was ported from the experimental phase unchanged. The shared BaseDriver structure, with SetOfMarksDriver and A11yDriver differing only in _decide(), held up under integration.
The detect_gateway_block helper sits in browser/skill.py instead of browser/dom.py. The integration pass was told to leave the driver core untouched. This is documented as a small spec deviation in VALIDATION.md §7. A future pass will move it to dom.py where it structurally belongs.

###################

A 2026 browser agent that costs cents per session does the cheap thing first and escalates only when the cheap thing fails. The Browser skill has four layers.

Layer 1: extract. Use httpx (Python HTTP library) to download the page, then trafilatura (a library that pulls main article text out of messy HTML) to get the content. No browser is launched. No LLM is called. This handles all static content sites.

Layer 2a: deterministic. Use Playwright (a tool that controls a real browser from Python code) with hand-written CSS selectors. CSS selectors are rules like .product-title that find elements on a page. When selectors are stable and known for a target site, the agent clicks and extracts directly. No LLM is called here either.

Layer 2b: accessibility tree. Use Playwright plus the accessibility tree, called the a11y tree. The a11y tree is the structured view of a page that screen readers use. It contains only meaningful elements (buttons, links, form fields, headings) and skips decoration, scripts, and hidden markup. A cheap text LLM reads a short text summary of the tree and picks an action. Playwright runs the action.

Layer 3: vision. Use Playwright plus set-of-marks plus a VLM. A VLM (vision-language model) is a model that can read an image and answer questions about it. Set-of-marks means drawing numbered boxes over the clickable elements in a screenshot so the model can point at things by number. This is the most expensive layer and is only used when the a11y tree is empty or unhelpful.

Precondition. Above all four layers sits a check: the page must actually load. When CAPTCHA (the "are you a human" challenge), login walls, geographic blocks, or rate limits stop the page from rendering, no later layer can save the agent. The Browser skill detects the common blocking patterns and returns error_code="gateway_blocked" so the orchestrator can try another path.

######################
Browser Prompt:
browser:
  prompt: prompts/browser.md
  description: |
    Fetches and interacts with web pages through a four-layer cascade
    (extract, deterministic, a11y, vision). Input metadata accepts url
    (required) and goal (required). Returns BrowserOutput with the
    chosen layer surfaced as output.path. Use when the Researcher
    skill's fetch_url is insufficient: JavaScript-rendered content,
    interactive widgets, multi-page workflows.
  provider_pin: null
  
Pydantic class
class BrowserOutput(BaseModel):
    url: str
    goal: str
    path: Literal["extract", "deterministic", "a11y", "vision"]
    turns: int
    content: str | None = None
    actions: list[dict] = []
    final_url: str | None = None
######################
Concepts:
Accessibility tree (a11y tree). A parallel structured view of the page that browsers maintain for screen readers. It contains only meaningful elements: buttons, links, headings, form fields, landmarks. It strips out CSS, scripts, hidden elements, and decoration. "a11y" is shorthand for "accessibility" (a, then 11 letters, then y).

Set-of-marks. A technique for letting a vision-language model pick an element on a page. Take a screenshot, draw numbered boxes over each clickable element, and ask the model to pick a number. The convention emerged around 2024 and is the standard input format for visual web agents. Background paper: https://arxiv.org/abs/2310.11441

VLM (Vision-Language Model). A model that can read both text and images. Examples in 2026: Gemini 3.1 Pro, GPT-5.5, Claude Opus 4.7, Qwen2.5-VL. The Browser skill uses Gemini 3.1 Flash-Lite by default through V9.

LLM (Large Language Model). A model that reads and writes text. All the planners, distillers, and formatters in this course are LLMs. A VLM is an LLM that can also read images.

DPR (Device Pixel Ratio). On high-resolution displays (like Retina), one CSS pixel maps to more than one screen pixel. A button at CSS coordinate (200, 300) is at screen coordinate (400, 600) on a 2x display. Set-of-marks has to account for this so the boxes land on the right elements in the screenshot.

Headless browser. A real browser (Chromium, Firefox, WebKit) running without a visible window. The page loads, JavaScript executes, the DOM is built. The only thing missing is the window on your screen. Headless is faster and uses less memory than headed browsing.

CSS selectors. Rules that pick elements on a page. Examples: .product-title picks anything with the CSS class product-title. #main-button picks the element with id main-button. div.card > h2 picks an h2 directly inside a div of class card. Layer 2a uses CSS selectors hand-written by the developer. Reference: https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_selectors

CAPTCHA. A challenge that asks "are you a human?" Common forms: pick the squares with traffic lights, type the wavy text, hold the button. CAPTCHAs block agents at the precondition layer.

Popover, dropdown. Small UI panels that appear when a trigger is clicked. A sort dropdown that opens to show "Most likes / Most downloads / Newest" is a popover. The items inside do not exist in the DOM until the trigger is clicked.

DAG (Directed Acyclic Graph). A graph of nodes connected by edges where the edges have a direction and there are no cycles. Session 8 uses a DAG to represent the plan: nodes are agents, edges are dependencies, execution flows in the direction of the edges.

Sites and applications mentioned
Hugging Face. A platform for sharing open-source models and datasets. The Layer 2b test filters the model index by tag and sorts by popularity. Site: https://huggingface.co/

Excalidraw. A browser-based whiteboard drawing tool. The set-of-marks dedupe diagnostic was found here. Site: https://excalidraw.com/

tldraw, Photopea, Piskel, OpenProcessing. Browser-based drawing, image editing, pixel art, and sketch tools tested in §9 for the natural Layer 3 cascade. All escalated to Layer 2b instead.

Redfin. A real-estate listing site. The Layer 1 request returns a CAPTCHA page, which surfaced the precondition layer in §10.

Frameworks the course does NOT use
LangChain, LlamaIndex, CrewAI, AutoGen. Third-party agentic frameworks. The course does not use any of them on the shipped path. The reason: students should be able to write the gateway, the skill catalogue, and the orchestrator themselves so they understand how each piece works. The assignment forbids these frameworks for the same reason.
###############################

Lets try browser automation skill to read below items
when this web pasge is not available, ask user to change this link
https://axiom.theschoolofai.in/courses/cmox5yhwl000107pgrjx41sqk/sessions/cmq1qpms50cla08ql71j46z18/lesson

Major Items to be taken reference:
The accessibility tree, in more detail
Set-of-marks, in more detail
Layer 1 example: Hacker News
Layer 2a example: Amazon
Layer 2b example: Hugging Face filter
Layer 3 example: a canvas-only page
The precondition layer: Redfin
Four integration diagnostics
Two gateway fixes worth marking

#############################
Build a browser-capable agent that completes a real comparison task on the web and produces a replay view of the run.
we will solve below problem out of 4 prblems mentioned on web link
Compare 3 laptops under ₹80,000.

The agent must perform at least three visible browser actions, such as search, filter, sort, open product/detail pages, 
switch tabs, expand hidden content, or submit a form. Passive scraping from search snippets is not accepted

The final output must include a structured comparison table and a replay viewer/report showing:

1. Original user goal
2. Planner DAG
3. Browser path chosen: extract / deterministic / a11y / vision / blocked
4. Browser actions taken
5. Screenshots or page-state logs
6. Extracted data
7. Final comparison table
8. Turn count and cost summary

Need to create 
replay trace/log, final comparison output, and a short architecture note. 

########################
Glssary:
Glossary: terms and libraries used in this session
This section explains every term and library that appears in this file. Use it as a reference. Official documentation links are included where the project has one.

Python libraries
httpx. A modern Python library for making HTTP requests. Similar to the older requests library but supports async and HTTP/2. The Browser skill uses it in Layer 1 to download pages without launching a browser. Docs: https://www.python-httpx.org/

trafilatura. A Python library that takes messy HTML from a real web page and pulls out the main article text. It removes navigation, ads, footers, and other clutter. The Browser skill uses it in Layer 1 right after httpx downloads the page. Docs: https://trafilatura.readthedocs.io/

Playwright. A tool from Microsoft for controlling a real Chromium, Firefox, or WebKit browser from code. You write Python (or JavaScript or other languages), Playwright clicks buttons and types text in an actual browser. The Browser skill uses Playwright for Layers 2a, 2b, and 3. Docs: https://playwright.dev/python/

Pillow. The standard Python library for working with images. You can open, edit, draw on, and save images. The Browser skill uses Pillow to draw numbered boxes on screenshots for set-of-marks. Docs: https://pillow.readthedocs.io/

FAISS. A vector search library from Meta. Given a query vector, it finds the closest matching vectors in a stored collection. Session 7 added FAISS for semantic memory. Repo: https://github.com/facebookresearch/faiss

NetworkX. A Python library for graphs (nodes connected by edges). Session 8 uses it as the substrate for the multi-agent DAG. Docs: https://networkx.org/

Pydantic. A Python library that validates data against typed models. Every typed boundary between agents in the course uses Pydantic. AgentResult, BrowserOutput, and NodeSpec are all Pydantic models. Docs: https://docs.pydantic.dev/

SQLite. A small, file-based database that comes built into Python. The V9 cost ledger writes to a SQLite file. No server is needed. Docs: https://www.sqlite.org/

Protocols and standards
MCP (Model Context Protocol). An open protocol for an AI model to call external tools. Session 4 covered MCP in depth. The course uses MCP for web_search, fetch_url, search_knowledge, and other tools. Docs: https://modelcontextprotocol.io/

CDP (Chrome DevTools Protocol). The wire format that Chrome DevTools uses to talk to the Chrome browser. It is the same protocol Playwright uses under the hood to control Chromium. The Browser skill uses the lower-level CDP only for debugging the full accessibility tree. Docs: https://chromedevtools.github.io/devtools-protocol/

ARIA (Accessible Rich Internet Applications). A web standard for accessibility labels. Web developers add ARIA attributes like role="button" or aria-label="Sort by likes" so screen readers know what each element is. The accessibility tree is built from ARIA plus the underlying HTML semantics. Docs: https://www.w3.org/WAI/standards-guidelines/aria/

DOM (Document Object Model). The structured representation of a web page that JavaScript can read and modify. When you open DevTools and look at the Elements tab, you are looking at the DOM. Pages can be 6 MB of DOM and still only 30 KB of accessibility tree. Docs: https://developer.mozilla.org/en-US/docs/Web/API/Document_Object_Model

################
lets create flow diagram in this md file only using below components present in code:

User Goal

Planner

Researcher
Find candidate URLs

Browser Skill
Interact with website

Cheapest correct path?

Extract
Static page

Deterministic
CSS selectors

A11y
Accessibility tree

Vision
Set-of-marks

Gateway Blocked
Recover or report

Distiller

QA / Critic

Replay Viewer

Final Comparison Table


Flow Diagram

User Goal
  |
  v
Planner
  |
  v
Researcher
Find candidate URLs
  |
  v
Browser Skill
Interact with website
  |
  v
Cheapest correct path?
  |
  +-------------------------------+
  |          |          |         |
  v          v          v         v
Extract    Deterministic  A11y    Vision
Static     CSS selectors  Accessibility     Set-of-marks
page                     tree
  |
  v
Gateway Blocked
Recover or report
  |
  v
Distiller
  |
  v
QA / Critic
  |
  v
Replay Viewer
  |
  v
Final Comparison Table