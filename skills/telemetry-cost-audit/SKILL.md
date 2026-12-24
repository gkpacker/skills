---
name: telemetry-cost-audit
description: Measure telemetry overhead, metric cardinality and exporter recovery. Use when logs, handlers, trace buffers or metrics appear expensive.
---

# Telemetry Cost Audit

Read AGENTS.md, CLAUDE.md and the applicable rules. Follow the [measurement protocol](../runtime-regression-audit/SKILL.md). Default to a report. Edit only with implementation authority.

- Count handlers on the exact event with `length(:telemetry.list_handlers([:my_app, :repo, :query]))` (use the project's event name). Inspect the owning telemetry module for tag dimensions. Compare series counts for stable inputs and a small bounded set of synthetic distinct values. Avoid exporting identifying labels or inspecting span payloads.
- Measure the same read with and without a temporary probe, alternating order. Verify handler counts recover after successful and failed reads. Attribute the difference only to that experiment. Leave existing exporters, sampling, log levels and handlers intact.
- For exporter buffers, sample ETS size and memory in bytes across batches and after a full export interval. Include both buffers if they rotate. Distinguish drained, dropped and successfully delivered spans. A drained local table does not establish remote delivery.

Report counts, timing spread, tag owner, recovery horizon and remaining uncertainty. Escalate sustained growth to [memory-retention-audit](../memory-retention-audit/SKILL.md).
