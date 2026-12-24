---
name: serialization-audit
description: Measure JSON, GraphQL, chart and cross-process payload costs. Use for suspected serialization or message-copy overhead.
---

# Serialization Audit

Read AGENTS.md, CLAUDE.md and the applicable rules. Follow the [measurement protocol](../runtime-regression-audit/SKILL.md). Default to a report. Edit only with implementation authority.

- Measure real producers. For a chart or table, call the module that builds its rows with the same period, currency and options. Compare a small, a typical and a large size (for example 3, 12 and 60 periods). For GraphQL use the client operation and its actual selection. Keep payloads private.
- Warm up the encoder. Time encoding separately from loading and formatting. Record encoded bytes in the actual wire encoding, including envelope fields. Label any local compression estimate separately from measured wire bytes and HTML escaping.
- For async results, compare object sizes before and after transfer. Rebuild repeated fields from the canonical result on the receiver and assert exact equality, including conditional fields. Check decimal precision, dates, locale, nulls and authorization before trimming anything.

See the [Elixir notes](references/elixir.md) for encoder and LiveView measurements.

Report costs and units per stage. Do not change public fields for a small encoder saving.
