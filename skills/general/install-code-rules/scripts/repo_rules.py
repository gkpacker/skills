"""Profile a repository and check path-scoped agent rules. Writes nothing.

python3 -I repo_rules.py scan  REPO
python3 -I repo_rules.py check REPO RULE.md [RULE.md ...] [--max-share 35]
python3 -I repo_rules.py match REPO FILE [FILE ...]

check exits with 1 when a rule has no paths, a dead glob, a broken path
reference, or a scope that covers more than --max-share percent of the code.
"""
import argparse
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

CODE = set("c cc cpp cs css dart eex ex exs go heex html java js jsx kt kts leex mjs php py rb rs scala scss sh sql svelte swift tf ts tsx vue".split())
SKIP = re.compile(r"(^|/)(node_modules|\.next|\.expo|vendor|deps|dist|build|_build|Pods|__generated__|generated)/|\.min\.|\.lock$")
MANIFESTS = re.compile(r"(^|/)(package\.json|mix\.exs|pyproject\.toml|requirements.*\.txt|Gemfile|go\.mod|Cargo\.toml|build\.gradle(\.kts)?|Podfile|pubspec\.yaml|composer\.json|tsconfig.*\.json|app\.json|app\.config\.\w+|Dockerfile|fly.*\.toml|wrangler\.\w+)$")
CHECKS = re.compile(r"(^|/)(\.eslintrc[^/]*|eslint\.config\.\w+|biome\.jsonc?|\.prettierrc[^/]*|\.credo\.exs|\.rubocop\.yml|ruff\.toml|\.swiftlint\.yml|\.golangci\.ya?ml|\.pre-commit-config\.yaml|lefthook\.yml)$|^\.github/workflows/|^\.husky/")
AGENT = re.compile(r"(^|/)(CLAUDE|AGENTS|GEMINI)\.md$|^\.claude/(rules|skills/[^/]+/SKILL|agents)|^\.agents/skills/[^/]+/SKILL|^\.cursor/rules/|^\.cursorrules$|^\.github/copilot-instructions")


def tracked(repo):
    run = subprocess.run(["git", "-C", str(repo), "ls-files", "-z", "--cached", "--others", "--exclude-standard"], capture_output=True, text=True)
    if run.returncode:
        sys.exit(f"{repo} is not a git repository")
    return sorted(path for path in run.stdout.split("\0") if path and (repo / path).is_file())


def code_files(files):
    return [path for path in files if path.rsplit(".", 1)[-1] in CODE and not SKIP.search(path)]


def glob_regex(glob):
    out, i = "", 0
    while i < len(glob):
        if glob.startswith("**/", i):
            out, i = out + "(?:.*/)?", i + 3
        elif glob.startswith("**", i):
            out, i = out + ".*", i + 2
        elif glob[i] == "*":
            out, i = out + "[^/]*", i + 1
        elif glob[i] == "?":
            out, i = out + "[^/]", i + 1
        elif glob[i] == "{" and "}" in glob[i:]:
            end = glob.index("}", i)
            parts = glob[i + 1:end].split(",")
            out, i = out + "(?:" + "|".join(glob_regex(part) for part in parts) + ")", end + 1
        else:
            out, i = out + re.escape(glob[i]), i + 1
    return out


def rule_globs(text):
    front = re.match(r"---\n(.*?)\n---", text, re.S)
    if not front:
        return []
    block = re.search(r"^(?:paths|globs):[ \t]*(.*(?:\n[ \t]+-.*)*)", front[1], re.M)
    if not block:
        return []
    listed = re.findall(r"^[ \t]+-[ \t]+(.+?)[ \t]*$", block[1], re.M)
    if not listed:
        # A comma inside braces belongs to the glob.
        listed = re.split(r",(?![^{]*\})", block[1].strip().strip("[]"))
    return [glob.strip().strip("\"'") for glob in listed if glob.strip().strip("\"'")]


def matches(files, globs):
    tests = [re.compile(glob_regex(glob) + r"\Z") for glob in globs]
    return [path for path in files if any(test.match(path) for test in tests)]


