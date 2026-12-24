---
name: oban-worker-audit
description: "Review Oban worker design from enqueue to perform, including JSON arguments, uniqueness windows, retry classification and cancellation. Use for worker semantics rather than queue metrics."
---

# Oban Worker Audit

Read AGENTS.md, CLAUDE.md and the applicable project rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

Narrow this search to the requested area.

```sh
rg -n 'use Oban\.Worker|def perform\(|Oban\.insert|unique:|max_attempts:|def backoff\(' lib
```

1. Trace `Worker.new/2`, enqueue overrides and the installed Oban version and engine. Compare the arguments after JSON round-trip with `perform/1` patterns. Check string keys, missing records, obsolete payload versions and whether the worker should reload current state.
2. Map the configured uniqueness fields, keys, states and period to a business operation. Compare duplicate submissions, distinct tenants and a job retried after its effect committed. Insertion uniqueness alone cannot guarantee one execution.
3. Follow success, retryable errors, permanent rejection, snoozing, cancellation and exhausted attempts. Verify actual return semantics against the pinned version. Check whether a late retry can act on superseded state.

Report producer and worker locations, duplicate scenario, retry decision and durable outcome. At the producer assert the job was enqueued with the right arguments. Test the worker separately with isolated inputs. Never drain a shared queue or contact a live provider.
