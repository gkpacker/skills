---
name: test-pyramid-audit
description: "Assess the balance of unit, component, integration and end-to-end tests. Use for duplicated coverage, slow feedback or missing boundary proof."
---

# Test Pyramid Audit

Read AGENTS.md, CLAUDE.md and the applicable project rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

1. Select critical workflows and classify tests by what actually runs, including databases, network doubles, process boundaries and browsers. Folder names and test framework labels can mislead.
2. Map each behavior and failure mode to the lowest layer that can observe it. Mark evidence unique to higher layers, such as transaction constraints, routing, serialization and a complete user journey.
3. Compare repeated scenarios by confidence gained, runtime and failure localization. For example, keep one browser checkout path and evaluate pricing permutations at the rule owner if they share the same wiring. Avoid universal ratios.

Report the workflow matrix with test locations, missing integration proof and proposed changes. Require replacement evidence before removing a higher-level test. Use `test-performance-audit` for timing attribution.
