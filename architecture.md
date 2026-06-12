# Architecture: Flow-Based Multi-Agent Orchestrator

## Overview

**The assignment uses `flow.py` as the main orchestrator for a multi-agent DAG (directed acyclic graph).**

This is the **base code architecture**—not a custom implementation.

Entry point: **browser_agent.py** is a thin wrapper around `flow.Executor`.

## Multi-Agent Data Flow

```
User Query
    ↓
Planner (decompose task, routing)
    ↓
Browser Skill (navigate web, 3+ actions)
    ↓
Distiller (extract structured data)
    ↓
Critic (validate quality)
    ↓
Formatter (produce final table)
    ↓
Final Answer
```

## Browser Skill Cascade

1. Extract (Layer 1)
   - Uses `httpx` + `trafilatura`
   - No browser launch
   - Cheap and fast for static pages
2. Deterministic (Layer 2a)
   - Uses `playwright` with hand-written CSS selectors
   - Targets known e-commerce search result layouts
   - No LLM involvement
3. A11y (Layer 2b)
   - Uses Playwright accessibility tree snapshot
   - Reads meaningful page structure for clickable products and controls
   - Falls back when deterministic selectors are insufficient
4. Vision (Layer 3)
   - Uses screenshot + set-of-marks style box annotations
   - Most expensive path, used when the page cannot be parsed by earlier layers

### Costs by Layer

| Layer | Name | Cost | Use Case |
|-------|------|------|----------|
| 1 | Extract | ₹0.02 | Static pages, no interactions |
| 2a | Deterministic | ₹0.10 | CSS selectors work, known structure |
| 2b | A11y | ₹0.40 | Dynamic content, LLM reasoning |
| 3 | Vision | ₹1.00 | Complex UIs, visual reasoning required |

**Assignment Requirement**: Must force Layer 2b/3 to achieve **3+ visible browser actions**.

## Base Code Framework (flow.py)

### Key Classes & Functions

**Executor.run(query, session_id, resume)**
- Main orchestrator entry point
- Creates/resumes DAG from session store
- Executes ready nodes in parallel
- Returns final formatted answer

**Graph (NetworkX wrapper)**
- Manages multi-agent DAG
- `add_node(skill_name, inputs, metadata)` → create node
- `ready_nodes()` → find executable nodes (dependencies met)
- `extend_from(node_id, result)` → dynamically add successors
- `mark(node_id, status)` → update execution status

**SkillRegistry (from agent_config.yaml)**
- Loads skill definitions and parameters
- Maps skill names to LLM gateway or BrowserSkill

### Execution Loop (Simplified)

```python
while True:
    ready = graph.ready_nodes()  # Which skills can run now?
    if not ready: break
    
    # Run all ready skills in parallel
    for result in asyncio.gather(*[run_skill(skill) for skill in ready]):
        graph.mark(skill_node, "complete")
        graph.extend_from(skill_node, result)  # Add successors dynamically
```

## Customization Points

### What NOT to Change (Base Code):
- `flow.py` - Core orchestrator
- `skills.py` - Skill dispatcher  
- `browser/skill.py` - 4-layer cascade
- `browser/client.py` - LLM gateway client
- `schemas.py` - Type definitions

### What TO Customize:

#### 1. `prompts/planner.md`
Teaches Planner to decompose the laptop comparison task:
- Recognize e-commerce/product comparison tasks
- Route to BrowserSkill for interactive search
- Chain Distiller as successor
- Set up Formatter as final node

#### 2. `prompts/browser.md`
Teaches Browser skill to:
- Search for "laptops under 80000" on Amazon.in
- Filter by rating, brand, price range
- Click on 3+ products to view specs
- Extract model, price, rating, link

#### 3. `prompts/distiller.md`
Teaches Distiller to:
- Parse extracted HTML/text for laptop listings
- Extract structured data: name, price, rating, specs
- Output JSON array of products

#### 4. `prompts/formatter.md`
Teaches Formatter to:
- Read structured laptop data
- Generate markdown comparison table
- Include model, price, rating, key specs, link

#### 5. `agent_config.yaml`
Configure skill routing and parameters:
```yaml
browser:
  gateway_url: http://localhost:8109
  max_steps: 15
  wall_clock_limit_s: 120
```

## Session Persistence & Replay

Flow maintains session state in `_s/{session_id}/`:
- `query` - Original user query
- `graph.jsonl` - DAG structure
- `nodes/{node_id}.jsonl` - Each node's execution record

**NodeState** (persisted per node):
```
{
  node_id: "browser_0",
  skill: "browser",
  status: "complete",
  inputs: ["USER_QUERY"],
  result: {
    success: true,
    output: {
      path: "a11y",
      actions: 3,
      content: "...",
      final_url: "..."
    },
    elapsed_s: 45.3,
    cost: 0.40
  },
  prompt_sent: "...",
  started_at: 1234567890,
  completed_at: 1234567935
}
```

## Entry Point: browser_agent.py

A thin wrapper around `flow.Executor`:

```python
class AssignmentRunner:
    def __init__(self):
        self.executor = Executor()
    
    async def run(self, query):
        return await self.executor.run(query)

# CLI usage:
# python browser_agent.py "Compare 3 laptops under 80000"
```

## Testing & Debugging

### Prerequisites
```bash
# Install dependencies
uv sync

# Install browser binaries
uv run playwright install chromium

# Start LLM gateway
cd /llm_gatewayV9
uv run python main.py
```

### Run the Assignment
```bash
python browser_agent.py "Compare 3 laptops under 80000"
```

### Check Results
```bash
_s/{session_id}/query           # Original query
_s/{session_id}/graph.jsonl     # DAG edges
_s/{session_id}/nodes/          # Node execution records
```

### Common Issues

| Problem | Solution |
|---------|----------|
| Browser only does Layer 1 (no interactions) | Customize `prompts/browser.md` to require interactive actions |
| Distiller doesn't extract correctly | Fix `prompts/distiller.md` with clear JSON format examples |
| Gateway connection failed | Ensure gateway runs at `http://localhost:8109` |
| Critic rejects output repeatedly | Adjust `prompts/critic.md` approval criteria |

## Summary

The **base code** (flow.py, skills.py, browser/) is the framework.  
The **customization** happens in prompts/ and agent_config.yaml.  
The **entry point** (browser_agent.py) is just a thin wrapper.

For the assignment: customize prompts to handle laptop comparison on Amazon.in.

