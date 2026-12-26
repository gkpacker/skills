"""Find the skills, rules and checks that mention a subject. Reads only.

python3 -I find_guidance.py REPO IDEA [IDEA ...] [--library DIR] [--limit 10]

IDEA is a case-insensitive regular expression with the synonyms of one idea,
such as 'transaction|rollback'. It prints the best --limit files of each kind,
one per skill, and a third of that for the user and the plugins. An idea that
few files match is worth more, and it counts twice in the path, description or
headings.

It searches the project, the user's folders, the enabled plugins and each
library. It enters hidden folders, which a plain `rg` skips.
"""
import argparse
import json
import math
import os
import re
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

AGENT_DIRS = (".agents", ".claude", ".codex", ".cursor", ".github")
USER_DIRS = (".agents/skills", ".claude/skills", ".claude/rules", ".claude/commands", ".claude/agents", ".codex/skills", ".codex/prompts")
KINDS = (
    ("rule", r"(^|/)rules/.*\.mdc?$|(^|/)\.cursorrules$|(^|/)copilot-instructions\.md$|(^|/)\.github/instructions/"),
    ("command", r"(^|/)(commands|prompts)/.*\.md$"),
    ("agent", r"(^|/)agents/.*\.md$"),
    ("instructions", r"(^|/)(CLAUDE|AGENTS|GEMINI)\.md$"),
    ("check", r"(^|/)(\.credo\.exs|\.check\.exs|\.?eslint[^/]*|biome\.jsonc?|\.rubocop\.yml|ruff\.toml|\.golangci\.ya?ml|\.pre-commit-config\.yaml|lefthook\.yml)$"
              r"|(^|/)\.github/workflows/|(^|/)\.(husky|githooks)/|(^|/)\.claude/(hooks/|settings\.json$)|(^|/)tests?/.*(architecture|convention|guard|lint)"
              r"|(^|/)(bin|scripts)/[^/]*(audit|check|guard|lint|verify)[^/]*$|(^|/)lib/mix/tasks/.*(audit|check|lint)"),
)


def walk(root, seen):
    """Every file under root, through symlinks too. A folder is read once."""
    for folder, dirs, names in os.walk(root, followlinks=True):
        real = os.path.realpath(folder)
        if real in seen:
            dirs[:] = []
            continue
        seen.add(real)
        dirs[:] = sorted(name for name in dirs if name not in (".git", "node_modules", "worktrees"))
        yield from (Path(folder, name) for name in sorted(names))


def tracked(repo):
    run = subprocess.run(["git", "-C", str(repo), "ls-files", "-z", "--cached", "--others", "--exclude-standard"], capture_output=True, text=True)
    return [repo / name for name in run.stdout.split("\0") if name]


def enabled_plugins(repo):
    def read(path):
        return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}

    enabled = {}
    for settings in (Path.home() / ".claude/settings.json", repo / ".claude/settings.json", repo / ".claude/settings.local.json"):
        enabled.update(read(settings).get("enabledPlugins", {}))
    installed = read(Path.home() / ".claude/plugins/installed_plugins.json").get("plugins", {})
    return [Path(installed[name][-1]["installPath"]) for name, on in enabled.items() if on and installed.get(name)]


@lru_cache(maxsize=None)
def skill_folder(folder, root):
    """The skill that owns a folder, or None."""
    if (folder / "SKILL.md").is_file():
        return folder
    return None if folder in (root, folder.parent) else skill_folder(folder.parent, root)


def describe(path, root):
    """(kind, name) of an agent-facing file, or None. A copy of a skill has the same name."""
    skill = skill_folder(path.parent, root)
    if skill:
        inner = path.relative_to(skill).as_posix()
        return ("skill", skill.name + ("" if inner == "SKILL.md" else f" > {inner}")) if path.suffix == ".md" else None
    name = path.relative_to(root).as_posix()
    return next(((kind, name) for kind, pattern in KINDS if re.search(pattern, name)), None)


def load(root, paths):
    """One row per file. Copies with the same name share the first row."""
    rows = {}
    for path in dict.fromkeys(paths):
        found = describe(path, root)
        if not found or not path.is_file():
            continue
        if found in rows:
            rows[found]["copies"] += 1
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        front = re.match(r"---\n(.*?)\n---\n", text, re.S)
        about = re.search(r"^description:[ \t]*[>|]?-?\s*(.+)$", front[1], re.M) if front else None
        headings = re.findall(r"^#+ (.+)$", text, re.M) if path.suffix in (".md", ".mdc") else [text[:400]]
        title = about[1].strip("\"' ") if about else (headings or [""])[0]
        where = path.relative_to(root).as_posix()
        head = "\n".join([where, about[1] if about else "", *headings])
        scope = re.search(r"^(?:paths|globs):(.*(?:\n[ \t]*-.*)*)", front[1], re.M) if front else None
        rows[found] = {
            "kind": found[0], "name": found[1], "where": where, "title": " ".join(title.split()), "head": head, "text": text, "copies": 0,
            "scope": ", ".join(re.findall(r"[^\s\"',\[\]]*[/*.][^\s\"',\[\]]*", scope[1])) if scope else "",
        }
    return list(rows.values())


