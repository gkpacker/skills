---
name: cross-surface-policy-audit
description: Trace the same business operation in the web UI, GraphQL, REST, chat and MCP. Use to find policy drift in permissions, scope, confirmations, calculations and outcomes across channels.
---

# Cross-Surface Policy Audit

Read AGENTS.md, CLAUDE.md and the applicable domain rules. Report findings by default. Apply only on an implementation request or in audit-tree apply mode.

Start with the same actor, target, membership, amount and date. Search by operation and its public names, then trace both read/preview and write/replay paths.

Search every spelling of the operation (`delete_invoice`, `deleteInvoice`) in source and tests, and the names that carry identity and scope (current user, claims, tenant id). In an Elixir project, use the search commands in [references/elixir.md](references/elixir.md).

- Compare web UI events, GraphQL resolvers, REST, chat, MCP and any delayed worker. Mark unavailable channels explicitly. Record actor, scope source, authorization owner, native result, translated error and durable effects in a matrix.
- Exercise owner, invited member, revoked member and stranger. Cover the selected tenant and another accessible one, user-created and externally synced records, omitted inputs, explicit nulls and mixed ownership. Verify negative cases leave data unchanged and reveal no protected detail.
- For confirmations and explanations, issue in A, switch the same user's selection to B, then replay. Use distinct amounts and IDs. Recheck access after revocation. A value that happens to match is insufficient proof.
- Identify channel-specific protections (consent, idempotency, restricted grants). Preserve deliberate restrictions. If product intent conflicts, document the decision needed before changing access. Never widen permissions merely for consistency.

Report the first point of divergence, callers, policy owner and tests with file locations. Reuse [authorization-scope-audit](../authorization-scope-audit/SKILL.md) for deeper access reviews and [rule-owner-audit](../rule-owner-audit/SKILL.md) for calculation differences. Prove repairs through the affected public paths.

When a repair moves, merges, splits or rewrites code, follow [safe-refactor.md](../audit-tree/references/safe-refactor.md): check the tests of each function it changes, and report what is wrong today separately from what the refactor helps.
