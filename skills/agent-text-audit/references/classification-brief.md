# Claim classification brief

Repository: `<repository root>` (Elixir/Phoenix app).
Goal: decide which agent-facing prose can be deleted because code, types, or a check already
says it, which can become an automated check, and which is irreducible judgment.

You are READ-ONLY on the repository. Write exactly one output file (path given in your task).
Do not edit, stage, or commit anything else. Do not run mix, tests, or the dev server.

## Inputs

- Your file list: one repository-relative path per line (path given in your task).
- `.context/agent-text-audit/usage.json` (from `scripts/mine_transcripts.py`): `files[path].sessions` = how many of the `sessions` real
  agent sessions on this machine opened that file (`sessions_60d` = last 60 days). Always-on and path-scoped rules are injected
  automatically, so a zero there means nothing; for skills, references, and docs, zero means
  no agent opened it.
- Existing checks to compare against: architecture and guard tests
  (`rg -l 'File\.read|Path\.wildcard' test`), `.credo.exs`, `lib/mix/tasks/`, `.githooks/`,
  `.claude/hooks/`, `bin/`, `.github/workflows/`. Skip any that the project does not have.

## Classes for each claim

A claim is one instruction or one asserted fact.

- `restates` - the code, a type, a moduledoc, a schema, or a generated file already says it,
  or another text file already says it (duplicate). Delete.
- `enforced` - an existing test, Credo check, compiler/Boundary config, Dialyzer, Sobelow,
  hook, or CI step already fails when the claim is violated. Name the check (file path).
  Delete the prose (keep at most a one-line pointer if the failure message alone is unclear).
- `enforceable` - a grep/AST/test/Credo check could detect a violation with low false
  positives. Give a concrete check design: target files, the forbidden or required pattern,
  and the known exceptions. Prefer the cheapest form: an ExUnit source-scan guard, matching
  the style and location of the project's existing guards.
- `judgment` - no tool can detect it reliably; it needs design judgment. Mark `concise: true`
  if it is already at most about 2 lines, else propose the compressed wording (one or two
  sentences).
- `stale` - the claim names a file, module, function, flag, or path that no longer exists.
  Verify with a search before you say so.
- `history` - incident timelines, PR numbers as narrative, dates, benchmarks, or
  one-off reports that do not instruct future work. (A PR number cited as the reason for a
  rule is history; a reference implementation pointer is not.)

For large files (skill references, docs over ~15 KB) you may classify at section level instead
of sentence level. Spend effort in proportion to how often the text is loaded: always-on text
gets per-claim detail; never-opened references get a file-level verdict.

## Output (JSON, one file)

```json
{
  "group": "<name>",
  "files": [
    {
      "path": "...",
      "bytes": 1234,
      "sessions": 0,
      "verdict": "keep | shrink | delete | convert-then-delete | merge-into:<path>",
      "kept_bytes_estimate": 300,
      "claims": [
        {"claim": "<<=20 words>", "class": "restates|enforced|enforceable|judgment|stale|history",
         "evidence": "<check path, code path, or duplicate path>",
         "check_design": "<only for enforceable>",
         "compressed": "<only for judgment that is not concise>"}
      ]
    }
  ],
  "top_enforceable": [
    {"rule_paths": ["..."], "check_design": "...", "confidence": "high|medium",
     "estimated_false_positives": "<what the current code would flag>"}
  ]
}
```

Rank `top_enforceable` by how much prose a check lets us delete times how confident you are.
Verify every `enforced` claim by reading the check, and every `stale` claim by searching.
Report only what you verified. Final message: 5 lines max with counts per class and the
output path.
