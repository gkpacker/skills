# Rule shrink brief

Repository: `<repository root>`. Edit ONLY the rule files
assigned to you under `.claude/rules/`. Do not stage, commit, or touch any other file.
Do not run builds or tests. Other agents may edit other rules in parallel.

Input: the claim classification for your files in `.context/agent-text-audit/claims/` (the
`*.json` entries whose `path` matches).

For each assigned rule file:

1. Keep the YAML frontmatter exactly as it is.
2. Delete every claim classed `restates`, `history`, or `stale`. Before you delete a
   `restates` claim, confirm the evidence path really says it; if not, treat it as judgment.
3. For a claim classed `enforced`: open the named check and confirm it fails on a violation.
   If it does, delete the prose. Keep at most one line that names the check when its failure
   message alone would not tell an agent what to do.
4. For `enforceable` claims: keep them for now, compressed to one sentence (the main agent
   converts some into checks later and deletes the prose then).
5. For `judgment` claims: use the `compressed` wording when present, else keep the sentence.
6. Each rule keeps: a title, the invariants, one line of why (no incident timelines; a PR or
   incident id may stay only as a short citation), and its reference implementation pointers
   (module or test paths). Keep every backticked repository path that still exists; never
   invent a path. Use hyphens, never em dashes. Every markdown heading has a blank line before
   and after it.
7. If a whole rule becomes empty, leave only its title and a one-line pointer to the check
   that enforces it, and report it so the main agent can delete the file.

Final message (8 lines max): per file, bytes before and after, and the files that should be
deleted.
