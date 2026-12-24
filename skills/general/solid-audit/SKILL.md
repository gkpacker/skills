---
name: solid-audit
description: Review SOLID principles in object-oriented and functional code. Use for single responsibility, open/closed extension, substitution, interface segregation and dependency inversion across domain workflows.
---

# SOLID Audit

Read AGENTS.md, CLAUDE.md and the applicable domain rules. Report findings by default. Apply only on an implementation request or in audit-tree apply mode.

Select a business action, a second consumer and a change that should be local. Start with the public operations and inspect the implementation, transaction and external effects.

Map each decision to the functions, modules or classes that own it. Use the project’s extension points, including functions passed as arguments, interfaces and registries. A closed set of variants can use direct branching. See the [Elixir notes](references/elixir.md) for project searches.

For each principle give evidence, one counterexample and a verdict (sound, change, uncertain or inapplicable).

- **Single responsibility** - identify two independent changes that affect the same owner. Keep invariants and the step that must commit together intact. A large file alone proves little.
- **Open/closed** - trace adding one existing provider or capability. List registries, case clauses and downstream edits. Prefer explicit matching for closed business states. Check disabled and unsupported variants.
- **Substitution** - compare the same observable success, failure and replay on two implementations with [behavioral-contract-audit](../behavioral-contract-audit/SKILL.md). Matching signatures alone cannot prove the result.
- **Interface segregation** - trace which functions real clients use and which callbacks every adapter must implement. Distinguish a broad facade from a mandatory interface. Keep a small contract only where it has a real consumer.
- **Dependency inversion** - trace policy through the writer or provider. Place the decision in the domain, keep translations at the edge and retain direct calls to stable pure functions. Avoid injection used only by tests.

Rank by user harm and cost of change. For each accepted repair give the owner, smallest migration, caller proof and one regression oracle. Hand graph accounting to [context-dependency-audit](../context-dependency-audit/SKILL.md) and avoid counting the same finding twice.

When a repair moves, merges, splits or rewrites code, follow [safe-refactor.md](../audit-tree/references/safe-refactor.md): check the tests of each function it changes, and report what is wrong today separately from what the refactor helps.