def owner(row):
    return row["name"].split(" > ")[0]


def rank(rows, ideas):
    """(ideas in the file, ideas in its head, row) for each match, best first and one per skill."""
    counts = [[len(idea.findall(row["head"] + "\n" + row["text"])) for idea in ideas] for row in rows]
    worth = [math.log(1 + len(rows) / max(1, sum(bool(found[i]) for found in counts))) for i in range(len(ideas))]
    ranked = {}
    for row, found in zip(rows, counts):
        if not any(found):
            continue
        head = [bool(idea.search(row["head"])) for idea in ideas]
        score = sum(value * ((count > 0) + here) for value, count, here in zip(worth, found, head))
        density = sum(value * count for value, count in zip(worth, found)) / max(len(row["text"]), 2000)
        entry = (score, density, sum(map(bool, found)), sum(head), row)
        if owner(row) not in ranked or entry[:2] > ranked[owner(row)][:2]:
            ranked[owner(row)] = entry
    return [entry[2:] for entry in sorted(ranked.values(), key=lambda entry: entry[:2], reverse=True)]


def sources(repo, libraries):
    seen, home = set(), Path.home()
    yield "project", load(repo, tracked(repo) + [path for name in AGENT_DIRS for path in walk(repo / name, seen)])
    own = [home / ".claude/CLAUDE.md", home / ".codex/AGENTS.md"]
    yield "user", load(home, own + [path for name in USER_DIRS for path in walk(home / name, seen)])
    yield "plugins", [row for root in enabled_plugins(repo) for row in load(root, walk(root, seen))]
    for library in libraries:
        yield f"library {library.name}", load(library, walk(library, set()))


def show(rows, ideas, limit, note):
    """Print the best matches of each kind, and the kinds that have none."""
    for kind in ("rule", "skill", "command", "agent", "instructions", "check"):
        group = [row for row in rows if row["kind"] == kind]
        ranked = rank(group, ideas)
        if group:
            print(f"{kind}: {len(ranked)} of {len({owner(row) for row in group})} match")
        for whole, head, row in ranked[:limit]:
            print(f"  {whole}/{len(ideas)} ideas, {head} in title  {row['where']}{note(row)}\n      {row['title'][:180]}")
            if row["scope"]:
                print(f"      paths: {row['scope'][:240]}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("repo", type=Path)
    parser.add_argument("ideas", nargs="+")
    parser.add_argument("--library", type=Path, action="append", default=[])
    parser.add_argument("--limit", type=int, default=10)
    args = parser.parse_args()
    for folder in [args.repo, *args.library]:
        if not folder.is_dir():
            sys.exit(f"{folder} is not a directory")
    ideas = [re.compile(idea, re.I) for idea in args.ideas]
    installed, rules, searched = {}, {}, []

    def compare(row):
        """Where the machine has this library file, by skill name or by the name of a rule."""
        copy, skill, rule = installed.get(row["name"]), installed.get(owner(row)), rules.get(Path(row["where"]).stem)
        if copy:
            return f" [{'same' if copy['text'] == row['text'] else 'other'} text in {copy['where']}]"
        if skill:
            return f" [installed without this file: {skill['where']}]"
        return " [not installed]" + (f" [same name as {rule}]" if rule else "")

    for source, rows in sources(args.repo.resolve(), [library.resolve() for library in args.library]):
        searched.append(f"{source} {len(rows)}")
        if source.startswith("library"):
            print(f"\n## {source}: {len(rows)} files")
            show(rows, ideas, args.limit, compare)
            continue
        new = [row for row in rows if row["name"] not in installed]
        repeated = f", {len(rows) - len(new)} left out because a source above has them" if len(new) < len(rows) else ""
        print(f"\n## {source}: {len(rows)} files{repeated}")
        limit = args.limit if source == "project" else math.ceil(args.limit / 3)
        show(new, ideas, limit, lambda row: f" (+{row['copies']} copies)" if row["copies"] else "")
        installed.update((row["name"], row) for row in new)
        rules.update((Path(row["where"]).stem, row["where"]) for row in new if row["kind"] == "rule")
    print("\nfiles searched: " + ", ".join(searched))


if __name__ == "__main__":
    main()