def scan(repo, _args):
    files = tracked(repo)
    code = code_files(files)
    print(f"# {repo.resolve().name}: {len(files)} files, {len(code)} code files")
    print("\n## Code by extension")
    for ext, count in Counter(path.rsplit(".", 1)[-1] for path in code).most_common(12):
        print(f"{count:6} .{ext}")
    print("\n## Code by directory (candidates for paths)")
    by_dir = Counter()
    for path in code:
        parts = path.split("/")[:-1]
        for depth in range(1, min(len(parts), 3) + 1):
            by_dir["/".join(parts[:depth])] += 1
    floor = max(3, len(code) // 100)
    for name, count in sorted(by_dir.items()):
        if count >= floor:
            print(f"{count:6} {100 * count // len(code):3}%  {name}/**")
    for title, pattern in (("Manifests (read for the stack)", MANIFESTS), ("Checks that may already own a rule", CHECKS), ("Agent instructions that exist", AGENT)):
        found = [path for path in files if pattern.search(path) and not SKIP.search(path)]
        print(f"\n## {title}: {len(found)}")
        print("\n".join(found[:60]) + (f"\n... {len(found) - 60} more" if len(found) > 60 else ""))


def check(repo, args):
    files = tracked(repo)
    code = code_files(files)
    failed = False
    for name in args.items:
        rule = repo / name
        if not rule.is_file():
            sys.exit(f"{name} does not exist in {repo}")
        text = rule.read_text()
        globs = rule_globs(text)
        errors, notes = [], []
        if not globs:
            errors.append("no paths: it would load in every session")
        for glob in globs:
            if re.search(r"[\[\]()!]", glob):
                errors.append(f"special character in glob: {glob}; use * for a folder such as (tabs) or [id]")
            elif not matches(files, [glob]):
                errors.append(f"dead glob: {glob}")
        hit = len(matches(code, globs))
        share = 100 * hit / len(code) if code and globs else 0
        if share > args.max_share:
            errors.append(f"too broad: {share:.0f}% of the code; narrow or split it")
        body = re.sub(r"```.*?```", "", text, flags=re.S)
        for ref in sorted(set(re.findall(r"`([^`\s]+)`", body))):
            if re.search(r"[*{}<>$]|://", ref) or ref.startswith(("@", "/", "~")):
                continue
            if "/" in ref and re.search(r"\.\w{1,5}$", ref) and not re.search(r"/\d+$", ref):
                if not (repo / ref).exists() and not (rule.parent / ref).exists():
                    errors.append(f"broken path: {ref}")
            elif re.fullmatch(r"[A-Za-z_][\w.]*(?:/\d+)?(?:\(\))?", ref) and re.search(r"[a-z][A-Z]|\.|_|[A-Z][a-z]", ref):
                symbol = re.sub(r"(/\d+|\(\))$", "", ref).split(".")[-1]
                grep = subprocess.run(["git", "-C", str(repo), "grep", "-qwF", "-e", symbol, "--", ".", ":!*.md"], capture_output=True)
                if grep.returncode:
                    notes.append(f"name not found in the code: {ref}")
        lines = text.count("\n")
        if lines > 80:
            notes.append(f"{lines} lines; move detail to a file the rule links")
        print(f"{'FAIL' if errors else 'ok  '} {name}: {hit} code files, {share:.0f}%")
        for message in errors + [f"note: {note}" for note in notes]:
            print(f"     {message}")
        failed |= bool(errors)
    sys.exit(1 if failed else 0)


def match(repo, args):
    rules = [path for path in tracked(repo) if re.match(r"\.claude/rules/.*\.md$", path)]
    scoped = {path: rule_globs((repo / path).read_text()) for path in rules}
    always = [path for path, globs in scoped.items() if not globs]
    print(f"always on: {len(always)}" + "".join(f"\n  {path}" for path in always))
    for name in args.items:
        hits = [path for path, globs in scoped.items() if globs and matches([name], globs)]
        print(f"{name}: {len(hits)}" + "".join(f"\n  {path}" for path in hits))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["scan", "check", "match"])
    parser.add_argument("repo", type=Path)
    parser.add_argument("items", nargs="*")
    parser.add_argument("--max-share", type=float, default=35)
    args = parser.parse_args()
    if args.command != "scan" and not args.items:
        parser.error(f"{args.command} needs at least one file")
    {"scan": scan, "check": check, "match": match}[args.command](args.repo, args)


main()
