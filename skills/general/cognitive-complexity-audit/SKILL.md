---
name: cognitive-complexity-audit
description: "Review the mental effort of following branches, mixed predicates, loops, callbacks and error paths. Use when code is hard to reason through despite small functions."
---

# Cognitive Complexity Audit

Read AGENTS.md, CLAUDE.md and the applicable project rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

1. Select a changed or frequently edited operation. Trace a normal input and a near miss. At each branch record which earlier facts, negations and mutable values the reader must remember.
2. Identify the deepest dependent decisions, mixed boolean operators, loop exits and cleanup paths. Use the project's existing analyzer if available. Identify its version and scope before quoting scores. Do not invent numerical thresholds.
3. Construct a decision table for overlapping predicates. Try an early return, a named predicate or a split at a stable intermediate result. Preserve short-circuit effects, error precedence and cleanup. A flat exhaustive match may already be clearest.

Report the source span, hardest path, facts carried across it, proposed shape and one distinguishing case for each changed branch. Avoid extractions that merely spread the same decisions across files.

When a repair moves, merges, splits or rewrites code, follow [safe-refactor.md](../audit-tree/references/safe-refactor.md): check the tests of each function it changes, and report what is wrong today separately from what the refactor helps.
