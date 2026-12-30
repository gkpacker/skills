# Test doubles

Replace what leaves the system: network, payments, email delivery, other people's clocks. Run your own code.

- **Allow queries, expect commands.** Use `stub` for a call that only returns data. Use `expect` with `verify_on_exit!` for a call that changes something outside, and check its count and arguments.
- **Check the arguments that would hurt.** Amounts, ids, recipients and idempotency keys get an exact value in at least one test. `is_binary(key)` also accepts one key shared by every customer.
- **Double interfaces you own.** Wrap a third-party client in a thin adapter with a behaviour, and double the adapter. Test the adapter with `Req.Test` or Bypass and a captured response.
- **Do not double an internal module** with one implementation to check that a step ran. Run it and check the result, or put the double at the edge it calls.
- **Assert in the test process.** Send the arguments from the double with `send/2` when the code under test rescues errors or runs in another process.
- **Refuse by name.** When a command must not run, say so with `expect(Mock, :charge, 0, fun)` or `reject`, not with a comment.

Why: a permissive double keeps a wrong call green, and an exact expectation on a query breaks when the code gets better without a change in behavior.
