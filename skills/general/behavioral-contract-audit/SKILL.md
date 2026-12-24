---
name: behavioral-contract-audit
description: Audit substitutability of interfaces, callbacks and provider adapters. Use when verifying dry runs, retries, idempotency, partial results, failure mapping or unsupported capabilities across implementations.
---

# Behavioral Contract Audit

Read AGENTS.md, CLAUDE.md and the applicable domain rules. Report findings by default. Apply only on an implementation request or in audit-tree apply mode.

Choose a capability with at least two implementations. For a single implementation compare the documented promise to its actual consumer and label substitution unproven.

Find interface declarations, registered implementations, optional capabilities and test doubles. See the [Elixir notes](references/elixir.md) for project searches.

1. Follow the caller through registry/config, adapter, translator, stored record and retry path. Include defaults, provider identity, amount units and unsupported operations.
2. Build a matrix of implementation × scenario. Compare success shape, missing credentials, validation without mutation, partial success, repeated key, ambiguous remote result and permanent rejection. Record local writes, outbound calls and what a caller may safely assume.
3. Use the same business assertion against every adapter. Keep provider-specific assertions separate. Example: validation must leave local state and remote state unchanged. One adapter may check a quota locally while another asks the provider. A remote acceptance guarantee needs evidence on both.
4. Inspect the consumer too. A locally confirmed record may bypass the adapter. Verify that replay cannot double-apply effects and validation never consumes pending work. Exercise retry safety with isolated fixtures and mocks, never a live operation.

Where callers probe for optional methods, distinguish an unsupported feature from a failed module load. Exercise both cases without unloading shared code.

Report observed differences, intentional differences, missing proof and the narrowest common guarantee. When implementing, add a failing case at the layer that breaks the contract and retain independent adapter tests.
