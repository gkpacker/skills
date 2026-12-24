# Elixir CI overhead

Use this when compilation, static analysis or coverage costs more than the tests. For the workflow graph, runner minutes and general cache keys use `ci-efficiency-audit`, when installed.

## Compare the right runs

A pull request job usually checks out a synthetic merge commit. Compare the trees of the two commits CI checked out, not only the branch heads. A new base, dependency set, runner or coverage mode breaks a timing comparison.

## Unexpected recompilation

- A checkout gives files new modification times. A fresh `mix.exs` can invalidate compiled modules even when its content did not change. Compare the content before you restore any time stamp, and never hide a real change.
- Extracting Gettext messages forces a compilation. Keep it in a separate build from static analysis.
- A cache called "dependencies" can hold application beams, and a broad `_build` archive can mix environments. Inspect the archive, not its name.
- Keep the Dialyzer PLT in its own cache. A fresh build can change generated code without a source change, so the number of changed modules alone does not prove a dependency problem.
- Read the restore log and the matched key before you change a cache version. The paths and the compression are part of a GitHub cache's identity.

Do not strip debug information, suppress warnings or change analysis settings to make a number smaller.

## Coverage

- Record coverage startup and export apart from ExUnit time. A small group of tests can spend more time there than in the tests.
- With partitions, export one snapshot per partition and merge them before you check the threshold:

```sh
MIX_TEST_PARTITION=1 mix test --partitions 2 --cover --export-coverage part-1
mix test.coverage   # after every snapshot is available
```

- When you change the coverage setup, compare the list of source files and executable lines, not only the percentage.

## Checks that run together

Independent checks can overlap only with separate builds and PLTs. Verify that a failure in either one fails the job.
