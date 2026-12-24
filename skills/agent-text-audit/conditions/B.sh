#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
# Read the skill and command names before the strip removes them.
names="$( { ls -1 .claude/skills .agents/skills .claude/commands 2>/dev/null || true; } | sed -e '/:$/d' -e '/^$/d' -e 's/\.md$//' | sort -u)"
source "$here/strip_common.sh"
# Domain-only root: drop each sentence that routes to a skill that no longer exists.
NAMES="$names" python3 -I - <<'PY'
import os, re
names = "|".join(map(re.escape, os.environ["NAMES"].split()))
if names and os.path.exists("CLAUDE.md"):
    route = re.compile(rf"`[$/](?:{names})`")
    out = []
    for line in open("CLAUDE.md").read().split("\n"):
        kept = [s for s in re.split(r"(?<=\.) +", line) if not route.search(s)]
        if kept or not line:
            out.append(" ".join(kept))
    open("CLAUDE.md", "w").write("\n".join(out))
PY
