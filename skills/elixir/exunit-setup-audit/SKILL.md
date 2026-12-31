---
name: exunit-setup-audit
description: "Find ExUnit setup that is written more than once or that bypasses the application. Covers private helpers copied across test files, repeated setup blocks, tests that start with the same lines, helpers that rebuild a production transition, and wrong or missing use of parameterize, named setups and tags."
---

# ExUnit Setup Audit

Read AGENTS.md, CLAUDE.md and the applicable project rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

Start from the syntax tree, not from names. The script compares normalized bodies, so `defp run/1` and `defp call/1` with one body are one group, and two helpers named `run` with different bodies are not.

```sh
elixir scripts/repeated_test_setup.exs --min-files 3 test
rg -n 'Repo\.(update|update_all|insert|delete)' test -g '*_test.exs'
rg -n 'parameterize:' test
```

The script prints three lists. Each group is a lead, not a finding.

| List | What it found | Usual owner |
|---|---|---|
| `helper` | A private function with the same arguments and body in several files | The case template, for a read of a library value (assigns, logs, a decoded response). A test support module named for the domain, for an action or a builder |
| `setup` | A `setup` block with the same body in several files | A named setup function in test support: `setup {MyApp.Test.Setup, :name}` |
| `prefix` | Four or more tests of one file that start with the same two statements | A `setup` for the `describe`, or a named setup |

1. For each group, read every caller. Record the defaults, the overrides, what is stored, the tenant, the clock, the mocks and the cleanup. Move a helper only when these match.
2. Look for a helper or a factory override that repeats a production write. A `Repo.update` in a test file, or an insert with `status`, a timestamp and a side row set by hand, often rebuilds a transition that a production function owns. Name that function. Keep the direct write when only time or an external system produces the state, when production still holds a state that it can no longer write, or when the production path is expensive and the test does not reason about the state.
3. Look for the ExUnit feature that the code rebuilds: a first line that every test repeats (a setup), a copied setup that differs by one value (a tag), a process started with `start_link` and stopped by hand (`start_supervised!`), a file path built by hand (`@tag :tmp_dir`), an `Application.put_env` with no `on_exit`.
4. Judge `parameterize`. Propose it when every test of a module repeats for each value of one dimension. Reject it when only some tests vary, when a test branches on the parameter, or when it multiplies an expensive setup.
5. Before you propose a move, search the test support modules and the factory: the owner often exists already and the copies never used it.

Do not report a helper with one caller, two bodies that differ in a default that matters, a `prefix` group whose first lines are the values that the tests assert on, or a setup that a `describe` already shares.

Report the group, its callers, the owner you propose, the contract differences you found, and what you did not read. Send a test that passes without checking to `exunit-assertion-audit`, doubles to `mocking-audit`, and factory mechanics to the project's test design skill.
