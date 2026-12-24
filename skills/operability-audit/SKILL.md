---
name: operability-audit
description: Check whether a production failure would be noticed and diagnosed. Use for a swallowed error, a rescue or catch-all that hides a failure, a log without the ids needed to trace it, a job that fails or discards silently, a flow with no metric or alert, a support case nobody can explain from logs, or to review a new flow before release.
---

# Audit operability

Read AGENTS.md, CLAUDE.md, and the applicable rules of the requested area.
Report first. Apply only on an implementation request or in audit-tree apply mode.

For one flow, answer: if this broke tonight, who would know, from which
signal, and what would they do?

## Find candidates

```sh
rg -n 'rescue|catch' lib -A4 | rg '_ ->|_error|:ok$|nil$'
rg -n '\{:error, _\w*\} ->\s*(:ok|nil|\[\]|%\{\})' lib
rg -n 'Logger\.(error|warning)\(' lib | rg -v '_id|inspect|#\{'
rg -n '\{:(cancel|discard), ' lib
rg -n ':telemetry\.execute|Telemetry\.' lib | head -80
rg --files | rg -i 'telemetry|runbook'
```

## Check each failure path

| Lens | Question | Repair |
|---|---|---|
| Swallowed | Does a rescue, a catch-all or a default turn a failure into success? | Let it crash, or return a kind and log once at the boundary |
| Signal | Does the failure produce a log at the right level, an error tracker event or a metric? | One signal at the owner; expected outcomes are `:info`, not errors |
| Context | Does the log carry the ids to find the row (user, tenant, provider id) and the kind? | Structured metadata, never personal data or a payload |
| Noise | Does an expected case page someone or flood the log? | Lower the level or count it as a metric |
| Silent job | Does a job cancel, discard or exhaust retries without anyone seeing? | Translate the result explicitly; a handler on Oban job telemetry reports exhausted retries |
| Stuck state | Can a row stay in `pending` or `processing` forever? | A sweep, a timeout, or a metric of age |
| Diagnosis | Can support explain what happened from the admin UI and logs, without SQL? | An admin view or event for the state and its history |
| Repair | Can an operator retry or correct it without a deploy? | An admin action or a documented IEx snippet |
| Alert | Is there a threshold that tells a broken flow from a quiet one? | A monitor on the failure rate or on the absence of success |

Do not add a log to every branch. One signal per failure, at the place that
knows the outcome. Check cost with
[telemetry-cost-audit](../telemetry-cost-audit/SKILL.md) before adding a
high-volume metric. Follow the project's privacy and analytics rules.

Rank money movement, data sync, and messages to users first. Report each
failure path with its current signal, what an operator sees, the missing signal
or action, and the runbook to write. Mark monitors and dashboards as proposals:
this audit reads the code, not the live alert configuration.
