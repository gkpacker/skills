---
name: technical-debt-audit
description: "Review known workarounds, deferred migrations, exceptions and temporary compatibility code. Use to prioritize debt with evidence of recurring cost."
---

# Technical Debt Audit

Read AGENTS.md, CLAUDE.md and the applicable project rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

1. Inventory TODOs, issue references, suppression lists, dual paths and temporary adapters in the requested area. Trace each to its original constraint and retirement condition using code history and available issue records.
2. Check whether the constraint still exists. Separate stale comments, intentional trade-offs and externally supported contracts from debt. An old workaround may still protect a supported client or a required recovery path.
3. Estimate recurring cost from changes touching both paths, repeated incidents, time spent and blocked work. Keep observations separate from forecasts. Compare removal effort, dependencies and rollback options. Group symptoms that would disappear with one change.

Report source locations, owner, remaining constraint, evidence of cost, smallest repayment step and a measurable exit condition. Avoid ranking by comment count or age alone.

When a repair moves, merges, splits or rewrites code, follow [safe-refactor.md](../audit-tree/references/safe-refactor.md): check the tests of each function it changes, and report what is wrong today separately from what the refactor helps.
