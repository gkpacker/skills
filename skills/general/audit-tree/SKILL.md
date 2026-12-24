---
name: audit-tree
description: Run the engineering audits as a native agent tree with selectable coordinator, auditor and implementer models. Use for a parallel audit campaign with optional implementation, shared ownership tracking and one integrated PR. The bundled launcher configures the root model, fast tier and concurrency before a Codex session starts.
---

# Audit Tree

Use one coordinator, one auditor per selected skill, and implementation children
for accepted findings. Keep model selection in the runtime, not only in prose.
When the `parallel-implementation` skill is installed, use it for
exclusive file ownership and integration. Otherwise the rules below are enough.

## Start the command

The launcher audits the repository of the current directory. From that
repository, run `scripts/launch.py` of this skill:

```sh
alias audit-tree='python3 <skill-dir>/scripts/launch.py'
audit-tree --apply --fast
```

Defaults: GPT-6 Astra coordinator and auditors, GPT-6 Sol implementers, high
reasoning. `--fast` requests fast for the whole native tree. Without it, the
session inherits the user's configured service tier; it does not force standard.
Fast changes the service tier, not reasoning or audit scope.

```sh
audit-tree --apply --fast --coordinator-model gpt-6-astra \
  --auditor-model gpt-6-astra --implementer-model gpt-6-sol \
  --reasoning high --implementation-reasoning high --max-agents 8 \
  --max-implementers 3 --scope lib/my_app/accounts
audit-tree --audit-only --fast --skills domain-boundary-audit,domain-contract-audit
audit-tree --audit-only --skills general
audit-tree --apply --fast --dry-run
audit-tree --list
```

`--dry-run` validates the installed model catalog and prints settings without
starting agents or writing run artifacts. `--list` shows the maintained
[engineering set](references/audits.json). This set includes audit lenses from
DDD, data access, entrypoints and tests. It excludes marketing, external account
operations, orchestration skills and recursive optimization campaigns.
Migration/authoring skills run in assessment mode during discovery.

`--skills` also takes a group: `general` for any stack, `elixir` for Elixir and
Phoenix specifics only. Use `general` outside Elixir and `all` (the default) for
both groups. Skip inapplicable technologies and record why in the report.

The full set, or a group, skips a skill that is not installed and lists it in `not_installed`
in the manifest; report those lenses as not audited. A repository's own copy of a
skill wins over the one installed beside this skill.

The launcher needs Codex CLI. In Claude Code, invoke this skill in the session:
use its native subagents, take the lenses from the engineering set, write the same
artifacts under `.context/audit-tree/<run-id>/`, and default to audit-only mode.
With no manifest, take scope, mode and limits from the user's request and record them there.

The launcher starts a new interactive Codex root in the current workspace.
It does not change the model of the calling session or create other
workspaces. Native subagents belong to that CLI session. Invoking this skill in
an existing session cannot switch its root model or service tier: use the
launcher when those differ, and never claim a prompt changed runtime settings.

Read `AGENTS.md`, `CLAUDE.md` and the required rules. Read the run's
`manifest.json` and `initial-status.txt`. Preserve the selected branch and
concurrent work. No findings are approved merely because a skill names a smell.

## Tree and scheduling

```mermaid
flowchart TD
    C[Coordinator] -->|one lens each| A1[Auditor A]
    C --> A2[Auditor B]
    A1 -->|report| R[Reconciled findings and file ownership]
    A2 -->|report| R
    R -->|apply mode: grant one unit| A1
    A1 -->|spawns| I1[Implementer]
    I1 -->|result| A1
    A1 -->|reviewed unit| V[Coordinator: integrated checks and one PR]
```

Implementation nodes are children of their owning auditor; the coordinator
grants work but does not become their runtime parent. One finding has one
implementation owner even when several audits discover it.

Record `tree.md` with task ID, parent ID, skill, actual agent ID, requested and
observed model/effort, state, findings, owned paths, dependencies and validation.
Keep requested tier distinct from observed runtime tier. An unavailable or
unobservable setting must be reported, never silently replaced or called verified.

Cap all open child threads, including grandchildren, at `max_agents`. Cap
simultaneous implementation children separately at `max_implementers`. Reserve
a slot for an implementation child when dispatching its owning auditor. The
runtime may impose a lower ceiling; queue work and report the effective limit.
Release finished threads through supported runtime controls when slots are needed.
Retain their IDs and artifacts; re-create a reviewer with that evidence if necessary.
Do not let idle parents occupy every slot while all wait to spawn children.

Use native delegation tools. Explicit model/effort overrides require the
runtime's supported fresh-context mode, with a complete brief and artifact paths.
The configured default child model is the auditor model. Every auditor spawn
explicitly selects `models.auditor` and its reasoning effort with a fresh context;
do not use a full-history fork that inherits a different coordinator model.
Every implementation spawn explicitly selects `models.implementer` and its effort.
No worker launches additional agents without the root's slot and ownership grant.

