# Validation

## Local status

- Added missing runtime support files: `persistence.py`, `sandbox.py`, `mcp_runner.py`
- Fixed gateway export so `skills.py` uses the real `LLM` client
- Added replay-report generation through `replay.py`
- Customized assignment prompts for planner, distiller, formatter, critic, and browser traceability
- Added shared-code unit coverage for critic auto-insertion and recovery behavior
- Pulled in the remaining shared runtime files: `mcp_server.py`, `vector_index.py`, `action.py`, `agent7_s7_carryover.py`, shared sandbox papers, and sample state assets
- Refreshed `.venv` onto Python `3.12` so the shared S8/S9 dependency stack installs cleanly on this machine

## Test results

Executed on June 7, 2026 in this workspace:

```bash
.\.venv\Scripts\python.exe -m pytest tests -q
```

Result:

- `31 passed in 2.24s`

Additional import validation after restoring the shared runtime:

```bash
.\.venv\Scripts\python.exe -c "import memory, vector_index, mcp_server; print('shared-imports-ok')"
```

Result:

- `shared-imports-ok`

## Remaining differences from `S9SharedCode`

- This repo still keeps assignment-specific prompt customizations and docs on top of the shared base
- `gateway.py` from the shared code is intentionally not copied because this workspace already uses the `gateway/` package structure
- shared generated logs are not mirrored verbatim; fresh local runs now generate session logs under `_s/`
