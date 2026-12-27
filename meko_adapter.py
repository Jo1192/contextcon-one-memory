"""Meko MCP adapter for the ContextCon prototype.

The agents in memory_agents.py talk to a store with put/search. This
adapter implements the same contract on top of a remote MCP endpoint
(Streamable HTTP, JSON-RPC 2.0 `tools/call`), so swapping the local
store for Meko is a constructor change, not an agent change:

    store = MekoMemory.from_env()          # after Meko signup
    hunter(store, task); executor(store, name)

Configuration comes from the environment only (never hard-code keys):
  MEKO_MCP_URL      MCP endpoint (default https://mcp.mekodata.ai/mcp,
                    verified in the Meko portal Connect page 22 Dec 2026)
  MEKO_API_KEY      user API key from Settings > API Keys (kept out of repo)
  MEKO_DATAPACK_ID  datapack that holds this project's shared memory
  MEKO_PUT_TOOL     default memory_add (verified in portal/docs 22 Dec 2026)
  MEKO_SEARCH_TOOL  default memory_search (verified 22 Dec 2026)

The transport is injectable so tests run offline with a fake MCP server.
"""
import hashlib, json, os, time, urllib.request


class MekoMemory:
    """put/search contract backed by Meko MCP tools/call."""

    def __init__(self, endpoint, api_key, datapack_id,
                 put_tool, search_tool, transport=None):
        if not endpoint or not datapack_id or not put_tool or not search_tool:
            raise ValueError("endpoint, datapack_id and tool names are required")
        self.endpoint = endpoint
        self.api_key = api_key
        self.datapack_id = datapack_id
        self.put_tool = put_tool
        self.search_tool = search_tool
        self.transport = transport or self._http_transport
        self.audit = []
        self._seq = 0

    @classmethod
    def from_env(cls, transport=None):
        return cls(
            endpoint=os.environ.get("MEKO_MCP_URL", "https://mcp.mekodata.ai/mcp"),
            api_key=os.environ.get("MEKO_API_KEY", ""),
            datapack_id=os.environ.get("MEKO_DATAPACK_ID", ""),
            put_tool=os.environ.get("MEKO_PUT_TOOL", "memory_add"),
            search_tool=os.environ.get("MEKO_SEARCH_TOOL", "memory_search"),
            transport=transport,
        )

    def _http_transport(self, payload):
        req = urllib.request.Request(
            self.endpoint,
            data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json",
                     "Accept": "application/json, text/event-stream",
                     **({"Authorization": f"Bearer {self.api_key}"}
                        if self.api_key else {})},
            method="POST")
        with urllib.request.urlopen(req, timeout=30) as resp:
            body = resp.read().decode()
        # Streamable HTTP may answer as SSE; take the last data: line.
        for line in reversed(body.splitlines()):
            if line.startswith("data:"):
                return json.loads(line[5:].strip())
        return json.loads(body)

    def _call(self, tool, arguments):
        self._seq += 1
        payload = {"jsonrpc": "2.0", "id": self._seq, "method": "tools/call",
                   "params": {"name": tool,
                              "arguments": {"datapack_id": self.datapack_id,
                                            **arguments}}}
        reply = self.transport(payload)
        if isinstance(reply, dict) and reply.get("error"):
            raise RuntimeError(f"MCP tool {tool} failed: {reply['error']}")
        return reply

    def put(self, key, value, author, tags=()):
        digest = hashlib.sha256(
            json.dumps(value, sort_keys=True).encode()).hexdigest()[:12]
        entry = {"key": key, "value": value, "author": author,
                 "tags": list(tags), "ts": time.time(), "hash": digest}
        self._call(self.put_tool,
                   {"text": json.dumps(entry), "agent_id": author,
                    "metadata": {"key": key, "author": author,
                                 "tags": list(tags), "hash": digest}})
        self.audit.append({"op": "put", "key": key, "author": author,
                           "hash": digest})
        return entry

    def search(self, query, author):
        reply = self._call(self.search_tool,
                           {"query": query, "agent_id": author, "limit": 10})
        hits = _extract_entries(reply)
        self.audit.append({"op": "search", "query": query,
                           "author": author, "hits": len(hits)})
        return hits


def _extract_entries(reply):
    """Normalize MCP tool results into entry dicts (best effort)."""
    if not isinstance(reply, dict):
        return []
    result = reply.get("result", reply)
    items = []
    if isinstance(result, dict):
        items = result.get("structuredContent", {}).get("results", []) \
            or result.get("results", [])
        if not items:
            for block in result.get("content", []):
                if isinstance(block, dict) and block.get("type") == "text":
                    try:
                        parsed = json.loads(block["text"])
                    except (ValueError, KeyError):
                        continue
                    items = parsed if isinstance(parsed, list) else [parsed]
                    break
    entries = []
    for item in items:
        if isinstance(item, dict) and "value" in item:
            entries.append(item)
        elif isinstance(item, dict):
            content = item.get("content") or item.get("text") or ""
            try:
                parsed = json.loads(content)
            except (ValueError, TypeError):
                continue
            if isinstance(parsed, dict) and "value" in parsed:
                entries.append(parsed)
    return entries