## Discovery

Dispatch one auditor for every selected skill, with the selected scope and its
audit lens. Reads may overlap. Each auditor reads the complete owning skill and
its needed references, traces real callers, and produces a report under this
run's `audits/<skill>.md`. These report paths are their only write ownership.
Do not start source edits until all discovery reports are reconciled.

Each report contains evidence paths, a concrete failure or ownership conflict,
affected behavior, confidence, proposed repair, candidate files, dependencies,
compatibility constraints and validation. Separate defects, missing evidence,
design alternatives and not-applicable scope. Missing evidence is not a clean audit.
Give every auditor the path of [safe-refactor.md](references/safe-refactor.md). A
proposal to move, merge, split or rewrite code includes its test table: each
function it changes, the test that protects it and the test to add first.
Auditors do not run competing builds, benchmarks, formatters or database checks.
They request bounded checks from the coordinator. Existing test reports may be read.

The coordinator groups duplicate findings by the behavior and source owner,
resolves contradictory advice, and records a disposition for every finding.
For domain splits, establish vocabulary, invariants and transaction ownership
before moving callers. Do not hide an oversized facade behind more delegates.
For tests, preserve independent proof; similarity alone does not permit deletion.

For local runtime evidence, the coordinator follows the measurement protocol of
`runtime-regression-audit` or the project's own.
Share one verified server, serialize measurements and give auditors only
sanitized results. A dry run validates selection, not the measurements.

Write the consolidated findings to `findings.md` in the run directory, with these
sections:

1. **Wrong today:** defects, each with a failing input and every affected copy.
2. **What centralizing helps:** one row per proposed owner, with the defects from
   section 1 it covers, the places to fix today and after, and whether to fix or
   centralize first. A defect that no owner helps stays in section 1 only.
3. **Refactors with the same behavior:** the other structural proposals.
4. **Test protection:** the merged test tables. List functions with a proposed
   refactor first, then other public functions in scope with no protecting test.
   The second list comes from `test-audit`; without it, say that only refactor
   candidates were checked. State which functions were not checked.
5. **Decisions and missing evidence:** copies that disagree with no known right
   answer, unproven findings and audits that did not run.

In audit-only mode, return the consolidated findings and stop without source
edits, commits, pushes or PR creation. The launcher itself defaults to this mode.
To turn the findings into tickets, suggest `plan-audit-fixes`, when installed.

## Implementation

In apply mode, the invocation authorizes confirmed in-scope repairs and normal
repository delivery. Do not ask again for permission to perform those repairs.
Keep unresolved product policy, destructive data operations, production actions,
merge and deployment outside this authorization. Continue independent repairs
when a particular finding needs a user decision.

Build an acyclic dependency graph and an exclusive file ownership table before
dispatch. Resolve symlinks and path aliases. Give shared fixtures, registries,
generated files and integration edits one owner. A worker requests additional
paths before writing them. Never overwrite concurrent edits from the initial
status or later activity; coordinate that ownership separately.

The root grants an implementation unit to one auditor. That auditor spawns the
selected implementation model with concrete acceptance criteria, evidence,
preserved contracts, owned paths, dependencies, test requirements and a stop
condition. The child changes only those files and reports the result to its
auditor. It does not stage, commit, push, publish, format the repository or run
builds independently in the shared checkout. The root owns those operations.

Follow the order in [safe-refactor.md](references/safe-refactor.md). For a refactor,
the child first adds the missing tests; the root runs them on the unchanged code
before it grants the source edit. For a defect, the root runs the regression test
before the fix and records the failure. The root serializes these focused runs and
pauses other edits that could affect them. A unit without this evidence is not accepted.

The owning auditor reviews the diff against its finding and the other affected
audit lenses. It reports accepted, needs repair, or blocked with evidence.
Send bounded repairs to the same owner. No new speculative audit cycle is
required after the original findings and any regressions they introduce are settled.

## Integration and completion

Freeze source edits before integrated checks. Follow the project's `AGENTS.md` and
`CLAUDE.md` for validation, test auditing, documentation and publication.
One checkout has one active build/check process, even with many model agents.
Local host check limits remain separate from `max_agents`. CI owns the full suite.

The root verifies the integrated diff, checks every accepted finding's evidence,
and publishes one non-draft PR on the existing feature branch. Preserve other
sessions' changes. Report publication blockers without bypassing hooks.
Keep review and CI monitoring outside this command unless separately requested.

The PR description lists every behavior change with before, after, why it was
wrong, what was fixed and its regression test. It also names the refactors with
no intended behavior change and the tests that ran before and after them.

Return the run path and tree, every skill's disposition, changed files, checks,
requested versus observed model/tier settings, remaining decisions and PR URL.
Distinguish audited, implemented, reviewed and verified states. A successful
agent exit or model-catalog match does not prove the audit or repair is complete.
