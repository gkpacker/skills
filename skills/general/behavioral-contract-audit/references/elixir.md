# Elixir notes for behavioral-contract-audit

```sh
rg -n '@callback|@optional_callbacks|@behaviour' lib
rg -n 'Mox\.defmock|function_exported\?|dry_run|validate_only|idempotency|replay|quota' lib test config
```

When a caller uses function_exported?/3, compare a cold module on disk with a loaded module and an implementation missing the optional callback. Check the caller ensures loading before probing and treats a broken configured module separately from a supported fallback. Isolate VM state with a private fixture or a fresh VM. Never purge a shared provider.
