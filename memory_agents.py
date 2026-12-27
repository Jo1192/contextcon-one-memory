"""ContextCon prototype: two agents sharing one governed memory.

Theme 01 (coding agents) / 07 (auditability): a hunter agent records
screening lessons; an executor agent reuses them instead of re-reading
the full context. Meko is the intended context layer in production
(single MCP endpoint, one datapack per project); this local store
mirrors that contract (put/search with provenance) so the demo runs
offline and can be swapped for the Meko MCP client after signup.
"""
from dataclasses import dataclass, field
import hashlib, json, time

@dataclass
class Memory:
    datapack: dict = field(default_factory=dict)
    audit: list = field(default_factory=list)

    def put(self, key, value, author, tags=()):
        entry = {"key": key, "value": value, "author": author,
                 "tags": list(tags), "ts": time.time(),
                 "hash": hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()[:12]}
        self.datapack[key] = entry
        self.audit.append({"op": "put", "key": key, "author": author, "hash": entry["hash"]})
        return entry

    def search(self, query, author):
        q = query.lower()
        hits = [e for e in self.datapack.values()
                if q in e["key"].lower() or q in json.dumps(e["value"]).lower()
                or any(q in t.lower() for t in e["tags"])]
        self.audit.append({"op": "search", "query": query, "author": author, "hits": len(hits)})
        return hits

def hunter(mem, task):
    """Screen a task once, store the lesson for every other agent."""
    verdict = "skip" if task.get("fee") or task.get("kyc") else "work"
    mem.put(f"screen:{task['name']}", {"verdict": verdict, "reason": task.get("reason", "")},
            author="hunter", tags=["screening", verdict])
    return verdict

def executor(mem, name):
    """Reuse the hunter's lesson; never re-screen from scratch."""
    hits = mem.search(name, author="executor")
    if not hits:
        return {"action": "screen-first", "name": name}
    v = hits[0]["value"]["verdict"]
    return {"action": v, "name": name, "learned_from": hits[0]["author"], "hash": hits[0]["hash"]}

def token_saving(full_context_chars, retrieved_chars):
    if full_context_chars <= 0:
        return 0.0
    return round(100 * (1 - retrieved_chars / full_context_chars), 1)

if __name__ == "__main__":
    mem = Memory()
    for t in [{"name": "paid-contest", "fee": 5, "reason": "entry fee"},
              {"name": "free-hackathon", "reason": "free, judged"},
              {"name": "kyc-giveaway", "kyc": True, "reason": "KYC gate"}]:
        print("hunter:", t["name"], "->", hunter(mem, t))
    for n in ["paid-contest", "free-hackathon", "kyc-giveaway", "unknown"]:
        print("executor:", executor(mem, n))
    print("audit entries:", len(mem.audit))
    print("token saving %:", token_saving(78000, 5460))
