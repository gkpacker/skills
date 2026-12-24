---
name: domain-events-audit
description: Find business facts that are implicit in jobs, broadcasts, callbacks and analytics calls. Use when a write triggers effects in several contexts, a new reaction means editing the writer, two paths to the same fact trigger different effects, or to judge if a domain event is justified.
---

# Domain Events Audit

Read AGENTS.md, CLAUDE.md and the project's rules for writes, workers and processes. Report by default. Edit only on an implementation request or in audit-tree apply mode.

A domain event is a past-tense business fact that someone outside the write cares about: `InvoicePaid`, not `InvoiceRowUpdated`. This audit looks for facts and their reactions. It does not presume event sourcing, a bus or a new library. A direct call is the right design for one known reaction in the same operation.

## Inventory facts and reactions

```sh
rg -l 'PubSub\.broadcast|def broadcast' lib                      # publishers, and private copies of one
rg -l 'Oban\.insert|Job\.new\(' lib/<app>/<context>
rg -n '(defer|skip|suppress)_\w+|broadcast\?|notify\?' lib       # flags that turn a reaction off
rg -n 'def track_\w+|\.capture\(' lib                          # analytics emitters; then search their callers
rg -n 'crontab|Cron' config lib                                  # jobs that repair later
```

Work from the fact, not the mechanism. One row per fact:

| Business fact | Every write path that makes it true | Reactions (context, mechanism) | Sync or durable | Payload | Missing or different per path |
|---|---|---|---|---|---|

Include manual edits, imports, jobs, admin actions and AI tools as write paths, and count each provider sync as its own path. For a reaction that a path skips, check if a cron repairs it, and if that job can still see the fact (a deleted row, for example). The last column gives the best findings.

Then search in the other direction. For each reaction, list its callers, and check which producers of the fact are not among them.

Look for the echo that does nothing: a path clears or changes local state, and the provider's webhook for the same fact arrives later, no longer matches the row, and is ignored as stale. Every reaction that lives only in that webhook is lost.

## Judge

| Finding | Evidence | Repair |
|---|---|---|
| Uneven reactions | Path A notifies and invalidates; path B makes the same fact true and does not | One owner function for the fact, called by every path |
| Writer knows everyone | The writer names three or more other contexts, and each new reaction edits it | One named fact with a list of reactions beside its owner |
| Row event | `updated` with the whole struct; every consumer works out what happened | Name the fact and send ids and the values that changed |
| Lost reaction | A required reaction depends on a broadcast or a process that can die | A job inserted in the same transaction |
| Same fact, several names | The job, message and analytics event use different words | One name, from the domain language |
| Meaning in the consumer | A subscriber compares old and new state to infer the fact | Decide it at the write |
| Event without a consumer | Published, and nothing subscribes | Delete |

Prove uneven reactions with both paths traced to the end, and say if the difference is on purpose (a silent import, for example). Look for the decision in comments, tests, docs and the commit. Call it a bug when a user, a figure or a legal duty gets a wrong result, and a risk otherwise. State what you did to refute it. Check the order and repeats a consumer must tolerate.

Reject an event that turns a required step of one transaction into a delayed one, or that hides a simple call behind indirection. Use the lightest mechanism the project already has.

## Report

The fact table, a Mermaid flow for each finding, and repairs ranked by the user-visible effect of a missing reaction. State the facts you did not trace. Hand commit order to `post-commit-effects-audit`, repeats to `idempotency-audit`, and names to `domain-language-audit`.
