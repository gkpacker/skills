# ExMachina and Generated Data

Use this reference when adding, reviewing, or repairing a factory or its callers.
Read [data-and-boundaries.md](data-and-boundaries.md) for fixture ownership and isolation.
Inspect the locked dependency and its source before relying on library behavior.
The [ExMachina guide](https://ex-machina.hexdocs.pm/readme.html) documents associations,
lazy attributes, derived factories, and full-control callbacks.

## Preserve the project's insertion strategy

A factory facade may use `ExMachina.Ecto` directly, or `ExMachina` with a custom strategy that
delegates persistence to `ExMachina.EctoStrategy`. A custom strategy owns database-dependent
fixture defaults. Do not switch the facade to `ExMachina.Ecto` merely to match a documentation example.
Inspect the strategy module and its callers before changing this boundary.

Keep `build/2` and `params_for/2` usable without persistence. Do not call an insertion helper
from a factory definition to obtain an association. Use the existing insertion strategy or an
explicit scenario helper when a persisted default really needs database access.

## Make overrides replace work as well as values

In an arity-zero factory, ExMachina merges overrides after the callback returns.
In an arity-one factory, the callback owns both merging and lazy evaluation.
Select arity one when an override must control association construction or a dependent field.

An eager `build(:user)` inside the default record still runs when a later merge replaces `user`.
Likewise, `Map.put_new(attrs, :account, build(:account))` constructs the account before checking the key.
Use `Map.get_lazy/3`, `Map.put_new_lazy/3`, or an equivalent explicit branch when defaults should be skipped.
Keep missing keys, explicit `nil`, supplied records, and foreign-key-only inputs distinct.
Do not use a truthiness fallback that replaces an intentional `nil` with a new association.

Check the final record and the constructed graph. A caller's association can be preserved while
the factory still builds and discards unrelated defaults. That proves wasted construction, not extra
database writes or an elapsed-time gain; measure those separately when they matter.

## Evaluate lazy attributes deliberately

An arity-one callback that supports function-valued attributes must merge overrides and call
`evaluate_lazy_attributes/1`. ExMachina does not call it again after such a callback returns.
Without evaluation, a function can remain in a schema field instead of its intended value.

Lazy evaluation receives the built parent, not a persisted record. It does not resolve dependencies
between several lazy fields: each callback sees the parent before those fields are evaluated.
Use concrete overridden inputs for dependent values or resolve them explicitly inside the factory.
For a tenant-dependent association, resolve its owner before deriving its tenant or foreign key.
Adding one final evaluator alone does not repair an inconsistent association graph.

## Reuse states and build collections

Use a derived factory for a stable reusable state rather than copying the full base record,
for example an `admin_user_factory/0` that starts from `user_factory/0`.
Compare every changed and omitted field before deriving an existing variant from a base.
Keep caller overrides effective and use explicit attributes for one scenario's values.

An omitted field in a copied record can mean `nil`, while the base factory supplies a value.
For example, an unconfirmed user must retain an absent `confirmed_at` when that is its original state.
Clear such fields explicitly when deriving the variant; fewer copied lines do not prove equivalent data.

A concrete association passed to `build_list/3` or `insert_list/3` is shared across that call.
Use a lazy association only when each record needs its own association and the factory supports evaluation.
Use a persisted shared association when the scenario intentionally represents one owner or account.

`insert_list/3` performs repeated inserts; it is not a bulk database operation.
For genuinely large persisted filler sets, use a factory-owned bulk helper if the project has one.
Do not replace a few fixture inserts with bulk machinery, or omit a graph that the test needs to prove.
Keep real chunk-boundary cases when their regression spans chunks; source counts alone do not justify deletion.

## Choose generated data for the contract

| Need | Tool or data form |
| --- | --- |
| Valid records, associations, and reusable schema states | ExMachina factories |
| Unique identities | Existing sequences or the schema's identifier generator |
| Exact amount, date, status, locale, or incident counterexample | Explicit fixed attributes |
| Varied realistic incidental text or presentation fixtures | Optional Faker values inside the owning factory |
| Exploration of a pure invariant with shrinking | StreamData; read [property-tests.md](property-tests.md) |

Faker generates values; it does not own our schema graph, persistence, or test coverage.
Read its [official guide](https://faker.hexdocs.pm/readme.html) when a concrete task needs it.
Check the current dependency list before using it. Fixed defaults and sequences often suffice.
Avoid adding the dependency solely to replace a literal or deduplicate setup.

If Faker is selected, keep branch-defining fields explicit, preserve uniqueness requirements,
and make failures reproducible with the generated inputs visible. Use reserved email domains
and local browser assets where required by repository rules.
Random realistic data does not replace named regressions or a property suite's shrinking.

## Audit the callback contract

For each affected factory, review concrete overrides, explicit `nil`, foreign-key-only inputs,
lazy scalar values, lazy associations, and build versus insert behavior where supported.
Use focused factory checks for the application's override and graph contracts, not to retest ExMachina.
Run affected callers together after a repair and report construction, query, and timing evidence separately.

For suspected discarded defaults, use a bounded isolated diagnostic to observe builder calls.
A controlled sequence delta can identify user construction, but the counter is shared:
do not inspect it from an async test or reset it during a concurrent run.
Trace nested defaults as well as the top-level association; one unused account can construct several unused records.
Count database queries or test-owned persisted effects separately when claiming reduced database work.

Record the command, observed result, expected contract, and existing corrected reference.
A diagnostic that asserts the current limitation documents the finding; it does not prove a repair.
When repairing the factory, add a focused regression for the intended override or graph behavior
and run its affected callers. Keep temporary diagnostics and incident counts in audit artifacts,
not permanent tests that require the defect to remain.
