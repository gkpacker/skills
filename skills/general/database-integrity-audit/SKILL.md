---
name: database-integrity-audit
description: "Review primary keys, foreign keys, uniqueness, checks and nullability against persisted invariants. Use when validation may differ across writers."
---

# Database Integrity Audit

Read AGENTS.md, CLAUDE.md and the applicable project rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

1. Start from an invariant in domain language. Compare the model, migrations and current schema including constraint validation status. List writes from normal commands, imports, bulk operations and maintenance paths.
2. Construct a violating row or pair using synthetic values. Check null semantics, collation, soft deletion and tenant-scoped uniqueness. A foreign key on a record ID may still allow a link across tenants if ownership matters.
3. Trace simultaneous writes, parent deletion and conflict handling. Identify what the database can guarantee and what requires a transaction or application rule. Preserve deliberate snapshots, external references and historical exceptions.

Report the invariant, schema and writer locations, reachable counterexample, missing guarantee and proposed persistence test. Label existing bad data unverified without approved read evidence. Hand rollout to `migration-safety-audit`.
