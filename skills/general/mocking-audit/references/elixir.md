# Elixir notes for mocking-audit

```sh
rg -n '(Mox|Hammox)\.defmock|Mimic\.copy|:meck' test
rg -n '\b(expect|stub|reject|stub_with|verify_on_exit!|set_mox_global)\b' test
rg -n '@callback' lib
```

- `expect/4` fails the test when the call never happens, but only with `verify_on_exit!` or `verify!`. `stub/3` is never verified. Use `expect` for commands and `stub` for queries.
- `expect(Mock, :charge, 0, fun)` states that a command must not run. With Mox, leaving out the expectation also fails on a call, unless the code rescues the error or a shared setup has a stub.
- Mox checks that the callback exists, not the values. Hammox also checks arguments and results against the typespec, so it is only as strict as that spec: `map()` accepts any map.
- Mimic replaces functions of a concrete module. It fits a boundary without a behaviour. On an internal module it ties the test to the steps of the code.
- An `assert` in a mock callback runs in the calling process. When that process is a task, a job or code with `rescue`, send the arguments to the test process and assert them there.
- Prefer the client's own test adapter, such as `Req.Test`, Bypass or the Swoosh test adapter, when the request itself is the contract.
