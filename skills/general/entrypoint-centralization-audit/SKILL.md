---
name: entrypoint-centralization-audit
description: "Audit business workflows assembled separately in controllers, resolvers, jobs, CLI commands and agent tools. Use when several entrypoints perform the same action."
---

# Entrypoint Centralization Audit

Read AGENTS.md, CLAUDE.md and the applicable project rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

1. Pick one business action and find every entrypoint by tracing calls to its final write or event. Compare synchronous and background paths with the same actor, target and intent.
2. Make a sequence per entrypoint covering input translation, authorization, validation, reads, transaction, effects and error translation. Mark skipped or reordered steps and the outcome after partial failure or replay.
3. Separate channel-specific concerns such as transport parsing, user confirmation and response rendering from shared decisions. A job may resume a committed step instead of repeating the whole command. Check the resume contract.
4. Propose one application operation for the common sequence. Preserve actor context and atomicity. Avoid a shared wrapper with a flag for every channel. Route single duplicated predicates to `rule-owner-audit` and permission differences to `cross-surface-policy-audit`.

Report the paths and source locations, first meaningful divergence, chosen owner and per-channel regression cases including one refusal without effects.

When a repair moves, merges, splits or rewrites code, follow [safe-refactor.md](../audit-tree/references/safe-refactor.md): check the tests of each function it changes, and report what is wrong today separately from what the refactor helps.
