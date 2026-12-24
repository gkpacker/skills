"""Rank one APM window of normalized operation aggregates from stdin."""

import json
import math
import re
import sys


METRICS = ("total_ms", "count", "over_1s", "p95_ms")
FIELDS = {"operation", *METRICS}


def nonnegative_number(value):
    return type(value) in (float, int) and math.isfinite(value) and value >= 0


def rank(rows):
    if not isinstance(rows, list) or not rows:
        raise ValueError("expected a non-empty array")

    operations = {}
    for row in rows:
        if not isinstance(row, dict) or row.keys() != FIELDS:
            raise ValueError("unexpected fields")
        label = row["operation"]
        if not isinstance(label, str) or not re.fullmatch(r"op[1-9][0-9]{0,5}", label):
            raise ValueError("expected an opaque label")
        if label in operations:
            raise ValueError("duplicate operation")

        count, slow = row["count"], row["over_1s"]
        if type(count) is not int or count <= 0 or type(slow) is not int or not 0 <= slow <= count:
            raise ValueError("invalid counts")
        if not all(nonnegative_number(row[m]) for m in ("total_ms", "p95_ms")):
            raise ValueError("invalid duration")
        if slow and row["total_ms"] <= 1000 * slow:
            raise ValueError("inconsistent units or counts")

        operations[label] = {
            **{metric: row[metric] for metric in METRICS},
            "mean_ms": round(row["total_ms"] / count, 3),
            "over_1s_percent": round(100 * slow / count, 4),
        }

    rankings = {
        metric: sorted(operations, key=lambda label: (-operations[label][metric], int(label[2:])))
        for metric in METRICS
    }
    return {"operations": operations, "rankings": rankings}


def main():
    try:
        result = rank(json.load(sys.stdin))
    except (ValueError, OverflowError, RecursionError):
        # Never echo untrusted labels, fields, or raw input in diagnostics.
        print("Invalid aggregate input. Check labels, fields, counts and millisecond units.", file=sys.stderr)
        return 2
    json.dump(result, sys.stdout, indent=2, allow_nan=False)
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
