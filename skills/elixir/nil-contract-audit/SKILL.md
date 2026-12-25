---
name: nil-contract-audit
description: Find Elixir types that allow a nil nobody produces, or deny one that production holds. Use for `| nil` in structs, Ecto schemas, arguments and returns, missing @enforce_keys, optional fields that travel together, nullable columns that never hold null, and Dialyzer warnings after a type denies nil.
---

# Nil Contract Audit

Read AGENTS.md, CLAUDE.md and the applicable rules. Report by default. Edit only on an implementation request or in audit-tree apply mode. Narrow these starting points to the selected scope.

Settle first what `t()` means for an Ecto schema, because projects do not agree: some mark every field `| nil`, others type the saved row. This audit reads `t()` as a row from the database, so a field allows nil exactly when its column does. When the project chose another meaning, report that convention once, with its cost, instead of one finding per field. The `nilable-types` reference of `elixir-rules` has the complete rule, when installed.

Run from the repository root; `<skill-dir>` is this skill's directory. Pass every source folder, because a narrower path hides the literals outside it; filter the output instead. The script reads the source and a PostgreSQL dump as text. It never runs the project and never connects to a database. Without a committed dump, write one from the local database with `mix ecto.dump --dump-path <file>.sql`.

```sh
elixir <skill-dir>/scripts/fields.exs lib priv/repo/structure.sql | grep MyApp.Billing
elixir <skill-dir>/scripts/test_fields.exs
rg -n '@spec .*\| nil|:: .*\| nil' lib/my_app/billing
```

A committed dump can be older than the migrations: look up an `open` column, or a schema that the script reports as not in the dump, in `priv/repo/migrations`. The script does not see a type that a macro generates, such as `typedstruct` or `typed_schema`.

1. For each candidate, name what produces nil. The inventory reads source text only, so it proves nothing by itself.
   - `open`: a stored field that allows nil on a `NOT NULL` column. Remove `| nil`, and give the struct before its insert its own type (step 3).
   - `closed`: a nullable column whose type denies nil. Read every write of the column and count its null rows in production with a read-only query. Then allow nil, or propose the backfill and the `NOT NULL`.
   - `database_default`: only the default of the column fills the field, so it is nil in the struct that `Repo.insert/2` returns. Find an insert that omits it. Then set the default in the schema or use `read_after_writes: true`.
   - `required`: an embedded field that every changeset of the module requires. `apply_action/2` never returns it as nil. Keep `| nil` when the requirement depends on a mode or a step.
   - `unchecked`: an embedded field whose type denies nil, and no public changeset requires it in its own pipeline. Find what does: a private changeset, a helper, or the literal that builds the row. When a mode skips it, validate the field in every mode.
   - `unset`: a field of a plain struct whose type denies nil, without `@enforce_keys` or a default. Read the constructors, then enforce the key, give it a default, or allow nil.
   - `always_set`: an optional field that every literal sets. Read each value. A provider payload, a `Map.get/2`, a nullable column or a parser that can fail gives a real nil, and a test of the translator often shows it. When no value can be nil, move the field to `@enforce_keys` and remove `| nil`.
   - `enforced`: a required key whose type allows nil, and no literal gives a plain `nil`. Keep it when one of the values can be nil at run time.
   - `untyped`: `t()` is missing or leaves the field out, so the field is `term()` and Dialyzer accepts any use of it. List every field. The private state of one process can stay without `t()`.
2. Read the contracts that the inventory does not see.
   - Fields that are nil together, or nil for one status: write one struct or tagged tuple per state.
   - An argument: find the caller that sends nil. Without one, remove `| nil` and the branch that handles it.
   - A return: find the clause that returns nil. A missing record that the caller needs is `{:error, reason}`. The Dialyzer flag `:extra_return` lists returns that a spec allows and the code never gives.
   - A query with `select: struct(row, fields)` leaves the other fields nil behind a strict `t()`. Return a map type with the selected keys.
3. After a type denies nil, follow the struct through every function that it reaches. The compiler does not compare a value with its typespec, so run Dialyzer before you publish. When the machine cannot hold that run, say so and treat the Dialyzer job of CI as part of the change.
   - Start with the innermost spec. One wrong spec gives a `call` warning there and `no_return`, `unused_fun` and `pattern_match` warnings in its callers.
   - A struct before its insert needs its own type, for example `@type built :: %__MODULE__{}` beside `t()`, in every function that it reaches, private ones too. One inner `t()` cancels an outer `built()`.
   - Before you delete a dead nil branch, check that it is not the clause of an unsaved struct, whose spec then needs `built()`. Delete the other ones. Do not widen the type or add a suppression.
   - A pattern warning on line 1 is in generated code: look for an `and`, `or`, `if` or `match?/2` that still tests the field.
   - A function that reads some keys of any map keeps a map type with those keys. `t()` there rejects the projections that its callers send.
   - Typed mocks and test seams reject a partial struct, so build a full row with the factory. Run the tests of every literal and `struct!/2` call of a struct that gains a required key.
   - Some projects record counts of old patterns, such as private functions per module, and a test compares them. A deleted branch lowers a count, so write the new baseline in the same change.
4. Keep the result with a test instead of prose: compare each compiled `t()` (`Code.Typespec.fetch_types/1`, an undocumented API) with the nullable columns of the migrated test database (`information_schema.columns`), and list the exceptions by name.

Report the owner, caller, evidence, impact, smallest justified change and regression proof. Separate verified findings from candidates and name any checks left to CI. Use `typespec-precision-audit` for `map()`, `term()` and missing structs, and `elixir-types-audit` for opaque types and value objects.
