---
name: error-contract-audit
description: Review Elixir error contracts. Trace returned errors, rollback reasons, exceptions, retries and translation to GraphQL, web and tools.
---

# Error Contracts Audit

Read AGENTS.md, CLAUDE.md and the applicable rules. Report by default. Edit only on an implementation request or in audit-tree apply mode. Narrow these starting points to the selected scope.

```sh
rg -n 'Repo\.(transaction|transact)|Repo\.rollback|Ecto\.Multi|rescue|:error,' lib
rg -n '@spec .*:error|action_fallback|put_flash\(\w+, :error' lib
```

Run the project's typespec audit when it has one. See [typespec-coverage-audit](../typespec-coverage-audit/SKILL.md) for missing specs.

1. Identify local errors in each branch including with fallthrough, invalid casts, stale records and repository failures. Follow transaction results through the facade and every surface that translates them. Verify authorization and idempotent replay.
2. Name closed error unions at their owner. Keep arbitrary external failures open only at pass-through boundaries and document why. Avoid redundant unions such as atom() | term(). Keep unexpected faults observable and raw provider messages private.
3. Exercise one representative success, one refusal without writes and a retry or partial failure. Compare result tags and units with the declared contract. Report unreachable branches separately and require production evidence before removal.

Report the owner, caller, evidence, impact, smallest justified change and regression proof. Separate verified findings from candidates and name any checks left to CI.
