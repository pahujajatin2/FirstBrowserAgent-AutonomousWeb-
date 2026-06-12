# Next Steps: Completing the Assignment

## Current State

✓ **browser_agent.py**: Properly wraps `flow.Executor` (thin entry point)
✓ **architecture.md**: Updated to reflect flow.py orchestrator structure
✓ **Base code imported**: flow.py, skills.py, schemas.py, browser/skill.py, prompts/
✓ **Session persistence**: Ready (nodes/ directory, JSON records)

## What Still Needs to Be Done

### 1. Install Dependencies (Blocking)
```bash
cd d:\Projects\AssignmentS9BrowserUseCase
uv sync
uv run playwright install chromium
```

### 2. Start LLM Gateway (Blocking)
```bash
cd d:\Projects\EAGv3\S9\llm_gatewayV9
uv run python main.py
# Runs at http://localhost:8109
```

### 3. Customize Prompts for Laptop Comparison

#### 3.1 `prompts/planner.md`
Current: Generic multi-agent planner
**Needs**: Customize to recognize e-commerce comparison tasks

Additions:
```markdown
## Assignment: Laptop Comparison Task

When the user asks for a product comparison on e-commerce sites:
1. Route to BrowserSkill with the product search goal
2. Chain Distiller to extract structured data
3. Chain Formatter to produce comparison table
4. Use Critic as quality gate on extracted data

Example routing:
- Input: "Compare 3 laptops under 80000"
- Successors: [browser_0 (goal: search & click), distiller_0, formatter_0]

The browser must perform at least 3 interactive actions:
- Click on search filters (price range, brand, rating)
- Sort by rating or price
- Click on product titles to view specifications
- Extract model name, price, rating from each product page

DO NOT use passive scraping from search snippets alone.
```

#### 3.2 `prompts/browser.md`
Current: Generic browser navigation prompt
**Needs**: Customize for Amazon.in laptop search

Replace/enhance with:
```markdown
## Task: Search and Compare Laptops on Amazon.in

URL: https://www.amazon.in/s?k=laptops+under+80000

Goal: Find and compare specifications for 3 best-rated laptops under ₹80,000

Required interactive actions (at least 3):
1. Apply price filter (₹0 - ₹80,000)
2. Sort by: Rating (High to Low) OR Sort by: Price (Low to High)
3. Click on at least 3 product titles to view:
   - Model/Brand name
   - Exact price
   - Customer rating
   - Key specs (RAM, Storage, Processor)
   - Product URL

Do NOT rely on snippet data from search results page alone.

Output format (after all interactions):
{
  "laptops": [
    {"model": "...", "price": "...", "rating": "...", "specs": "..."},
    {"model": "...", "price": "...", "rating": "...", "specs": "..."},
    {"model": "...", "price": "...", "rating": "...", "specs": "..."}
  ]
}
```

#### 3.3 `prompts/distiller.md`
Current: Generic structured data extraction
**Needs**: Specialize for laptop data normalization

Additions:
```markdown
## Task: Extract Laptop Comparison Data

Input: Extracted HTML/text from browser interactions on Amazon.in

Extract for each laptop:
- Brand & Model name
- Price (in ₹)
- Customer rating (1-5 stars)
- Processor type
- RAM (GB)
- Storage (GB/TB)
- Display size (inches)
- Product URL

Output: JSON array of 3 laptop objects with above fields
Validate: At least 3 unique laptops, prices all < ₹80,000, ratings present
```

#### 3.4 `prompts/formatter.md`
Current: Generic output formatting
**Needs**: Produce markdown comparison table

Additions:
```markdown
## Task: Create Laptop Comparison Table

Input: Structured laptop data from Distiller (JSON array)

Output: Markdown table with columns:
| Brand & Model | Price (₹) | Rating | Processor | RAM | Storage | Display | Amazon Link |
|---|---|---|---|---|---|---|---|

Example:
| Lenovo ThinkBook 14 | ₹45,999 | 4.2 | Intel i5-12450H | 8GB | 512GB SSD | 14" | [Link] |
| Dell Inspiron 15 | ₹52,990 | 4.0 | Intel i7-12700H | 16GB | 1TB SSD | 15.6" | [Link] |
| ASUS Vivobook 15 | ₹39,990 | 4.1 | AMD Ryzen 5 5500U | 8GB | 256GB SSD | 15.6" | [Link] |

Ensure: 
- All prices < ₹80,000
- 3+ laptops compared
- Links to Amazon product pages included
```

#### 3.5 `prompts/critic.md`
Current: Generic quality gate
**Needs**: Validate laptop comparison data

Additions:
```markdown
## Validation: Laptop Comparison Quality

Approve only if:
✓ Exactly 3 laptops compared
✓ All prices < ₹80,000
✓ Ratings present and valid (1-5 stars)
✓ Brand names distinct
✓ Specifications complete (processor, RAM, storage, display)
✓ Amazon links included
✓ Table format correct (Markdown with | separators)

Reject if:
✗ Less than 3 laptops
✗ Any price >= ₹80,000
✗ Missing ratings
✗ Incomplete specs
✗ Broken or missing links
✗ Data not extracted from actual product pages (only search snippets)

If rejected: Ask Distiller to retry with more detailed extraction from product pages.
```

### 4. Verify agent_config.yaml

**Check these entries exist and are correct:**

