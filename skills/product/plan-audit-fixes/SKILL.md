---
name: plan-audit-fixes
description: "Turn audit findings into a short, ordered set of tickets: verify, merge duplicates, group by cause, decide what to fix and relate them to existing work. Use after a code audit, audit-tree run, security review or any list of findings."
---

# Plan Audit Fixes

An audit reports what is wrong. This skill decides what is worth fixing and turns that into tickets. A finding is not a ticket: many findings become one ticket, and some become none.

## 1. Collect

Read AGENTS.md, CLAUDE.md and the reports the user named. For an `audit-tree` run, start with its consolidated findings, then `.context/audit-tree/<run-id>/audits/`. If there are several runs, use the latest and say which one. Keep a reference for each finding: the audit, its title and its location.

List the audits that did not run or found no evidence. They are not clean results.

## 2. Verify

Check each finding against the current code. The code may have changed since the audit. Classify it:

- **Confirmed:** you can trace the failure, or the report proves it.
- **Unproven:** plausible, with missing evidence. Name the smallest check that would settle it.
- **Outdated:** already fixed or no longer reachable.
- **Preference:** a design alternative with no failure behind it.

Do not raise the severity an audit gave without new evidence.

## 3. Group by cause

Merge findings that one change would fix, even when they come from different audits. Keep apart findings that only share a file or a category. Do not make one ticket per audit, or one large "fix audit findings" ticket.

When two audits give opposite advice, name the conflict and recommend one.

## 4. Decide

| Decision | When |
|---|---|
| **Fix now** | Confirmed, and it can expose or lose data, bypass a permission, charge or report a wrong amount, or break what users depend on |
| **Plan** | Confirmed, with a cost you can name: who it affects, how often, or which next work it slows |
| **Investigate** | Unproven, but serious if true. The ticket ends in a written answer, not in a fix |
| **Attach** | Small, and it belongs to code that a planned ticket will change anyway |
| **Drop** | Outdated, a preference, or a cost nobody can name |

A long list of findings usually means a short list of tickets. Take a position on each group and give the reason. Ask the user only when the choice depends on product policy or accepted risk.

## 5. Write the tickets

Map the concepts to the project's tracker and search it for existing work, as described in [Work with any tracker](../plan-project/references/trackers.md). When a ticket already covers the problem, propose an update with the new evidence instead of a new ticket.

Follow the ticket rules in [plan-project](../plan-project/SKILL.md). For a ticket that comes from an audit, also include:

- **Problem:** the wrong behavior and who it affects, not the name of the principle it breaks;
- **Evidence:** the locations, the scenario that fails and the source finding;
- **What must not change:** the contracts the fix has to preserve;
- **Acceptance criteria:** a regression test that fails before the fix.

Order the work by risk, then by dependency. A fix that others build on comes first only when they cannot be done without it. Use separate tickets, not a project, unless they lead to one outcome that someone can check. In that case, use `plan-project` for the project and its milestones.

A finding that changes what the product does needs a decision first. Send it to `write-spec`.

Do not describe an exploitable security problem in a public tracker. Use the project's private channel, or ask the user for one.

## 6. Preview, then create

Show:

| Ticket | Source findings | Decision | Priority | Estimate | Relation to other work |
|---|---|---|---|---|---|

Then list what you dropped and why, what is still unproven, and the audits that did not run. Every finding appears once in the ticket table or in one of these lists.

Create or update tickets only when the user asks and has seen this preview, or told you to skip it. Finish with the links and the first ticket to start. Do not start it.
