# Test Consolidation

Use this workflow when tests repeat the same request to check different response fields,
or when a retained test appears to prove another test's complete contract.
Follow the removal policy in [test-quality.md](test-quality.md) and `CLAUDE.md` for command limits.

## Inventory and baseline

Select a coherent group of production owners before editing. For a broad cleanup, inventory
the requested area first, then select a bounded batch. Save evidence in ignored `tmp/`
files rather than adding temporary reports to the PR.

1. List the affected files, test names, production entry points, and boundary types.
2. Inspect production branches and the complete candidate tests, including setup and mock expectations.
3. If the project has a static test audit, create `tmp/` and write a before report there.
4. Review same-behavior candidates (same calls, inputs, and assertions) before broader source-similarity groups.
5. Run all selected modules together before editing and record the command, seed, counts, skips, and result.

Use `rg` to find repeated response fields, metadata, blocks, empty results, and identical request helpers.
Audit clusters and source similarity identify candidates; they do not establish redundancy.
If the baseline fails, identify the failure before attributing a later result to consolidation.
When measuring timing, keep a matched baseline and comparison runs.

Also inspect the selected files for reusable builders and setup. Follow the reuse audit in
[data-and-boundaries.md](data-and-boundaries.md), and record extraction candidates separately from test removals.
When tests span layers, map the detailed lower-layer proof and the distinct higher-layer contract first.

## Compare the behavior

Record the comparison before removing a test:

| Dimension | Evidence needed |
| --- | --- |
| Production path | The same public entry point and executed branch, including relevant client options |
| Input | The same meaningful input, fixture state, locale, clock, flags, and provider response |
| Boundary | The same tenant, authorization, transport, persistence, and process contract |
| Side effects | The same writes, rollback, calls, messages, retries, and absence of effects |
| Failure oracle | Every removed assertion has an equivalent retained assertion or verified mock expectation |

Different field assertions can share one execution when the other dimensions match.
Do not discard an assertion because another test merely reaches the same code.
Ask which credible regression each removed assertion detects and where that regression still fails.
If the comparison is uncertain, retain the case and use `test-audit`, when installed, for deeper investigation.

Keep distinct authorization, tenant, compatibility, incident, provider, currency, calendar,
confirmation, idempotency, and error branches separate. A quota rejection and a successful
provider request remain separate even when they share a user fixture and URL.

## Merge response checks into one scenario

When matching tests call the same entry point with the same state and request:

1. Select the existing scenario that states the main observable result.
2. Move each additional contract assertion into that scenario after its single execution.
3. Preserve mock arguments, call counts, required fields, negative assertions, and persisted effects.
4. Name the test for the combined result and condition.
5. Remove only the executions and fixtures whose complete proof now remains in that test.

Do not create one broad test that runs unrelated requests in sequence. Keep named cases for
distinct inputs and branches. Avoid loops over different scenarios solely to reduce reported counts.
Multiple assertions on one response are useful when each assertion reports its failing field clearly.

### Preserve lifecycle checkpoints

When combining a rendering check with an existing action flow, assert the initial
state **before** the action changes it. Check a menu trigger before opening the
menu, prefilled values before editing, and confirmation copy before confirming
or cancelling. The same assertion after a state change can prove a different
contract. Keep a direct handler call separate from a button/confirmation flow
when they exercise different entry states. Count redirect mounts as well as
explicit `live/2` calls when assessing removed work.

### Check what the test actually proves

Read the input, action and oracle instead of trusting the title. A test named
"empty message" must send an empty message and check the missing text part.
A test named "persists on save" must save and observe persisted state, or use a
narrower name if rendering is its only intended contract. Do not invent a new
production behavior to make an inaccurate title true.

Avoid page-wide substrings such as `"10"`, `"03"` or `"Transaction"` as proof
of one record's value. Scope the assertion to that record's row or field and
check the expected value. A matching header, another row or an old activity
entry must not satisfy it. Repair a weak oracle before using it as the retained
proof for a deletion.

For example, separate `Orders.checkout/2` success tests for the amount, status, and payment
metadata can use one execution with the same provider response. The retained test contains assertions like:

```elixir
expect(MockPaymentClient, :charge, fn ^customer_id, 1_000, _opts -> {:ok, charge} end)

assert {:ok, receipt} = Orders.checkout(user, order)
assert receipt.order_id == order.id
assert receipt.amount == 1_000
assert receipt.status == :paid
assert receipt.payment.provider == "stripe"
assert receipt.payment.charge_id == charge.id
```

The surrounding test owns the user fixture, order, translated provider result, and mock verification.
Its locale, quota, provider-error, and empty-cart branches remain distinct tests.

## Delete only proof that remains elsewhere

A standalone client-argument test can be redundant when the retained scenario has a mandatory
mock expectation that matches that exact argument. Verify the expectation is not a permissive stub.
A quota case can prove no provider call when an unexpected call fails the verified private mock.
Confirm the mock configuration and verification before relying on that negative proof.

Do not replace an exact assertion with a broad type check during consolidation.
Do not weaken assertions, change production behavior, add skips, or update the audit baseline.
Returned data and persisted data are different contracts when storage, rollback, or isolation matters.
Use [data-and-boundaries.md](data-and-boundaries.md) to assess whether a reload proves a distinct stored effect.

## Keep a removal map

For each removed test, record its original file and name, the retained test, and the assertions
moved or already present. Record the distinct reason for retaining a reviewed candidate.
This makes both the deletion and the decision to keep similar tests reviewable.

| Removed check | Retained proof |
| --- | --- |
| Amount-only success check | Exact amount assertion in the same success response |
| Payment metadata check | Provider and charge ID assertions after that execution |
| Empty-result totals check | Empty list, pagination, and exact zero totals in one response |
| Different locale or provider error | Retain separately because the input or failure branch differs |

Compare the final test inventory with the planned removals. Check that other named tests and
their assertions remain intact, including upstream changes if the branch base changed.
Do not include incidental reformatting or unrelated cleanup.

## Verify and report

1. Run all affected modules together after editing, with the baseline seed.
2. Use a different seed when checking changed setup, ordering, or concurrency across the batch.
3. If the project has a static test audit, write an after report to `tmp/` and compare reports.
4. Check `git diff --check` and review every removed assertion against the removal map.
5. Follow `CLAUDE.md` for pre-push checks, publication, and required CI.

Report the retained contracts, removed executions, before/after counts, skips, focused results,
audit changes, timing evidence, and coverage status. State unmeasured coverage or pending CI explicitly.
Static declaration counts and executed test counts can differ; identify which count each figure describes.
An unchanged audit report does not establish unchanged behavioral coverage.

Fewer tests establish fewer executions, not a measured speedup. A cleanup can improve readability
without changing elapsed time. Keep setup and compilation separate from ExUnit execution, and use
matched runs before claiming a timing gain. Do not infer full-suite coverage from focused passing tests.