```yaml
skills:
  planner:
    provider: llm
    prompt: prompts/planner.md
    temperature: 0.0
    max_tokens: 2000
  
  browser:
    provider: browser
    prompt: prompts/browser.md
    temperature: 0.0
    max_tokens: 1024
    gateway_url: http://localhost:8109
    max_steps: 15
    wall_clock_limit_s: 120
  
  distiller:
    provider: llm
    prompt: prompts/distiller.md
    temperature: 0.0
    max_tokens: 1500
  
  critic:
    provider: llm
    prompt: prompts/critic.md
    temperature: 0.0
    max_tokens: 500
  
  formatter:
    provider: llm
    prompt: prompts/formatter.md
    temperature: 0.0
    max_tokens: 3000
```

### 5. Test Run

**Command:**
```bash
python browser_agent.py "Compare 3 best-rated laptops under 80000 rupees from Amazon India using multiple interactive actions: search, filter by price and rating, click on each product to view specs, then create a detailed comparison table"
```

**Expected Output:**
```
════════════════════════════════════════════════════════════════════════════════
ASSIGNMENT S9: Browser Agent for Laptop Comparison
════════════════════════════════════════════════════════════════════════════════

Query: Compare 3 best-rated laptops...

The orchestrator will:
  1. Planner: Decompose task...
  2. Browser: Navigate e-commerce site...
  3. Distiller: Extract structured data...
  4. Formatter: Produce final comparison table

════════════════════════════════════════════════════════════════════════════════

[planner_0] planner           complete  (2.3s)
[browser_0] browser           complete  (45.1s)
  - Path: a11y
  - Actions: 4
  - Screenshots: 4

[distiller_0] distiller       complete  (1.8s)
[critic_0] critic             complete  (0.9s)
[formatter_0] formatter       complete  (1.2s)

════════════════════════════════════════════════════════════════════════════════
FINAL ANSWER
════════════════════════════════════════════════════════════════════════════════

| Brand & Model | Price | Rating | Processor | RAM | Storage | Display | Link |
|---|---|---|---|---|---|---|---|
| Lenovo ThinkBook 14 | ₹45,999 | 4.2 | Intel i5 | 8GB | 512GB | 14" | [Link] |
| ...
```

### 6. Generate Replay Report

**Check session output in:** `_s/{session_id}/`

**Files created:**
- `query` - Original user query
- `graph.jsonl` - DAG structure (nodes and edges)
- `nodes/planner_0.jsonl` - Planner execution record
- `nodes/browser_0.jsonl` - Browser execution record (path, actions, screenshots)
- `nodes/distiller_0.jsonl` - Extracted data
- `nodes/formatter_0.jsonl` - Final comparison table

**Replay generation** (if needed):
```python
# replay.py already exists, can be used to generate markdown replay
from replay import format_replay
replay_md = format_replay(session_id, "_s")
print(replay_md)
```

### 7. Verify Assignment Requirements Met

**Checklist:**
- [ ] **At least 3 visible browser actions**: Search → Filter → Click on products
- [ ] **Real web interaction**: Using Amazon.in, not mock data
- [ ] **Comparison task completed**: Table with 3+ laptops
- [ ] **Replay view generated**: Shows goal → DAG → browser path → actions → screenshots → data → table → costs
- [ ] **Passive scraping avoided**: Each laptop's specs extracted from product page, not search snippet
- [ ] **Cost & turn summary**: Included in final output
- [ ] **No forbidden frameworks**: Using only base code (flow.py, skills.py, browser/skill.py)

## Architecture Recap

```
browser_agent.py
    ↓
flow.Executor.run(query)
    ↓
Graph + SkillRegistry (from agent_config.yaml)
    ↓
Planner skill (prompts/planner.md)
    ↓ (creates initial DAG)
    ├→ Browser skill (prompts/browser.md)
    │   ↓
    │   Layer cascade: extract → deterministic → a11y → vision
    │   ↓
    │   (must reach a11y or vision for 3+ actions)
    │
    └→ Distiller skill (prompts/distiller.md)
        ↓
        Critic skill (prompts/critic.md)
        ↓ (if approved)
        Formatter skill (prompts/formatter.md)
        ↓
        Final markdown table
```

## Priority Order

1. **Install deps & start gateway** (essential)
2. **Customize prompts** (critical for correct DAG routing)
3. **Verify config** (ensure skills are registered)
4. **Test run** (validate end-to-end flow)
5. **Review session records** (check replay generation)
6. **Generate final replay report** (output required by assignment)

## Files Modified/Created

**Modified:**
- ✓ browser_agent.py (replaced with flow.py wrapper)
- ✓ architecture.md (updated to reflect orchestrator structure)

**To be modified:**
- prompts/planner.md (customize for laptop task)
- prompts/browser.md (customize for Amazon.in search)
- prompts/distiller.md (specialize for laptop data)
- prompts/formatter.md (produce comparison table)
- prompts/critic.md (validate laptop data)
- agent_config.yaml (if needed, adjust skill parameters)

**Already in place (don't modify):**
- flow.py, skills.py, schemas.py (base code)
- browser/skill.py, browser/client.py (base code)
- replay.py (for replay generation)

## Environment Variables Needed

For LLM gateway to work:
```bash
export GOOGLE_API_KEY=<your_gemini_key>
# or
export OPENAI_API_KEY=<your_openai_key>
# or
export ANTHROPIC_API_KEY=<your_claude_key>
```

Choose one based on which models are available in your V9 gateway configuration.

## Success Criteria

The assignment is complete when:
1. ✓ `python browser_agent.py "Compare 3 laptops..."` runs end-to-end
2. ✓ Browser performs 3+ interactive actions on Amazon.in
3. ✓ Session records saved in `_s/{session_id}/`
4. ✓ Final answer includes comparison table
5. ✓ Replay shows all steps: goal → DAG → browser path → actions → screenshots → data → table → costs
6. ✓ No forbidden frameworks used (only base code)
