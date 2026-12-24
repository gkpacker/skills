---
name: ecto-sandbox-audit
description: "Review Ecto SQL Sandbox ownership, allowances and asynchronous ExUnit setup. Use for ownership errors, connection checkout failures and background processes surviving teardown."
---

# Ecto Sandbox Audit

Read AGENTS.md, CLAUDE.md and the applicable project rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

Narrow this search to the requested area.

```sh
rg -n 'Sandbox\.|start_owner!|stop_owner|sandbox:|async:|start_supervised' test
```

1. Read the test Repo configuration, adapter support, sandbox mode and shared case templates. Identify each Repo and whether the test process or `Sandbox.start_owner!/2` owns its checkout. Track the corresponding teardown.
2. Draw the process timeline for the test, tasks, supervised workers and LiveViews. Trace how each gets connection access via caller propagation, explicit `Sandbox.allow/3` or shared mode. Check whether access is established before the first query.
3. Verify that collaborating processes complete or stop before the owner exits. Compare `async: true` with the adapter and mode. Shared mode prevents concurrent use of the same sandbox across tests. Do not disable async globally to hide a missing allowance.

Report test setup and query locations, ownership chain, first failing interleaving and a deterministic check with a completion signal. Distinguish ownership errors from database lock waits and pool saturation.
