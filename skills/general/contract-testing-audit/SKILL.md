---
name: contract-testing-audit
description: "Audit consumer-driven contract coverage for APIs, events and integrations. Use when consumer mocks and provider tests can both pass despite incompatible behavior."
---

# Contract Testing Audit

Read AGENTS.md, CLAUDE.md and the applicable project rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

1. Choose a real consumer interaction. Trace its request or message builder, response reader and failure handling. Record required fields, optionality, status, units, ordering and version assumptions without copying real payloads.
2. Find the matching provider verification and the contract artifact each side uses. Check ownership, version selection, fixture freshness and whether a changed contract triggers both sides in CI.
3. Identify a plausible drift such as an omitted field replacing explicit null. Ask whether the consumer assertion and provider verification would catch it. Avoid exact snapshots of unrelated fields when extensions are allowed.

Report consumer and provider locations, uncovered assumptions, proposed minimal shared example and independent checks. Mark unavailable provider evidence unknown. Use `api-compatibility-audit` for differences between published versions.
