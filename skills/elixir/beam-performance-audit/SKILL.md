---
name: beam-performance-audit
description: Audit Elixir runtime cost on the BEAM. Use for task closures, binary retention, mailbox pressure, ETS, repeated traversals and measured allocation changes.
---

# BEAM Performance Audit

Read AGENTS.md, CLAUDE.md and the applicable rules. Report by default. Edit only on an implementation request or in audit-tree apply mode. Narrow these starting points to the selected scope.

```sh
rg -n 'Task\.|send\(|:ets\.|binary_part|:binary\.copy|Enum\.(group_by|sort_by)' lib
rg -n 'spawn|Task\.(Supervisor\.)?(start|start_child|async)' lib
```

1. Select an operation with evidence of repeated work or a large payload. Map process boundaries and distinguish copied heap terms, shared binaries, sub-binaries and ETS reads. Trace captured fields and lifetime.
2. Use the same synthetic small and large inputs, scheduler limits and VM for both versions. Record units and repetitions. Compare :erts_debug.flat_size/1 in words for term shape only. Use :binary.referenced_byte_size/1 for retained parents. Neither proves latency.
3. Prefer projecting out unused data before spawning or sending. Keep expensive or fallible work away from committed replies. Verify output, privacy, order and errors. Report measured scope, noise and remaining costs, including unrelated fields still captured.

Use the [runtime comparison](../runtime-regression-audit/SKILL.md) for matched Tidewave samples. Check [process pressure](../process-pressure-audit/SKILL.md) and [serialization](../serialization-audit/SKILL.md) at the receiving process when investigating copies.

Report the owner, caller, evidence, impact, smallest justified change and regression proof. Separate verified findings from candidates and name any checks left to CI.
