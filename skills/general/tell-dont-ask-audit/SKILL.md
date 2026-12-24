---
name: tell-dont-ask-audit
description: "Review callers that fetch state, decide eligibility and then tell another object or service how to mutate it. Use for behavior placement across procedural, functional and object-oriented code."
---

# Tell, Don’t Ask Audit

Read AGENTS.md, CLAUDE.md and the applicable project rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

1. Find a read-check-write sequence such as checking order status before cancellation. Identify who owns the transition, who supplies actor policy and who can change state between the check and the write.
2. Compare two paths performing the same action. Record predicates, rejected states, effects and transaction boundaries. Distinguish a UI hint from the authoritative decision that must be repeated under consistent state.
3. Try a named command or pure transition returning a decision and effects. Keep orchestration and cross-owner policy with the appropriate service. Exclude reporting projections and valid queries that never control a mutation.

Report caller and owner locations, the decision that can drift, a stale or rejected example and the test for the authoritative operation. Route race mechanics to `concurrency-audit`.
