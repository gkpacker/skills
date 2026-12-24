---
name: backpressure-audit
description: "Review admission control and flow regulation from producers to constrained consumers. Use for queue growth, unbounded concurrency, retry amplification and overload."
---

# Backpressure Audit

Read AGENTS.md, CLAUDE.md and the applicable project rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

1. Map ingress, per-item fan-out, queue capacity, active workers, downstream pools and retries. Record units, time windows and whether a limit applies per request, tenant, process, node or cluster.
2. Compare admitted work with measured completions over matching windows. Include retries and abandoned requests. Estimate backlog growth only from comparable units. A concurrency limit may leave an unbounded waiting queue.
3. Trace a burst, a sustained excess and recovery. Determine what blocks, expires, sheds, coalesces or retries. Check fairness and whether upstream cancellation stops work. Preserve durable obligations when proposing load shedding.

Report the first unbounded edge and source locations, limits, evidence or assumptions, user-visible outcome and a bounded synthetic saturation and drain test. Do not generate load against shared systems.
