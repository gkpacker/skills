# Wrong implementations to try

Use this for step 3 of the skill. A test is worth what it would reject. Play the
opponent: keep the suite green with code that is wrong.

| Change to the code | It survives when the tests have |
|---|---|
| Return one constant | A single example. Add a second with another result. |
| Move a boundary: `45` to `2`, `>` to `>=` | Values far from the limit. Test the last refused and the first accepted value. |
| Drop one condition of an `and` | No case where only that condition is false |
| Ignore an argument, or send a constant | Doubles that accept anything, or type-only checks |
| Swap two values of the same type | Fixtures where both have the same value |
| Skip an effect | Assertions on the return value alone |
| Repeat an effect | A stub instead of an exact expectation |
| Replace a specific error with a general one | `{:error, _}` or "it fails" as the check |

Choose changes a person could make by mistake, in the rules whose failure harms
a user. Skip changes with the same observable result, and states production
cannot reach. Three to ten per module are enough: this is a sample, not a score.

Run each change against every test that owns the behavior, not only the file next
to the module. First run the tests unchanged: they must pass. Never edit the
user's working copy for this. Use an isolated copy or replace the code in memory.

A change that breaks compilation or setup proves nothing. When a change is
rejected, read which test failed and why: it must fail on the behavior, not on an
unrelated check. Report survivors with the change, the tests that ran and the
smallest new check. Then add that check and run the same change again: it must
now be rejected.

Before you propose a test for a survivor, find the production caller that reaches
the changed line. If only tests reach it, report the code for `dead-code-audit`
instead. When a dropped condition survives, also compare the whole condition with
the current list of cases in its owner: the case added last is often missing from
the code, not only from the tests.

## Elixir

[`scripts/wrong_implementations.exs`](../scripts/wrong_implementations.exs)
recompiles one module in memory for each change and runs the tests you name, in a
single VM. It does not write to `lib/`. It uses the project's test database, as
`mix test` does. Copy it outside the repository's tracked files, write the list of
changes, and run it with the project's Mix wrapper if it has one:

```sh
MIX_ENV=test mix run --no-start wrong_implementations.exs changes.exs test/shop/orders_test.exs
```

```elixir
# changes.exs
[
  %{file: "lib/shop/orders.ex", name: "window 30 -> 3 days",
    from: "@return_days 30", to: "@return_days 3"}
]
```

It cannot test a value that other modules copied at compile time, such as a
macro, or code a double replaces.
