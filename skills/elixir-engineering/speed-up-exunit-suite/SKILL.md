---
name: speed-up-exunit-suite
description: "Make an ExUnit suite faster and more stable without losing coverage: profile, change one cause, verify and repeat until a plateau. Use to speed up slow Elixir tests, split large test modules, raise async coverage or repair flaky tests in a loop."
---

# Speed Up an ExUnit Suite

Optimize elapsed CI time and signal, not the number of tests. This skill changes tests. For a report without changes use `test-performance-audit`, `ci-efficiency-audit` or `flaky-test-audit`, when installed.

Read AGENTS.md, CLAUDE.md, `config/test.exs`, `test/test_helper.exs`, `mix.exs` and the CI test job. The project's test commands replace the plain `mix` commands here. Before you change a test, follow `design-elixir-tests`, when installed.

## Limits

- Work on the files the user named. Without a scope, choose small groups from CI reports.
- Do not run the full suite locally, repeat it or run it with `--slowest` unless the user agrees.
- Do not upgrade the stack, change the CI topology, disable a check or add production configuration only to make tests faster. Report those options separately.
- Never reset a development, production or another workspace's database.
- Keep a ledger in an ignored directory such as `.context/`: baseline commit, commands, seeds, counts, skips, durations and a decision for each candidate (improved, retained, no measured gain or blocked).

## 1. Measure

Prefer the JUnit report of a successful CI run, because it keeps the parallel execution. The script ranks modules and tests:

```sh
node <skill-dir>/scripts/junit_timings.mjs path/to/junit-report.xml --limit 20
```

Then profile only the candidate files:

```sh
mix test path/to/candidate_test.exs --slowest 20 --seed 4242
mix test path/to/candidate_test.exs --slowest-modules 10 --seed 4242
```

- `--slowest` and `--trace` run tests serially. They diagnose; they are not a benchmark of parallel CI time.
- Keep four durations apart: the whole job, the test command, ExUnit execution and coverage startup or export. Summed test durations overlap and are not elapsed time.
- Divide the summed time of the async modules by the async time in ExUnit's `Finished in` line. Near `max_cases`, the slots are full and more async modules add no parallelism. Far below it, look for one long module or contention.
- A large count of `async: false` files does not prove they cost the most. Read the sync time first.
- `render_async` timeouts are upper bounds, not waits.
- For suspected database contention, compare `query_time` and `queue_time` from Repo telemetry at normal concurrency and at `--max-cases 1`, with the same seed. Inserts that are slow only in parallel, on the same unique key, point to the fixture.

When compilation, analysis or coverage dominates, read [Elixir CI overhead](references/ci-overhead.md).

## 2. Change one cause

Prefer, in order:

1. Split a dominant module at `describe` boundaries, one module per file, so ExUnit can run the parts in parallel.
2. Remove shared setup from tests that do not need it, and the database from pure tests.
3. Make a module async after you check its rows, named processes, application env, clock, files, mocks and external services. If it conflicts only with known modules, use `async: true, group: :resource` (ExUnit 1.18+) for every module that touches the resource. Keep `async: false` for state any test can see, such as the Logger level or global mocks.
4. Use the smallest valid fixture. `insert_list` runs one insert per record.
5. Replace sleeps and polling with messages, monitors or an explicit clock.
6. Test a batch size at the service that owns it, with in-memory changesets, not with hundreds of rows in a coordinator test.
7. Move repeated domain cases out of LiveView tests to the service that owns the decision. Keep one success and one error path per event.
8. Merge tests only when the production path, input branch, boundary, side effects and failure check are the same.
9. Partition CI only after the dominant modules are split. Each partition owns its database, and coverage is merged before the threshold is checked.

Do not mock the boundary a test exists to verify. Do not trade tenant isolation, authorization, API compatibility, incident regressions or error paths for speed.

## 3. Verify

1. Take at least three samples before and after, with the same command, seed, scope, concurrency and coverage mode. Record the median and the range. Do not discard a slow sample.
2. Run all affected modules together, with the fixed seed and with a random one.
3. Compare test names, assertions, counts and skips with the source, including tests that arrived from the main branch.
4. Undo a performance-only change that shows no gain. Keep an independent quality improvement and label it as one.
5. Run the project's checks. CI accepts the result.

## 4. Repair flaky tests

Fix an intermittent failure before you draw conclusions from timings. A later pass does not erase it.

```sh
# Same order, different scheduling.
mix test path/to/flaky_test.exs --repeat-until-failure 100 --max-failures 1 --seed 4242
# Different orders.
mix test path/to/flaky_test.exs path/to/related_test.exs --repeat-until-failure 100 --max-failures 1
```

- Estimate the cost from one run first. Do not combine repetition with `--slowest` or `--trace`: they hide races.
- Save the log, seed and iteration of the first failure.
- Fix the shown cause: task completion, sandbox ownership, process teardown, shared keys, clocks, telemetry handlers or mocks. Do not skip the test, add a sleep, weaken an assertion, raise a timeout without evidence or retry until it passes.
- Repeat the same reproducer after the fix. A clean run means "not reproduced in N runs", not "cannot fail". The repetitions share one VM, so they do not prove a fresh start.

## 5. Repeat or stop

Rank again after each verified batch. Start with the top 20 and continue to the top 50 past the entries you decided to keep. Do not retry an idea you already rejected.

Stop at a **plateau** when a fresh ranking of the scope gives no new safe change and every claim is verified. Otherwise stop as **incomplete** or **blocked** and name the remaining work.

Report the scope, baseline and final commits, samples, percentage change, changed fixtures and queries, retained contracts, test counts, failures and the reason you stopped. A local gain predicts CI; claim a CI saving only from comparable CI runs.
