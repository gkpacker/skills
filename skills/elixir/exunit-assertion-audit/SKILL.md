---
name: exunit-assertion-audit
description: "Find ExUnit tests that pass without checking what their name promises. Covers unpinned matches, unverified Mox expectations, assertions in callbacks or other processes, type-only checks, discarded logs and loops over empty lists."
---

# ExUnit Assertion Audit

Read AGENTS.md, CLAUDE.md and the applicable project rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

Narrow these searches to the requested area. Each match is a lead, not a finding.

```sh
rg -n 'assert is_(binary|map|list|integer|struct|atom)|has_key\?|assert \w+$|!= nil' test
rg -n --multiline 'capture_log\(fn ->[^|]*?\n\s+end\)' test
rg -Ln 'verify_on_exit!|verify!' $(rg -l '\bexpect\(' test)
rg -n '^\s+match\?\(|refute_receive|refute_received|for .* <- .* do' test
```

1. Read the test name as a promise, then find the line that would fail if the promise broke. Record the wrong value that would still pass. Check these cases:

| Pattern | What can still pass |
|---|---|
| `assert {:ok, %{id: id}} = call()` | Any `id`: a variable in a match binds. Use `^id` or compare the value. |
| `assert is_binary(key)`, `Map.has_key?` | Any constant, including one shared by every customer |
| `match?(...)` without `assert`, or a comparison on its own line | Everything |
| `expect(Mock, ...)` without `verify_on_exit!` or `verify!` | The call never happens |
| `stub(Mock, ...)` in a test that promises the call | The call never happens, or runs twice |
| `fn _id, _opts -> {:ok, ...} end` in every test of the call | Wrong arguments |
| `assert` inside a callback whose caller rescues, or in a process nobody awaits | A failed assertion is swallowed or arrives late |
| `for item <- items, do: assert ...` | An empty `items` |
| `capture_log(fn -> ... end)` with the log discarded | The message the operator needs disappears |
| `refute_received {:event, 1, 2}` | The message now has another shape |

2. Look at the whole owner suite before you report a gap. Another test can hold the missing check, and a broad stub in one test is correct when a second test proves the arguments.
3. Confirm the important ones: write the wrong implementation, and run the owner tests against it. `test-audit` has a script that does this in memory. Without a run, label the finding as a candidate.
4. Propose the smallest exact check. Prefer the full expected value written by hand, a pinned variable, or a message sent from the double and asserted in the test process.

Do not report `assert {:ok, user} = create()` when later lines check `user`, or a discarded log whose message is not part of the behavior.

Report the test, its promise, the wrong implementation that passes, whether you ran it, and the new assertion. Send contract differences between a double and the real module to `mocking-audit` and leaks between processes to `ecto-sandbox-audit`.
