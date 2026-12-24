# Work with any tracker

The product skills use neutral terms. Map them to the tracker the project uses before you read, compare or create anything.

## 1. Find the tracker

Look in this order and stop when the answer is clear:

1. what the user said;
2. AGENTS.md, CLAUDE.md and the contributing docs;
3. issue keys and links in recent commits, branches and pull requests;
4. the tracker tools, connectors or CLIs available in this session.

An available tool does not prove that the project uses it. If two trackers fit, ask which one owns this work. If there is none, or you cannot reach it, deliver the plan as Markdown and say so.

## 2. Read its real setup

Names and fields differ between workspaces of the same product. Read the actual teams or projects, issue types, states, fields, required fields, labels, estimate scale and link types. Then open two or three recent, well-kept tickets and copy how the team uses them. Do not trust the table below over what you read.

## 3. Map the concepts

Common starting points:

| Concept | Linear | Jira | GitHub | Without an equivalent |
|---|---|---|---|---|
| Project | Project | Epic, or the team's own level | Parent issue or Project | Parent ticket with the plan in its description |
| Milestone | Project milestone | Version, or the team's own field | Milestone | A label, or a section in the parent ticket |
| Ticket | Issue | Story, task or bug | Issue | - |
| Smaller part of a ticket | Sub-issue | Subtask | Sub-issue | Checklist |
| State | Workflow state | Status, changed through a transition | Open or closed, plus a Project field | A label |
| Priority | Priority | Priority | Project field or label | A line in the description |
| Estimate | Estimate | Story points or time | Project field or label | A line in the description |
| Kind of work | Label | Issue type | Issue type or label | A label |
| Owner | Assignee, or project lead | Assignee | Assignee | - |

For another tracker, fill in the same rows from what it offers.

- Match by meaning, not by name. A Jira "project" is usually a container for a whole team, not one outcome.
- Map states by what they promise: uncommitted, committed, active, in review, done, canceled.
- Convert estimates to the team's scale. Do not write points into a field that holds hours. When the team has estimates turned off, use the last column.
- Reuse existing labels and fields. Do not create a label, field, state or type unless the user agrees.
- When a concept has no equivalent, use the last column and say so in the preview.

Show the mapping in the preview when a concept is missing or the match is not obvious.

## 4. Relate the tickets

Search open and recently closed tickets by behavior, file, module and error, not only by title. Keep it cheap: run one or two searches per planned ticket, ask only for id, title and state, and open only the likely matches. Then choose the relation:

| Situation | Relation |
|---|---|
| B cannot start or be verified before A | A blocks B. Check the direction after you create it |
| B is a part of A's outcome | A is the parent of B |
| Same problem, same fix | Duplicate. Update the existing ticket instead of creating one |
| Same cause, separate fixes | Related, with the shared cause named in both |
| A closed ticket's problem came back | New ticket related to the old one, or reopen it if the team does that |
| They only touch the same file | No relation. Mention the possible conflict in the plan |

When the tracker has no such link type, write "Blocked by <link>" or "Related to <link>" in the description. Do not add a relation only because two tickets look alike.

## 5. Write safely

- Change the tracker only when the user asked for it. Leave tickets that already exist unchanged, except for the updates shown in the preview.
- Keep a list of each planned ticket and the id it received. After a failure or an unclear result, search before you retry.
- Read one created ticket back and check its fields, parent and links before you create the rest.
- Check who can see the tracker. Do not write secrets, customer data or the details of an exploitable security problem in a public one.
