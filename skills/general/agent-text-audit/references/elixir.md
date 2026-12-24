# Elixir notes for agent-text-audit

Read the skill first. Run commands from the repository root. `<skill-dir>` is this skill’s directory.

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

Use ExUnit source scans or Credo checks for enforceable rules. After reporting, remove only the experiment’s own ablation root and test databases. Check the exact run identifiers before cleanup.
