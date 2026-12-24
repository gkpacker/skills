---
name: behavioral-contract-audit
description: Audit substitutability of Elixir behaviours, callbacks and provider adapters. Use when verifying dry runs, retries, idempotency, partial results, failure mapping or unsupported capabilities across implementations.
---

# Behavioral Contract Audit

Read AGENTS.md, CLAUDE.md and the applicable domain rules. Report findings by default. Apply only on an implementation request or in audit-tree apply mode.

Choose a capability with at least two implementations. For a single implementation compare the documented promise to its actual consumer and label substitution unproven.

```sh
rg -n '@callback|@optional_callbacks|@behaviour' lib
rg -n 'Mox\.defmock|function_exported\?|dry_run|validate_only|idempotency|replay|quota' lib test config
```

1. Follow the caller through registry/config, adapter, translator, stored record and retry path. Include defaults, provider identity, amount units and unsupported operations.
2. Build a matrix of implementation × scenario. Compare success shape, missing credentials, validation without mutation, partial success, repeated key, ambiguous remote result and permanent rejection. Record local writes, outbound calls and what a caller may safely assume.
3. Use the same business assertion against every adapter. Keep provider-specific assertions separate. Example: validation must leave local state and remote state unchanged. One adapter may check a quota locally while another asks the provider. A remote acceptance guarantee needs evidence on both.
4. Inspect the consumer too. A locally confirmed record may bypass the adapter. Verify that replay cannot double-apply effects and validation never consumes pending work. Exercise retry safety with isolated fixtures and mocks, never a live operation.

When a caller uses function_exported?/3, compare a cold module on disk with a loaded module and an implementation missing the optional callback. Check the caller ensures loading before probing and treats a broken configured module separately from a supported fallback. Isolate VM state with a private fixture or a fresh VM. Never purge a shared provider.

Report observed differences, intentional differences, missing proof and the narrowest common guarantee. When implementing, add a failing case at the layer that breaks the contract and retain independent adapter tests.
