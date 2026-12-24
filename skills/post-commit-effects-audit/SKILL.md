---
name: post-commit-effects-audit
description: Find side effects that run inside a database transaction or before its commit. Use for a PubSub broadcast, cache invalidation, email, analytics event, Oban insert or provider call next to Repo.transact or Ecto.Multi, a reader that sees stale data after an update, or an effect lost when a write rolls back.
---

# Audit side effects around a transaction

Read AGENTS.md, CLAUDE.md, and the applicable rules of the requested
area. Report first. Apply only on an implementation request or in audit-tree apply mode.

An effect is anything a rollback cannot undo or another process can observe:
a broadcast, a cache invalidation, an email or push, an analytics event, a
provider call, a job on another Oban instance.

## Find candidates

```sh
rg -n 'Repo\.transact|Multi\.run|Repo\.transaction' lib -A25 | rg 'broadcast|invalidate|Cache\.|Mailer|deliver|Analytics\.|Req\.|Oban\.insert\(|PubSub'
rg -n 'def \w+\(.*\) do' lib -A12 | rg -B1 'broadcast|invalidate' | rg 'Repo\.(insert|update|delete)'
rg -n 'Oban\.insert!?\(' lib | rg -v 'Multi|transact'
```

A function called from inside another module's transaction hides the effect:
trace each caller of a function that broadcasts or invalidates, up to the
outermost `Repo.transact`.

## Order each effect against its commit

Write one row per effect: the transaction that owns the write, where the
effect runs, and who observes it.

| Finding | Evidence | Repair |
|---|---|---|
| Effect before commit | A subscriber or the next request reads through the effect and finds the old row | Return the facts from the transaction; run the effect after it returns `{:ok, _}` |
| Effect survives a rollback | A later step can fail after the email, event or provider call | Move the effect after the commit, or make it a job inserted in the same transaction |
| Effect lost after commit | The process can die between the commit and the effect, and nothing retries | Insert an Oban job in the transaction; the worker performs the effect and is idempotent |
| Provider call inside a transaction | A connection is held for the request time, and a retry repeats the call | Call first, then write, with an idempotency key for the call |
| Nested ownership | A service broadcasts and a caller wraps it in a transaction | The outermost owner runs the effects; the inner function returns them as data |

A job inserted in the same transaction as the row is the one effect that
belongs inside: it commits or rolls back with the data. A cache invalidation
that runs before the commit lets a concurrent reader refill the cache with
the old value.

Prove one finding with a test that subscribes or reads through the cache at
the effect and asserts the committed value. Rank money, access and
notification effects first.

Report the owner of each transaction, each effect with its position, the
observer that sees the wrong state, the repair, and the guard that stops a
new one. Hand lock and interleaving questions to
[concurrency-audit](../concurrency-audit/SKILL.md) and retry safety of the
provider call to
[external-call-resilience-audit](../external-call-resilience-audit/SKILL.md).
