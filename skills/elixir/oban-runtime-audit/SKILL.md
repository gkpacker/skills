---
name: oban-runtime-audit
description: Review Oban queue latency, orphan candidates, retries, throughput and last-attempt duration from read-only runtime evidence.
---

# Oban Runtime Audit

Read AGENTS.md, CLAUDE.md and the applicable rules. Follow the [measurement protocol](../runtime-regression-audit/SKILL.md). Default to a report. Edit only with implementation authority.

Query the verified development database (Tidewave `execute_sql_query` when the project has it, otherwise IEx). Keep the history window explicit. Inspect all overdue states separately so old rows cannot disappear from a recent throughput report.

```sql
SELECT state, queue, worker, count(*) AS jobs, min(scheduled_at) AS earliest_due,
       min(attempted_at) AS earliest_attempt
FROM oban_jobs
WHERE state IN ('available','executing','scheduled','retryable') AND scheduled_at <= now()
GROUP BY state, queue, worker ORDER BY earliest_due LIMIT 40
```

- For completed jobs in a bounded window report count, attempt > 1 count, percentiles of attempted_at minus scheduled_at and completed_at minus attempted_at. Separate retries, scheduled delays, last-attempt duration and end-to-end latency. Show sample sizes and avoid generalizing tiny tails.
- Compare with `Oban.check_queue(queue: :default)` for configured queues. Report pause state, concurrency and running count only. A local node is one participant. Verify peer ownership, rescue configuration, pruning, queue names and age before calling jobs stuck.
- Keep job args, errors, tokens and personal data out of reports. Do not run, cancel, requeue or delete jobs during discovery. Inspect idempotency before proposing any recovery.
