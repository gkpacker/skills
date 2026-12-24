---
name: task-concurrency-audit
description: "Review Task, Task.Supervisor and async_stream usage for bounded fan-out, exit handling, ordering and cancellation. Use for parallel reads or background work in Elixir."
---

# Task Concurrency Audit

Read AGENTS.md, CLAUDE.md and the applicable project rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

Narrow this search to the requested area.

```sh
rg -n 'Task\.(Supervisor\.)?(async|await|yield|shutdown|start)|max_concurrency:|on_timeout:' lib
```

1. Trace task creation, links, supervision and result consumption. For `Task.async` check how a linked failure affects the caller. For non-linked tasks follow replies, monitor messages and cleanup after caller exit or a timeout.
2. For `async_stream` find where the lazy stream is consumed. Compare per-stream concurrency times concurrent callers with the downstream budget. Check whether ordered output buffers completed work and whether early halt can start work beyond the requested count.
3. Trace success, worker exit, timeout and cancellation. Verify `:on_timeout` behavior on the installed version and whether giving up a wait actually stops the task. Check that retried or abandoned work cannot silently duplicate effects.

Report call sites, concurrency bound and assumptions, failed-result path and a bounded test with barriers and a slow first item. Use `backpressure-audit` for end-to-end admission control.
