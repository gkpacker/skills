---
name: developer-experience-audit
description: "Review the contributor workflow from a clean checkout through a focused change and verification. Use for setup friction, poor diagnostics and inconsistent local or CI commands."
---

# Developer Experience Audit

Read AGENTS.md, CLAUDE.md and the applicable project rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

1. Choose a representative task and contributor profile. Follow the documented path for prerequisites, dependency installation, local services, a small edit and a focused verification. Record implicit steps supplied by the current machine.
2. Compare scripts with CI, including supported operating systems, version managers, port allocation, working directories and offline fixtures. Identify manual work repeated per checkout or parallel workspace.
3. Trace a common failure such as an absent service. Does the error identify the prerequisite and a safe recovery? Use existing logs or an authorized disposable environment. Separate measured wait time from inferred friction and avoid changing machine-wide settings.

Report the first blocked step, source and documentation references, frequency, proposed improvement and a clean-checkout acceptance criterion. Route stale instructions to `documentation-drift-audit`.
