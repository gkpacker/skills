"""Lists every agent-facing text file with its size and how it reaches an agent.

Usage: python3 -I inventory.py <out.json>   (run from the repository root)
"""
import json, os, re, sys

def mode(path, text):
    if path == "CLAUDE.md": return "always"
    if path == "AGENTS.md": return "always-codex"
    if path.startswith(".claude/rules/"):
        return "scoped" if re.search(r"^paths:", text[:600], re.M) else "always"
    if path.endswith("SKILL.md"): return "skill-body(on-invoke); description always"
    if path.startswith((".claude/skills/", ".agents/skills/")): return "skill-reference(on-demand)"
    if path.startswith(".claude/commands/"): return "command(on-invoke)"
    if path.startswith(".claude/agents/"): return "subagent-prompt"
    if path.startswith(".claude/agent-memory/"): return "subagent-memory"
    return "doc(on-demand)"

files = [p for p in ("CLAUDE.md", "AGENTS.md") if os.path.exists(p)]
for root in (".claude", ".agents", "docs", "plans", "design"):
    for dirpath, _dirs, names in os.walk(root):
        files += [os.path.join(dirpath, n) for n in names if n.endswith((".md", ".mdc"))]
rows = []
for path in sorted(set(files)):
    text = open(path, encoding="utf-8", errors="replace").read()
    rows.append({"path": path, "bytes": len(text.encode()), "mode": mode(path, text)})
os.makedirs(os.path.dirname(os.path.abspath(sys.argv[1])), exist_ok=True)
json.dump(rows, open(sys.argv[1], "w"), indent=1)
totals = {}
for r in rows:
    n, b = totals.get(r["mode"], (0, 0)); totals[r["mode"]] = (n + 1, b + r["bytes"])
for m, (n, b) in sorted(totals.items(), key=lambda kv: -kv[1][1]):
    print(f"{m:45} {n:4} files {b:9} bytes")
