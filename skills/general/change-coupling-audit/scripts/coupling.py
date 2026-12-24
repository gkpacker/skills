#!/usr/bin/env python3
"""Report hotspots, co-changed pairs and commit spread from Git history. Read-only."""

import argparse
from collections import Counter
from itertools import combinations
import json
from pathlib import PurePosixPath, Path
import subprocess
import sys


def commits(since, until, paths, excludes=()):
    log = subprocess.run(
        ["git", "log", "--no-merges", "--no-renames", f"--since={since}", f"--until={until}", "--format=%x00%h %s",
         "--name-only", "--", *paths, *(f":(exclude){pattern}" for pattern in excludes)],
        check=True, capture_output=True, text=True,
    ).stdout
    for block in log.split("\0")[1:]:
        header, *files = block.split("\n")
        sha, _, subject = header.partition(" ")
        yield sha, subject, sorted({name for name in files if name})


def group(name, depth):
    # A facade file (lib/app/orders.ex) belongs to its directory (lib/app/orders).
    if not depth:
        return name
    path = PurePosixPath(name)
    return "/".join((path.with_suffix("") if path.suffix in (".ex", ".exs") else path).parts[:depth])


def analyze(history, exists, depth=0, max_files=30, min_shared=5):
    changes, pairs, examples = Counter(), Counter(), {}
    churn, spread, used, skipped = Counter(), [], 0, []
    for sha, subject, files in history:
        if len(files) > max_files:
            skipped.append({"commit": sha, "files": len(files), "subject": subject})
            continue
        used += 1
        churn.update(files)
        # Deleted files no longer cost anything to change together.
        units = sorted({group(name, depth) for name in files if exists(name)})
        spread.append(len(units))
        changes.update(units)
        for pair in combinations(units, 2):
            pairs[pair] += 1
            examples.setdefault(pair, []).append(sha)
    rows = [
        {"a": a, "b": b, "shared": count, "degree": round(count / min(changes[a], changes[b]), 2),
         "commits": examples[(a, b)][:3]}
        for (a, b), count in pairs.items() if count >= min_shared
    ]
    rows.sort(key=lambda row: (-row["degree"] * row["shared"], row["a"], row["b"]))
    spread.sort()
    skipped.sort(key=lambda row: -row["files"])
    return {
        "commits": used, "skipped_bulk": len(skipped), "skipped": skipped, "churn": churn, "pairs": rows,
        "spread": {"median": spread[len(spread) // 2], "p90": spread[int(len(spread) * 0.9)]}
        if spread else {},
    }


def line_count(name):
    try:
        with open(name, "rb") as source:
            return sum(1 for _ in source)
    except OSError:
        return 0


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--since", default="6 months ago")
    cli.add_argument("--until", default="now")
    cli.add_argument("--path", action="append", help="Repeat for more than one; default is the whole repository")
    cli.add_argument("--exclude", action="append", default=[], help="Git pathspec to leave out; repeatable")
    cli.add_argument("--depth", type=int, default=0, help="Group pairs by this many path segments; 0 keeps files")
    cli.add_argument("--max-files", type=int, default=30, help="Skip larger commits as bulk changes")
    cli.add_argument("--min-shared", type=int, default=5)
    cli.add_argument("--limit", type=int, default=30)
    args = cli.parse_args(argv)
    if not Path(".git").exists():
        cli.error("run from the repository root")
    try:
        result = analyze(commits(args.since, args.until, args.path or ["."], args.exclude), lambda name: Path(name).is_file(),
                         args.depth, args.max_files, args.min_shared)
    except subprocess.CalledProcessError as error:
        cli.exit(2, error.stderr)
    churn = result.pop("churn")
    hotspots = [{"file": name, "commits": count, "lines": line_count(name)}
                for name, count in churn.items() if count >= args.min_shared]
    hotspots = [row for row in hotspots if row["lines"]]
    hotspots.sort(key=lambda row: -row["commits"] * row["lines"])
    result["pairs"] = result["pairs"][:args.limit]
    result["skipped"] = result["skipped"][:args.limit]
    result["hotspots"] = hotspots[:args.limit]
    print(json.dumps(result, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
