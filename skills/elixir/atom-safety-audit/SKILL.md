---
name: atom-safety-audit
description: Trace dynamic atom creation and existing-atom conversions in Elixir code. Use for atom table growth, to_atom, to_existing_atom, interpolated names and JSON key decoding.
---

# Atom Safety Audit

Read AGENTS.md, CLAUDE.md and applicable rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

Run the inventory in a separate VM from the repository root (`<skill-dir>` is this skill's directory). Pass files or directories to narrow scope. Parsing source itself interns identifiers, so keep it out of the running app.

```sh
elixir <skill-dir>/scripts/sites.exs lib config
elixir <skill-dir>/scripts/test_sites.exs
```

1. Follow each candidate from its input through wrappers and callers to the conversion. The scanner reports syntax, including captures, interpolation and inline JSON options. Resolve imports and aliases manually. Check indirect dispatch, computed decoder options, generated code and templates separately. Review Sobelow exclusions such as `DOS.StringToAtom`.
2. For `create`, establish whether distinct names are bounded by a fixed catalog, a boot-time allowlist or a growing set of inputs. Atoms live for the VM lifetime. A fixed icon manifest differs from a new atom per customer. Prefer string keys for arbitrary data and dynamic HTML attributes. Compare sibling components that build the same attribute in different ways.
3. For `reuse`, check both unknown names and existing atoms outside the allowed domain. `String.to_existing_atom/1` can raise and depends on module loading. Prefer a registry of allowed strings mapped to known atoms, such as `%{"asc" => :asc, "desc" => :desc}`. Avoid creating atoms to make a lookup succeed. Route vocabulary choices to [atom-modeling-audit](../atom-modeling-audit/SKILL.md).
4. Verify valid values, unknown strings and an unrelated existing atom through the public boundary. Keep invalid input out of state and check the caller's error contract. Use [memory-retention-audit](../memory-retention-audit/SKILL.md) for runtime trends. Do not generate unbounded names in a running VM.

Report file and line, source, reachable cardinality, lifetime, guard, impact and regression evidence. Separate atom growth from rejected input and invalid domain states. State which paths remain unverified.
