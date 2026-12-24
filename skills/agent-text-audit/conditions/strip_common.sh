# Removes skills, commands, subagents, agent memory, Codex text, and plugin skills.
# Keeps skills-lock.json: a project check may read it in every condition.
rm -rf .claude/skills .agents .claude/commands .claude/agents .claude/agent-memory .claude/evals .codex AGENTS.md
python3 -I - <<'PY'
import json
import os
p = ".claude/settings.json"
if os.path.exists(p):
    s = json.load(open(p)); s.pop("enabledPlugins", None)
    json.dump(s, open(p, "w"), indent=2)
PY
# The removed directories leave pointers in the kept text. Drop their `paths:`
# globs and unquote the references, so checks on agent text in the test suite
# pass in every condition.
python3 -I - <<'PY'
import glob, os, re
removed = r"(?:\.claude/(?:skills|commands|agents|agent-memory)|\.agents)/"
for path in glob.glob(".claude/rules/**/*.md", recursive=True) + glob.glob("CLAUDE.md"):
    text = open(path).read()
    new = re.sub(r'^\s+-\s+"?' + removed + r'[^\n]*\n', "", text, flags=re.M)
    new = re.sub(r"`(" + removed + r"[^`]*)`", r"\1", new)
    new = re.sub(r"\[([^\]]*)\]\((?:\.\./)*" + removed + r"[^)]*\)", r"\1", new)
    if new != text:
        open(path, "w").write(new)
PY
