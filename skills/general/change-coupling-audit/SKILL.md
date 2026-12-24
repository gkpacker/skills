---
name: change-coupling-audit
description: Use Git history to find files that change together without a declared dependency, hotspots of churn and size, changes that touch too many modules, and decisions that are expensive to reverse. Use for orthogonality, shotgun surgery, technical debt priorities or reversibility reviews.
---

# Change Coupling Audit

Read AGENTS.md, CLAUDE.md and the applicable rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

The source shows declared dependencies. History shows the real ones: what a person had to change together.

## Measure

Run from the repository root; `<skill-dir>` is this skill's directory. It reads Git only.

```sh
python3 -B <skill-dir>/scripts/coupling.py --since '6 months ago' --path <source dir>
python3 -B <skill-dir>/scripts/coupling.py --since '6 months ago' --path <source dir> --depth 3
python3 -B <skill-dir>/scripts/coupling.py --path <source dir> --path <test dir> --exclude '<generated files>'
```

- `hotspots`: commits times current lines. Where a defect or a slow review is most likely to cost.
- `pairs`: files (or, with `--depth`, directories) changed in the same commit. `degree` is shared commits divided by the commits of the less-changed one.
- `spread`: how many directories a commit touches at that depth.
- `skipped`: the largest bulk commits left out, with size and subject.

Exclude generated files (translation catalogs, schema dumps, lockfiles): they fill the pairs and mean nothing.

A commit with more than `--max-files` files is skipped as a bulk change, and the count is printed. If more than 5% are skipped, sample them from `skipped`, or raise `--max-files` and look for pairs that appear only then: real shotgun surgery hides there. Renames split a file's history. With squash merges a commit is one PR; with small commits, degree is understated. Compare two windows with `--until` before you call something a trend.

## Judge

Most top pairs are expected cohesion; pass over them quickly. Read at least three of the shared commits for each pair before you report it. For a hotspot, list the reasons to change with `git log -L <start>,<end>:<file>` or the commit subjects, and read the project's size limits and rules first.

| Pattern | Verdict |
|---|---|
| Module and its template, schema and its queries | Expected cohesion. Consider putting them closer, nothing more |
| Two contexts, high degree, no call between them | Hidden rule or format shared by both. Name the missing owner |
| One feature edits a registry, an enum, a label map and two transports | Shotgun surgery. Count the edits for one new variant and propose the one place |
| Parallel transports (web, API, tools) change together | Expected if each only translates; a finding if each repeats a decision |
| Hotspot with mixed reasons to change | Split by reason. List the reasons from commit subjects |
| Hotspot with one reason | Active work, not debt |

For orthogonality, take one likely change (a new provider, status, plan or locale) and list every file it would edit today.

## Reversibility

List the decisions that would be expensive to change: provider, queue, storage, identifier format, public contract, stored format. For each: how many modules know it, what data depends on it, and what would trigger the change. Check these against the project's deploy rules:

- Public contract: compare the schema file between two revisions. A removed field, or one that became nullable, breaks an installed client.
- Jobs: args and worker names are stored. Search for workers named in strings, and for readers of old args.
- Stored formats: find who still reads the previous shape.

Report only where a cheap seam now prevents a costly change with a plausible trigger. Do not add an abstraction for a change nobody expects.

## Report

Window, commits read and skipped, then findings, defects first and the others by yearly cost: evidence commits, the shared decision, its proposed owner, the files a typical change would stop touching, and the check that proves it. Hand duplicated decisions to `rule-owner-audit` and context splits to `domain-boundary-audit`. In an Elixir project, hand large modules to `schema-responsibility-audit` and context cycles to `context-dependency-audit`.
