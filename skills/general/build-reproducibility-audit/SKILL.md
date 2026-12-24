---
name: build-reproducibility-audit
description: "Review repeatability of builds and artifacts across clean environments. Use for inconsistent outputs, undeclared inputs and builds that work only on one machine."
---

# Build Reproducibility Audit

Read AGENTS.md, CLAUDE.md and the applicable project rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

1. Define the target artifact and required equivalence, such as byte identity or the same unpacked payload. Record source revision, architecture, toolchain, resolved dependencies, generated inputs and relevant non-sensitive build settings.
2. Trace inputs outside version control including ambient tools, local paths, file ordering, clock, locale, network downloads and stale generated files. Check whether a clean build sees the same inputs as an incremental one.
3. Compare existing outputs from matched builds. If authorized, vary one input at a time in isolated build directories. Locate the first divergent stage and compare normalized file lists and content. Separate expected signing and timestamp metadata from differences in shipped behavior.

Report the artifact, missing declaration, first reproducible divergence and smallest pin or normalization with a comparison check. Do not delete shared build directories or publish artifacts.
