---
name: defensive-programming-audit
description: "Review defensive checks, broad exception handling, default values and unreachable fallbacks. Use when malformed input becomes an apparently successful result."
---

# Defensive Programming Audit

Read AGENTS.md, CLAUDE.md and the applicable project rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

1. Find catch-all branches, null coalescing, default constructors and repeated assertions. Trace the producer of each value and the last point where its guarantees were established.
2. Compare missing, explicitly empty, malformed and unavailable inputs. For example, distinguish a successful empty result from an upstream timeout converted to an empty list. Record downstream writes and what the user sees in both cases.
3. Before removing a check, examine persisted legacy data, other constructors, concurrency and untrusted boundaries. Keep independent validation where trust or time changes. Preserve cleanup and documented recovery behavior when narrowing an exception.

Report the location, reachable input, guarantee or fault that gets lost, smallest explicit outcome and tests for both valid fallback and genuine failure.
