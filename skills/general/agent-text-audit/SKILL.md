---
name: agent-text-audit
description: Review agent instructions, rules, skills and docs for redundant context. Use for pruning proposals, enforceable checks or measuring the effect of instructions with blinded ablation.
---

# Agent text audit

Text an agent reads costs context in every session that loads it. Keep only what no check can enforce and what a measured ablation shows helps. Work in `.context/agent-text-audit/`, ignored by git; nothing there is committed.

Report by default. Only change tracked files on an implementation request or in audit-tree apply mode.

Read AGENTS.md, CLAUDE.md, and the applicable rules first. Run all commands from the repository root; `<skill-dir>` is this skill's directory.

## 1. Inventory and usage

1. `python3 -I <skill-dir>/scripts/inventory.py .context/agent-text-audit/inventory.json` lists every file, its bytes, and how it loads (always, scoped, on invoke, on demand).
2. Where authorized, `python3 -I <skill-dir>/scripts/mine_transcripts.py <inventory.json> <usage.json>` counts Claude sessions of this repository and its worktrees that opened each file (`--match REGEX` adds deleted checkouts). Record missing usage data for other agents or unavailable histories. A zero in one agent's logs cannot establish that a skill is unused.
3. Classify every claim with parallel subagents, one group each (always-on, scoped rules, skills, docs). Give each the brief in `references/classification-brief.md`. Classes: restates, enforced, enforceable, judgment, stale, history.

## 2. Plan checks and removals

Propose the following changes first. Apply only when authorized.

- Convert `enforceable` claims to the cheapest check: a source scan alongside architecture tests, a lint rule, or a pre-tool hook for shell commands (pin its blocked list with a test). A widely violated pattern gets a shrink-only baseline.
- Delete `restates`, `enforced`, `history`, and `stale` prose. Shrink rules with the brief in `references/shrink-brief.md`.
- Before you delete a file, grep the whole repository for its path: code comments, tests, skills, and commands may cite it. A cited file stays, or moves to the project's docs directory with every reference updated.
- Vendored skills in `skills-lock.json` are upstream text: do not edit or delete them without the user.
- The project's checks on agent text, when it has them, must pass after every edit.

## 3. Blinded ablation

Use an authorized experiment to measure usefulness. When an experiment is unavailable, mark impact unmeasured and keep judgment calls provisional.

1. Choose merged fixes with hidden tests. Prepare isolated snapshots without the fixes, hidden tests or history. Define the task in terms of observable behavior.
2. Adapt `references/preregistration-example.md` to the project. Fix the conditions, rubric, replicate count and pruning rule before running. Keep the model, tools, code and task constant. Change only the instructions. Verify equal non-text trees and check which instructions actually load.
3. Use the project's isolated test runner to score hidden behavior and normal checks. Blind the reviewer to each condition and calibrate on the reference fix. Record failed runs and deviations. Clean up only resources created for this experiment.
4. The bundled automated runner and sample tasks target Mix and ExUnit. For that workflow see the [Elixir notes](references/elixir.md).

## 4. Report and act

- Report the scorecard, the files no run opened, where text helped or hurt, cost and time per condition, and every protocol deviation.
- Apply the pre-registered prune rule. Name the workflows the tasks never exercised (for example PR publication, UI, support); the ablation says nothing about their text.
- Propose a regression test at the owning boundary for each recurring failure.
