---
name: api-design-audit
description: "Assess the design of a public HTTP, RPC or GraphQL API across related operations. Use for resource naming, request semantics, status codes and response consistency."
---

# API Design Audit

Read AGENTS.md, CLAUDE.md and the applicable project rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

1. Choose a consumer task and compare sibling operations as a client would use them. Record resource identity, action, required fields, defaults, units, empty results and errors. Read the published conventions and transport specification.
2. Check whether operations with the same intent follow the same semantics. For HTTP compare method safety, idempotence, status codes and asynchronous completion. For GraphQL compare field nullability, mutation payloads and error placement. Respect the transport actually used.
3. Trace create, read, update and rejection for a single synthetic resource where applicable. Look for client branching caused solely by inconsistent shapes or ambiguous absence. Preserve meaningful distinctions such as pending versus completed.

Report operation names and implementation locations, concrete client cost, recommended convention and contract examples. Route existing consumer breakage to `api-compatibility-audit` and documentation mismatches to `api-documentation-audit`.
