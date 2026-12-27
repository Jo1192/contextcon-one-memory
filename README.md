# One Memory, Every Agent — ContextCon prototype

ContextCon: Remember Everything (YugabyteDB / HackerEarth), theme 01
Coding agents + 07 Auditability. A hunter agent screens a task once and
writes the lesson (verdict + reason + hash) into one shared datapack;
an executor agent retrieves only that lesson instead of re-reading the
full context, with a full audit trail of every put/search.

Production context layer: Meko (single MCP endpoint, one datapack per
project) — `Memory.put/search` mirrors that contract for offline demo;
`meko_adapter.MekoMemory` implements the same contract over MCP
`tools/call` (config via `MEKO_*` env vars, tool names confirmed in
the portal after signup), so swapping stores keeps agents as-is.

Run: `python3 memory_agents.py` · Tests: `tests/` (8 tests, offline;
adapter tested against a fake MCP transport)
Submission draft: `SUBMISSION.md` · Video script: `VIDEO_SCRIPT.md`
Measured demo: retrieving a 5,460-char lesson vs 78,000-char full
context = 93.0% fewer chars sent (illustrative, same method as brief).

## Setup
Python 3.10+, no dependencies for the offline demo.

    python3 demo.py            # offline store, writes audit_trace.json
    python3 memory_agents.py   # hunter/executor walkthrough

### Live Meko datapack
1. Create a free Meko account and a datapack; generate an API key in
   Settings > API Keys (never commit it).
2. Copy `.env.example` to `.env`, fill `MEKO_API_KEY` and
   `MEKO_DATAPACK_ID`, export the variables, then run the same
   hunter/executor against `meko_adapter.MekoMemory.from_env()`.
   Endpoint `https://mcp.mekodata.ai/mcp`, tools
   `memory_add` / `memory_search`.

## Layout
- `memory_agents.py` — hunter/executor + offline `Memory` store
- `meko_adapter.py` — same put/search contract over Meko MCP
- `demo.py` — three-task demo + audit trace + token-saving measure
- `tests/` — 8 offline tests (adapter vs fake MCP transport)
- `SUBMISSION.md`, `VIDEO_SCRIPT.md` — hackathon submission + video
