---
name: plan-project
description: "Turn an agreed scope into a project with outcome milestones, small tickets and a dependency graph, and create it in the tracker on request. Use to plan a project, break work into tickets or issues, or check whether a project or ticket is ready to start."
---

# Plan Project

Read AGENTS.md, CLAUDE.md and the project's tracker rules. They override this file. Read the spec and check the code for what is already built.

This skill works with any tracker. Before you plan, use [Work with any tracker](references/trackers.md) to find the one the project uses, map project, milestone, state, priority and estimate to its real fields, and relate the plan to existing tickets. For a list of audit findings, start with `plan-audit-fixes`.

If the scope has no testable criteria or contradicts itself, stop and name the decision it needs. Do not hide a missing decision inside a ticket.

One small, isolated change is one ticket. Create a project only when several tickets combine into one outcome.

## 1. Define the project

A project is ready to plan when its description has:

- the user problem and one measurable outcome;
- what is out of scope;
- the milestones, each with an exit condition;
- the dependency graph;
- a rollout and rollback plan;
- a way to validate it in a running environment.

Treat states as commitments. **Backlog** is uncommitted: do not add dates to make it look ready. **Planned** means the next six to eight weeks, with a lead, a priority, a target and estimates. **In progress** needs at least one assigned, unblocked, ready ticket. **Completed** means every ticket is closed and every exit condition passed.

## 2. Set milestones by outcome

Name a milestone after something a person can review, such as "Web pilot" or "Full rollout". Never name it after a team, layer, repository or phase.

- Milestone 1 ships a slice that real users can use, on the same data model and path as the final feature.
- Do not build something that a later milestone replaces. A production experiment is the exception: define its decision criteria, and create its cleanup ticket before it starts.
- When an external provider or another unknown could sink the plan, validate it first and block the rest on a written go decision. That milestone adds no production code.
- Review a milestone above five tickets or about 20 points, but do not split a coherent outcome only to meet the number.
- Every ticket in the project belongs to exactly one milestone.

## 3. Break it into tickets

Each ticket is one pull request that a person can review in one sitting.

- **Producer and first consumer ship together.** A column, an API field or a function lands in the ticket that uses it.
- **No foundation ticket full of future-use code.** The first consumer creates the module and later tickets extend it.
- **No separate test, translation or documentation tickets.** They are part of the work.
- **Cap the size.** Split above 5 points, or about 400 changed lines of real logic.
- **Risky new behavior includes its off switch.** A bug fix does not get a flag.
- **New features include their signal:** what to log or measure to know they work.
- **New personal data includes** its reason, retention and deletion path.

Use the project's template, or this one:

```markdown
## Context
<The problem this solves or what it enables.>

## Scope
<The behavior to build, and what is not part of this ticket.>

## Technical details
<Existing modules and patterns to follow, data or contract changes, risks.>

## Acceptance criteria
- [ ] <Specific, testable behavior>

## Validation
<How to reach the behavior, and the signal that shows it works.>
```

Write an imperative, specific title: "Add billing provider to users", not "Database changes". Cite only files you opened. Take the priority from the user or the spec.

## 4. Map the dependencies

Add a blocker only when a ticket cannot start or be verified without the other. Milestones group outcomes and blockers set the order; one does not replace the other. Use the relations in [Work with any tracker](references/trackers.md#4-relate-the-tickets) for parents, duplicates and related work, including tickets that already exist. Draw the graph:

```
A (2) --> B (3) --> D (3)
     \--> C (2) --/
```

## 5. Preview, then create

Show the project, milestones, tickets, estimates, graph, relations to existing tickets and any concept the tracker has no field for. Create them only when the user asks for creation and has seen this plan, or told you to skip the preview. Create the project, then its milestones, then blockers before the tickets they block. If a call fails or its result is unclear, check the tracker before you retry.

Finish with the links, total points, points per milestone, the critical path, what can run in parallel and the first ticket to start. Do not start it.

## Ready to start

A ticket is ready when it has an owner, an estimate within the cap, testable criteria, a validation path, no open blocker and, inside a project, one milestone. Report what is missing. Do not invent it.
