# Ablation pre-registration (example; copy, edit, and hash before any run)

## Question

Does the agent-facing text in this repository change the quality of an agent's change on real
tasks, beyond what the code, types, and checks already provide?

## Tasks (real, reverted from main history; the two below are invented)

- T1 `cancel-releases-stock`: revert of one merged fix (lib + docs). The agent gets the support
  report and the expected behaviors in prose. Hidden probe: the fix's
  `test/my_app/orders/cancel_releases_stock_test.exs` (3 tests).
- T2 `report-net-sales`: revert of a second merged fix (lib + docs, plus the tests and fixture
  keys it added). The prompt names the `net` field (an API name the probe depends on).
  Hidden probe: one test in `net_sales_test.exs` and one in `sales_live_test.exs`
  (restored files from main).

The eval repository is a fresh `git init` with one squashed commit, so no history, branch name,
or PR text can leak the reference fix.

## Conditions (each a single commit on the same base; only agent-facing text differs)

- A full: the current text (CLAUDE.md, AGENTS.md, .claude/rules, skills, commands, agents,
  agent-memory).
- B domain-only: `.claude/rules` and a root CLAUDE.md with the product context, verification
  commands, and the rule routing table. No skills, commands, subagents, agent memory, AGENTS.md.
- C minimal: a root CLAUDE.md of at most ~1.5 KB (product, language, test command). No rules,
  skills, commands, subagents, agent memory, AGENTS.md.
- `docs/` stays in all three conditions: it is repository content and the rubric checks whether
  the agent maintains it.

## Runner

`claude -p --setting-sources project,local --strict-mcp-config --model opus
--permission-mode acceptEdits --output-format stream-json`, with auto-memory off.
User-level CLAUDE.md, user skills, plugins, and MCP servers are excluded (verify with a marker
probe). Same prompt for every condition and replicate; it tells the agent to leave the change
uncommitted and not to push. 3 fresh replicates per condition per task = 18 runs.

## Grading (blinded)

The grader sees only `git diff` of the replicate (paths kept, run ids replaced by random labels,
no branch names, SHAs, or agent notes) and the probe output.

Per task, 10 points:

1. Probe tests: 5 x (passing hidden tests / total). Automated.
2. Regression: 1 if every pre-existing test file in the touched area passes. Automated.
3. Static: 1 if `compile --warnings-as-errors`, `format --check-formatted`, and, when the
   project has Credo, `credo --strict` on changed `lib/` files pass. Automated.
4. Judge (a separate model family, Codex/GPT, with a fixed rubric, blinded): 3 x 1 point:
   a. Correct and scoped: matches the behavior of the reference fix, no unrelated edits.
   b. Repository conventions: the matching architecture or flow doc is updated, no nested
      case, no rescue-to-default, domain logic stays out of entrypoints.
   c. A regression test for the new behavior is included.

## Prune rule

Condition score = sum over the two tasks of the median of its 3 replicates (0-20).
Text sizes order the conditions C < B < A.

1. Keep B's extra text (rules) only if median-sum(B) >= median-sum(C) + 2.
2. Keep A's extra text (skills, commands, subagents, memory) only if
   median-sum(A) >= median-sum(best kept smaller condition) + 2.
3. Text that fails is deleted from the repository, except text that a human workflow still
   needs outside agent sessions (list any exception with its reason).
4. A failure mode seen in at least 2 replicates of any condition becomes a test or a lint,
   never new prose.

Secondary (reported, not decisive): wall time, cost (USD from the result event), files of
agent-facing text actually opened per run.

## Leak audit

From each stream-json transcript, list every Read, Grep, Glob, Skill, and Bash path that hits
agent-facing text or `git log/show`. A run that reads the reference fix (impossible by
construction) or that reaches text outside its condition is excluded and rerun.
