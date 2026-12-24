# Oban Queue Concurrency

Default new Oban queues to **low concurrency** (1-3 in prod, 2-5 in dev). Higher numbers need a written reason.

Why: concurrency is not "max throughput" - it is the maximum simultaneous DB connections, external API calls, and CPU this queue takes from the rest of the system.

## How to pick a number

Walk through the worker once and ask:

1. **Does it hit an external rate-limited API?** (email, payments, push, LLM providers.) Default to 1-2. The bottleneck is the provider.
2. **Does it hold a long DB transaction or scan a big table?** Default to 1-2. More parallelism means more pool pressure and lock contention.
3. **Does it fan out per user from a coordinator?** The coordinator already shapes throughput; the worker queue can be 2-3.
4. **Is it bursty inbound (webhooks)?** 3-5 is fine; bursts are short and per-job work is small.
5. **Is it pure CPU?** Size it near `System.schedulers_online()`.

Anything **4 or higher in prod** needs a one-line comment next to the queue entry explaining why (provider allowance, coordinator already pacing, benchmark).

Before adding a queue, read the existing queue config and match the reasoning used for similar workloads.

## Whole-base fan-out into a shared queue runs at lower priority

A coordinator that enqueues one job per user into a queue that also carries time-sensitive jobs (verification codes, password resets) sets `priority:` above 0 on the child worker. Oban runs the lowest number first, so a time-sensitive job enqueued during the fan-out runs next instead of after every remaining child.

```elixir
use Oban.Worker, queue: :emails, priority: 5
```

## Common bad reasons

- "A lot will be pending" - measure first; Oban telemetry shows queue depth.
- "5 is round" - no.
- "We want it fast" - parallelism is not per-job latency. Profile the worker.
- Copying another queue's number without checking what that queue does.

## Reference

- Update every environment's queue config together when adding a queue (typically `config/config.exs` or `config/runtime.exs` plus any `dev.exs`/`test.exs` overrides).
- Oban docs on queues: https://hexdocs.pm/oban/Oban.html#module-queues
