---
name: plan-audit-fixes
description: "Turn audit findings into a short, ordered set of tickets: verify, merge duplicates, group by cause, decide what to fix and relate them to existing work. Use after a code audit, audit-tree run, security review or any list of findings."
---

# Plan Audit Fixes

An audit reports what is wrong. This skill decides what is worth fixing and turns that into tickets. A finding is not a ticket: many findings become one ticket, and some become none.

## 1. Collect

Read AGENTS.md, CLAUDE.md and the reports the user named. For an `audit-tree` run, start with its consolidated findings (`findings.md` in the run directory), then `.context/audit-tree/<run-id>/audits/`. Without a consolidated file, read the reports one by one. If there are several runs, use the latest and say which one. Keep a reference for each finding: the audit, its title and its location.

List the selected audits that did not run or found no evidence, using the run's `manifest.json`. They are not clean results. Without a manifest, say which audits you have and do not list the rest of the catalog.

## 2. Verify

Check each finding against the current code. The code may have changed since the audit. Classify it:

- **Confirmed:** you can trace the failure, or the report proves it.
- **Confirmed with an assumption:** the path in the code is certain, but the harm depends on something outside it, such as how a provider behaves. State the assumption and make checking it the first step of the ticket.
- **Unproven:** plausible, with missing evidence. Name the smallest check that would settle it.
- **Outdated:** already fixed or no longer reachable.
- **Preference:** a design alternative with no failure behind it.

Do not raise the severity an audit gave without new evidence.

## 3. Group by cause

Merge findings that one change would fix, even when they come from different audits. Keep apart findings that only share a file or a category. Do not make one ticket per audit, or one large "fix audit findings" ticket.

Split a finding that needs two separate fixes, and name the parts (E6a, E6b).

Keep a defect and the refactor that would make it easier to fix as separate findings, and link them. When several copies share the defect, count the places to fix today and after centralizing. Fix first when the harm is happening now or the refactor is large or uncertain. Centralize first, then fix once, when the harm can wait and tests protect the move. Say which copies keep the defect until then.

When two audits give opposite advice, name the conflict and recommend one. Check also whether the fix for one finding makes another worse. If it does, order the tickets or merge them.

## 4. Decide

| Decision | When |
|---|---|
| **Fix now** | Confirmed, and it can expose or lose data, bypass a permission, charge or report a wrong amount, or break what users depend on |
| **Plan** | Confirmed, with a cost you can name: who it affects, how often, or which next work it slows |
| **Investigate** | Unproven, but serious if true. The ticket ends in a written answer, not in a fix |
| **Attach** | Small, and it belongs to code that another ticket will change anyway. An unproven one stays marked as unproven inside that ticket |
| **Drop** | Outdated, a preference, or a cost nobody can name |

A long list of findings usually means a short list of tickets. Take a position on each group and give the reason. When the choice depends on product policy or accepted risk, keep the decision, mark it "needs a decision" and put the question in the preview with your recommended answer.

## 5. Write the tickets

Map the concepts to the project's tracker and search it for existing work, as described in [Work with any tracker](../plan-project/references/trackers.md). When a ticket already covers the problem, propose an update with the new evidence instead of a new ticket.

Follow the size and split rules in [plan-project](../plan-project/SKILL.md). Write in the language of the team's recent tickets. Use the project's template, or this one instead of the one in `plan-project`:

```markdown
## Problem
<The wrong behavior and who it affects, not the name of the principle it breaks.>

## Evidence
<The locations, the scenario that fails, the source findings and any assumption still to check.>

## Fix
<The smallest repair, and what is not part of this ticket.>

## Must not change
<The contracts the fix has to preserve.>

## Acceptance criteria
- [ ] <For a defect: a regression test that fails before the fix and passes after>
- [ ] <For a refactor: tests of each changed function that pass before and after, with the missing ones added first>
- [ ] <The PR explains each behavior change: before, after, why it was wrong and what was fixed>

## Validation
<How to reproduce it, and the signal that shows it works.>
```

Set the priority from the audit's severity. If the audit gives none, use high for "fix now", and medium or low for "plan", by how many people it reaches. Use urgent only for harm that is happening now. Say that you derived it.

Order the work by risk, then by dependency. A fix that others build on comes first only when they cannot be done without it. Group the tickets the way the team groups earlier audit work. Without a convention, use separate tickets, not a project, unless they lead to one outcome that someone can check. In that case, use `plan-project` for the project and its milestones.

A finding whose fix changes what users see or can do needs a spec first. Send it to `write-spec`. A single open question does not: ask it in the preview.

Do not describe an exploitable security problem in a public tracker. Use the project's private channel, or ask the user for one.

## 6. Preview, then create

Show:

| Ticket | Source findings | Decision | Priority | Estimate | Relation to other work |
|---|---|---|---|---|---|

Then list what you dropped and why, what is still unproven, the decisions you need and the audits that did not run. Every finding, or each part of a split one, has one place: a ticket or a list. Put the full ticket text after the table, or in a file when it is long.

Create or update tickets only when the user asks and has seen this preview, or told you to skip it. Finish with the links and the first ticket to start. Do not start it.
