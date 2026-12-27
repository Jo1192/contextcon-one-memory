"""Demo runner: Meko MCP when MEKO_* env is set, offline store otherwise.

    python3 demo.py            # offline unless MEKO_MCP_URL etc. are set
    MEKO_MCP_URL=... MEKO_API_KEY=... MEKO_DATAPACK_ID=... \
    MEKO_PUT_TOOL=... MEKO_SEARCH_TOOL=... python3 demo.py

Writes audit_trace.json (every put/search: op, key/query, author, hash)
so the demo video can show the trace answering "why did it skip?".
Never prints the API key.
"""
import json, os

from memory_agents import Memory, hunter, executor, token_saving

TASKS = [{"name": "paid-contest", "fee": 5, "reason": "entry fee"},
         {"name": "free-hackathon", "reason": "free, judged"},
         {"name": "kyc-giveaway", "kyc": True, "reason": "KYC gate"}]


def pick_store():
    if os.environ.get("MEKO_MCP_URL") and os.environ.get("MEKO_DATAPACK_ID"):
        from meko_adapter import MekoMemory
        return MekoMemory.from_env(), "meko-mcp"
    return Memory(), "offline"


def main():
    store, mode = pick_store()
    print("store:", mode)
    for t in TASKS:
        print("hunter:", t["name"], "->", hunter(store, t))
    results = [executor(store, t["name"]) for t in TASKS]
    results.append(executor(store, "unknown"))
    for r in results:
        print("executor:", r)
    print("audit entries:", len(store.audit))
    print("token saving %:", token_saving(78000, 5460))
    with open("audit_trace.json", "w") as f:
        json.dump({"store": mode, "results": results,
                   "audit": store.audit}, f, indent=2)
    print("wrote audit_trace.json")


if __name__ == "__main__":
    main()
