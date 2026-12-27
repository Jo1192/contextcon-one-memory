# Submission draft — ContextCon: Remember Everything

**Project:** One Memory, Every Agent
**Theme:** 01 Coding agents + 07 Auditability (Show Your Work)

## Problem
Multi-agent teams re-read the same context and re-make the same
decisions. Every agent screens the same task from scratch, burning
tokens and producing inconsistent verdicts with no trace of why.

## Solution
A hunter agent screens a task once and writes the lesson (verdict +
reason + content hash + author) into one shared Meko datapack. An
executor agent retrieves only that lesson through the same MCP
endpoint instead of re-reading the full context. Every put/search is
recorded in an audit trail, so "why did the agent do that?" is
answered from the trace: who learned it, when, and which hash was
reused.

## How Meko is used
- One datapack per project = the governed shared memory.
- Agents connect through the single MCP endpoint (`tools/call`);
  `meko_adapter.MekoMemory` implements the same put/search contract
  as the offline store, so agents do not change when the store swaps.
- Memories carry provenance (author, tags, timestamp, SHA-256 hash);
  decision traces come from the audit log of every put/search.

## Measured demo (offline store, same method as brief)
Retrieving a 5,460-char lesson instead of a 78,000-char full context
= 93.0% fewer chars sent. Re-measure against the live datapack
before submitting and replace these numbers with the live ones.

## Run
    python3 memory_agents.py
    python3 -m pytest tests -q   # or run the test functions directly

## Still to do before submit
- [x] Meko account FREE + datapack meko_default_datapack live; MCP endpoint https://mcp.mekodata.ai/mcp, tools memory_add/memory_search confirmed in portal 22 Dec 2026
- [ ] Generate Meko API key (Settings > API Keys, 0/10 active 22 Dec) + run hunter/executor against the live datapack, capture trace
- [ ] Public GitHub repo (Jo1192) with this README + setup steps
- [x] Demo video draft 2:45 (165s, demo-video.mp4, captioned slides, no narration; script VIDEO_SCRIPT.md) — still to upload + paste link
- [x] Presentation rendered 8 slides PDF (presentation.pdf, 26 Dec 2026) — still to upload at submit; demo link if deployed
- [x] Live check 26 Dec 2026: deadline banner Jan 17, 2027 11:59 PM PT; Meko portal login OK, datapack live, API keys 0/10 (generate button ready); HackerEarth session not logged in in cloud browser, registration status unverified — user login needed
- [ ] Submit on HackerEarth before the deadline shown live there
