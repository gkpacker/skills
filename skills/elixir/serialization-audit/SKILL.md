---
name: serialization-audit
description: Measure JSON, GraphQL, LiveView chart and cross-process payload costs. Use for suspected serialization or message-copy overhead.
---

# Serialization Audit

Read AGENTS.md, CLAUDE.md and the applicable rules. Follow the [measurement protocol](../runtime-regression-audit/SKILL.md). Default to a report. Edit only with implementation authority.

- Measure real producers. For a LiveView chart or table, call the module that builds its rows with the same period, currency and options. Compare a small, a typical and a large size (for example 3, 12 and 60 periods). For GraphQL use the client operation and its actual selection. Keep payloads private.
- Warm up the encoder. Time encoding separately from loading and formatting. Record `byte_size(Jason.encode!(value))` for the actual JSON data, or `:erlang.iolist_size/1` for iodata. Label any local compression estimate separately from measured wire bytes and HTML escaping.
- For async results, compare post-transfer term sizes with [liveview-runtime-audit](../liveview-runtime-audit/SKILL.md). Rebuild repeated fields from the canonical result on the receiver and assert exact equality, including conditional fields. Check native Decimal values, dates, locale, nulls and authorization before trimming anything.

Report costs and units per stage. Do not change public fields for a small encoder saving.
