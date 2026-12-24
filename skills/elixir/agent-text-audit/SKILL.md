---
name: agent-text-audit
description: Audit agent-facing text (CLAUDE.md, AGENTS.md, rules, skills, commands, subagents, docs), turn every enforceable claim into a test, lint, or hook, then prove with a pre-registered blinded ablation which remaining text earns its context. Use when the user asks to audit, prune, or measure instructions, rules, skills, or context bloat.
---

# Agent text audit

Text an agent reads costs context in every session that loads it. Keep only what no check can enforce and what a measured ablation shows helps. Work in `.context/agent-text-audit/`, ignored by git; nothing there is committed.

Read AGENTS.md, CLAUDE.md, and the applicable rules first. Run all commands from the repository root; `<skill-dir>` is this skill's directory.

## 1. Inventory and usage

1. `python3 -I <skill-dir>/scripts/inventory.py .context/agent-text-audit/inventory.json` lists every file, its bytes, and how it loads (always, scoped, on invoke, on demand).
2. `python3 -I <skill-dir>/scripts/mine_transcripts.py <inventory.json> <usage.json>` counts real Claude sessions of this repository and its worktrees that opened each file (`--match REGEX` adds deleted checkouts). Also search Codex sessions (`~/.codex/sessions`, `~/.codex/archived_sessions`) for the skill names before you call a skill unused: some skills run only there.
3. Classify every claim with parallel subagents, one group each (always-on, scoped rules, skills, docs). Give each the brief in `references/classification-brief.md`. Classes: restates, enforced, enforceable, judgment, stale, history.

## 2. Enforce, then prune

- Convert `enforceable` claims to the cheapest check: an ExUnit source scan next to the project's architecture tests, a Credo check, or a pre-tool hook for shell commands (pin its blocked list with a test). A widely violated pattern gets a shrink-only baseline.
- Delete `restates`, `enforced`, `history`, and `stale` prose. Shrink rules with the brief in `references/shrink-brief.md`.
- Before you delete a file, grep the whole repository for its path: code comments, tests, skills, and commands may cite it. A cited file stays, or moves to the project's docs directory with every reference updated.
- Vendored skills in `skills-lock.json` are upstream text: do not edit or delete them without the user.
- The project's checks on agent text, when it has them, must pass after every edit.

## 3. Blinded ablation

1. Pick 1 to 2 real merged fixes with hidden tests. Write a `tasks.json` like `references/example-tasks.json` and a prompt per task that states the behavior, not the fix.
2. Copy `references/preregistration-example.md`, fix the conditions, rubric, and prune rule, and record its `shasum -a 256` before any run.
3. Edit `conditions/` so A, B, and C differ only in the text under test. Write C's root file for this project (start from `conditions/C.CLAUDE.md`) and pass it with `--minimal`. Read the diff B makes to CLAUDE.md, and edit the judge rubric to the project's conventions.
4. Run, from the repository root:

```sh
S=<skill-dir>/scripts/ablation.py
python3 -I $S setup --tasks tasks.json --root ~/ablation
python3 -I $S run   --tasks tasks.json --root ~/ablation --par 4 --minimal .context/agent-text-audit/C.CLAUDE.md
python3 -I $S judge --tasks tasks.json --root ~/ablation
python3 -I $S score --tasks tasks.json --root ~/ablation
```

- The runner needs `claude`, `codex`, `timeout`, and a JUnit report: add JUnitFormatter to the test formatters with `report_dir: "_build/test"`, `report_file: "junit-report.xml"`, `include_filename?: true`, and `include_file_line?: true` (or pass `--report`). The test database name must include `MIX_TEST_PARTITION`; `--mix` names a wrapper script if the project needs one.
- `setup` reverts each fix, keeps the hidden tests outside the tree, and compiles once; replicates are copies (APFS clones on macOS) with a single commit, so no history leaks the fix.
- Runs use `claude -p --setting-sources project,local --strict-mcp-config` with auto-memory off. Check that the non-text tree hash is equal across conditions.
- Run a manipulation check before trusting results: in one replicate per condition, ask a cheap model which instruction titles it sees after reading one `lib/` file. The stream-json transcript does not show injected context.
- The judge is Codex (another model family) on blinded diffs with `references/judge-rubric.md`. Calibrate it on the reference diff first.

## 4. Report and act

- Report the scorecard, the files no run opened, where text helped or hurt, cost and time per condition, and every protocol deviation.
- Apply the pre-registered prune rule. Name the workflows the tasks never exercised (for example PR publication, UI, support); the ablation says nothing about their text.
- A failure mode in 2 or more replicates becomes a test in the owning test file, never new prose.
- When the report is done, delete the ablation root (each base holds a full build) and drop the test databases whose names contain `_abl_`.
