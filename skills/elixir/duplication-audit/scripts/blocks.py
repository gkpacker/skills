"""Rank pairs of files by shared Elixir or HEEx lines, with source anchors."""

import argparse
from pathlib import Path


def lines(path):
    doc = False
    for number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if doc:
            doc = line != '"""'
        elif line.startswith(("@doc ", "@moduledoc ", "@typedoc ")):
            doc = line.endswith('"""')
        elif line and not line.startswith(("#", "alias ", "import ", "use ")):
            yield number, line


def matches(paths, size):
    """Join consecutive matching windows against their first occurrence."""
    seen = {}
    runs = []
    for path in sorted(set(paths)):
        rows = list(lines(path))
        previous = {}
        for i in range(len(rows) - size + 1):
            window = tuple(text for _, text in rows[i:i + size])
            origin, start, number = seen.setdefault(window, (path, i, rows[i][0]))
            if origin == path:
                continue
            key = origin, start - i
            end, index = previous.get(key, (-2, None))
            if end == i - 1:
                count, left, right = runs[index]
                runs[index] = count + 1, left, right
            else:
                index = len(runs)
                runs.append((size, f"{origin}:{number}", f"{path}:{rows[i][0]}"))
            previous[key] = i, index
    return sorted(runs, key=lambda run: (-run[0], run[1], run[2]))


def sources(path):
    if path.is_file():
        yield path
    elif path.is_dir():
        for file in path.rglob("*"):
            if file.suffix in {".ex", ".exs", ".heex"} and file.is_file():
                yield file
    else:
        raise FileNotFoundError(path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", type=Path, nargs="+")
    parser.add_argument("--lines", type=int, default=10)
    parser.add_argument("--limit", type=int, default=30)
    args = parser.parse_args()
    if args.lines < 2 or args.limit < 1:
        parser.error("--lines must be >= 2 and --limit must be positive")
    files = (file for path in args.paths for file in sources(path))
    for match in matches(files, args.lines)[:args.limit]:
        print(*match, sep="\t")
