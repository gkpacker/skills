---
name: idiomatic-code-audit
description: "Review code against the pinned language version, accepted project conventions and standard library idioms. Use for patterns transplanted from another language or obsolete workarounds."
---

# Idiomatic Code Audit

Read AGENTS.md, CLAUDE.md and the applicable project rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

1. Identify the toolchain, supported versions, style guide and formatter or linter configuration. Compare the target with maintained nearby code that solves the same problem. Prefer documented project exceptions.
2. Find manual implementations of standard operations, borrowed control flow or resource handling and patterns deprecated for this version. Explain the semantic or maintenance cost beyond style. Leave formatter-only issues to the formatter.
3. Compare the idiom on empty input, evaluation order, lazy or eager execution, errors and cleanup. Check availability on the oldest supported runtime. Avoid replacing a deliberate fast path without comparable evidence.

Report the original location, governing convention or versioned reference, proposed idiom, preserved edge case and proof. Use `elixir-anti-patterns-audit` for the Elixir guide when installed.
