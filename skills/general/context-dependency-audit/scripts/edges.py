"""Summarize recorded dependency edges and private accesses without a build."""

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path


def components(edges):
    graph = defaultdict(set)
    for source, target in edges:
        graph[source].add(target)
        graph.setdefault(target, set())

    def reachable(node):
        seen, pending = {node}, [node]
        while pending:
            children = graph[pending.pop()] - seen
            seen.update(children)
            pending.extend(children)
        return seen

    closure = {node: reachable(node) for node in sorted(graph)}
    return sorted({tuple(sorted(peer for peer in peers if node in closure[peer]))
                   for node, peers in closure.items()})


def report(data, roots):
    edges = {tuple(edge.split(" -> ")) for edge in data["dependencies"]}
    pairs = sorted((a, b) for a, b in edges if a < b and (b, a) in edges)
    edge_label = "edge" if len(edges) == 1 else "edges"
    pair_label = "pair" if len(pairs) == 1 else "pairs"
    print(f"{len(edges)} directed {edge_label}, {len(pairs)} reciprocal {pair_label}")
    for group in components(edges):
        if len(group) > 2 and (not roots or set(group).intersection(roots)):
            print("Mutually reachable:", *group)
    for a, b in pairs:
        if not roots or a in roots or b in roots:
            print(a, "<->", b)
    counts = Counter()
    for entry in data.get("references", []):
        _, caller, _, target, _ = entry["reference"].split(" | ")
        if not roots or any(caller == root or caller.startswith(root + ".") for root in roots):
            counts[target] += entry["count"]
    print(f"{sum(counts.values())} recorded references from selected callers")
    for target, count in counts.most_common():
        print(count, target)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path, help="JSON file with dependencies and references")
    parser.add_argument("roots", nargs="*", help="Exact owner names, e.g. MyApp.Billing")
    args = parser.parse_args()
    report(json.loads(args.inventory.read_text()), args.roots)
