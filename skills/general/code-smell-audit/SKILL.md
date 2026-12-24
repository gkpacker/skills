---
name: code-smell-audit
description: "Review code smells such as Feature Envy, Data Clumps, Shotgun Surgery and Middle Man. Use to identify the change a design makes difficult."
---

# Code Smell Audit

Read AGENTS.md, CLAUDE.md and the applicable project rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

1. Start from a concrete change or defect. Record the participating files and the decision each owns. Treat a smell name as a hypothesis until a caller or change demonstrates cost.
2. For Feature Envy, trace whose facts an operation interprets and who must change when those facts change. For Data Clumps, compare the meaning, units and validation of a recurring parameter group across callers.
3. For Shotgun Surgery, find a single decision edited in multiple owners across commits. Exclude generated files and mechanical renames. For Middle Man, check whether forwarding enforces policy, translates errors or protects a public contract.
4. Sketch one move and replay the change. Check dependency direction, extra reads and whether independent consumers now have to change together. Preserve intentional adapters and snapshots.

Report the smell, source and caller locations, concrete cost, counterexample and smallest verified improvement. Group manifestations of one root decision under one finding.

When a repair moves, merges, splits or rewrites code, follow [safe-refactor.md](../audit-tree/references/safe-refactor.md): check the tests of each function it changes, and report what is wrong today separately from what the refactor helps.
