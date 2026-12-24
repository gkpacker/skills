---
name: dependency-hygiene-audit
description: "Review package manifests and lockfiles for unused, redundant, misplaced or unsupported dependencies. Use when reducing dependency footprint or planning routine maintenance."
---

# Dependency Hygiene Audit

Read AGENTS.md, CLAUDE.md and the applicable project rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

1. Map direct dependencies to consuming packages, import sites, build tools and runtime registration. Check optional features, plugins, generated code, native bindings and peer requirements before labeling a dependency unused.
2. Compare resolved versions across workspaces. Explain why duplicates are present and which constraints force them. Distinguish direct choices from transitive dependencies. Check support policy and release notes before calling an older version obsolete.
3. Estimate what removal would actually save using existing package graphs or bundle reports. A shared transitive package may remain. Check whether a replacement preserves platform support, licensing requirements and public behavior.

Report manifest locations, evidence of use, maintenance burden, uncertainty and a minimal verification plan for install, build and the consuming feature. Leave upgrades and lockfile regeneration to an authorized change.
