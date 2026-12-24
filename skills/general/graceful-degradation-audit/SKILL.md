---
name: graceful-degradation-audit
description: "Review partial availability and fallback behavior when a dependency fails. Use when a nonessential integration can block a core user action."
---

# Graceful Degradation Audit

Read AGENTS.md, CLAUDE.md and the applicable project rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

1. Identify the minimum correct user outcome and its required facts. Classify dependencies by that contract. A cosmetic enrichment may be optional while permission, pricing or settlement data may be mandatory.
2. Follow timeout, unavailable, malformed and stale results for each candidate. Track the shared deadline, cancellation, cache scope and what the UI or API tells the user. Check whether a fallback could turn an unknown value into a misleading zero or apparent success.
3. Compare normal, degraded and recovered paths with isolated doubles. Verify that required work still commits exactly as intended, missing sections are distinguishable and temporary fallbacks do not persist as canonical results.

Report dependency and caller locations, failure matrix, allowed fallback, recovery signal and regression cases. Avoid turning mandatory failures into success. Route provider retry mechanics to `external-call-resilience-audit`.
