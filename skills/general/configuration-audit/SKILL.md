---
name: configuration-audit
description: "Audit configuration precedence, defaults and environment drift. Use when behavior changes between build, startup and request time or a setting seems ineffective."
---

# Configuration Audit

Read AGENTS.md, CLAUDE.md and the applicable project rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

1. Choose a setting and trace every definition and reader through build flags, checked-in defaults, deployment templates, environment parsing, startup and runtime overrides. Record keys and sources only. Never print credentials or enumerate live environment values.
2. Build a precedence table for development, tests and deployment using approved configuration examples. Compare missing, empty, malformed, zero and explicitly false values. Check whether a string such as "false" is treated as truthy.
3. Establish when each reader caches the value and whether changing it requires rebuilding, restarting or reloading. Separate deliberate per-environment behavior from conflicting defaults for the same policy.

Report the key, source locations, effective precedence, observable consequence and a parser or boot test using synthetic settings. Mark inaccessible deployment overrides unknown.
