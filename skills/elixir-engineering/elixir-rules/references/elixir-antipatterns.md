# Elixir antipatterns that fail CI

Each section below is a pattern that compiles locally and fails in CI
(`--warnings-as-errors`, Dialyzer, Credo, Sobelow, or `mix format --check-formatted`).
The commands are plain `mix ...`; the project's own commands win.
Add a category only after you confirm its cost in your codebase.

## Dead catch-all after exhaustive matches

Do not add a later `{:error, reason}` clause after heads that already cover the
callee's documented result type. Elixir reports the clause as never used, and CI
compiles with warnings-as-errors. Keep one error clause and dispatch the
remaining reasons with `cond`.

## Fallback clauses for shapes no caller passes

Do not add a catch-all such as `defp total(_other), do: nil` after a clause
whose guard or pattern already covers every value the callers pass. Dialyzer
infers the argument type from the callers and reports `pattern_match_cov`.
Do not add `defp fun([]), do: []` when every caller returns on `[]` before the
call; newer Elixir reports that private clause as never used.

Run the compile with warnings-as-errors and Dialyzer when a batch adds a
multi-clause private function.

## Error clauses for reasons the callee cannot return

Map only the error reasons that the called function's spec or code can return.
Dialyzer reports a `format_error/2` clause for an unreachable atom as
`pattern_match`. Before you add a clause, read the callee's `@spec` and its
`{:error, _}` returns; do not copy the list from a sibling caller.

## Guards against a callee's guaranteed return type

Do not add a guard for a result shape the callee cannot return, such as a
non-binary successful answer when the callee always returns a string. Match the
documented result contract; unreachable guards fail Dialyzer.

## Dependency specs wider than their runtime result

Dialyzer trusts a dependency's `@spec`, not the value it returns. When a
dispatcher's spec names a struct but its code returns a map, a pattern on the map
fails as `pattern_match`, and `Map.fetch!/2` fails as `call`. Call the narrower
function whose spec states the real shape.

## Public schema types must exist

Declare `t()` on an Ecto schema before callers write `Schema.t()` in a spec. Ecto
does not generate it; a missing type produces cascading Dialyzer `unknown_type`
failures. The same applies to any module: before you write `Module.t()` in a
`@spec`, confirm that `Module` declares `@type t`.
List every field in it. `@type t :: %__MODULE__{}` compiles, but a field that it
omits has the type `term()`, so Dialyzer accepts any use of that field.
[Nilable types](nilable-types.md) says which fields allow nil.
Do not write `%Module{}` in a spec instead; Credo rejects a struct in `@spec`.
Run Credo again after every follow-up fix, not only before the first push.

## Partial Ecto structs as typed arguments

Do not build `%User{id: user_id}` (or another schema with only some fields) to
call a function whose spec is `User.t()`. Dialyzer treats the partial struct as a
contract break and marks the caller `no_return`. Query by the id you already
have, or add a binary-id entry point on the owner.

A function that takes or returns a struct before its insert needs a second type,
such as `@type built :: %__MODULE__{}`, not the persisted `t()`. Write it in every
function that the struct reaches, private ones too. One `t()` further down cancels
it, and Dialyzer then reports `no_return` or a dead nil clause in the callers. Fix
the innermost spec first; the other warnings disappear with it.

## A pattern warning on line 1

Dialyzer reports `pattern_match` on line 1 of a file when the dead branch is in
code that a macro generated. After a type stops allowing nil, look in that file for
an `and`, `or`, `if`, or `match?/2` that still tests the field for nil.

## Closed map specs on partial matches

A map type such as `%{this_month: [map()]}` is closed: it allows no other keys.
A function that matches one key of a larger map specs
`%{:key => type, optional(atom()) => term()}`. Otherwise Dialyzer rejects every
real caller and cascades `no_return` and `unused_fun` through the call chain.

## Hand-built maps passed to a typed function

When a caller builds a map literal for a function whose spec names a map type,
the literal carries every required key with the declared value type. A missing
key, or a string where the type says atom, is a Dialyzer `call` failure that
also marks later helpers `unused_fun`. Parse stored or external values into the
declared types first; map text to a known atom from a fixed list.

## Atoms built from interpolated strings

Do not write `:"prefix[#{key}]"` or `String.to_atom/1` on a dynamic value, even
for a request body. Sobelow reports `DOS.BinToAtom` and CI fails. Form-encode
with string keys: `URI.encode_query(%{"metadata[#{key}]" => value})`. Never
create atoms from unbounded or external strings.

## Local functions named raw

Do not name a function `raw/1`, even a private helper that formats a decimal.
Sobelow matches every `raw(...)` call as `Phoenix.HTML.raw/1` and reports
`XSS.Raw`. Name the helper for what it returns. Read the exit status of the
Sobelow command; a `| tail` pipe hides both the findings and the failure.

## `:sys` calls on a `{name, node}` tuple

`:sys.get_state({Name, node})` works at runtime, but the `:sys.name()` spec
excludes `{atom(), node()}`. Dialyzer reports `call` and `no_return`, and
`test/support` is analysed too. Resolve the remote pid first with
`:erpc.call(node, Process, :whereis, [Name])`, then call `:sys` on the pid.

## Interpolated select maps with more than one key

`select(query, ^%{a: dynamic(...), b: dynamic(...)})` emits columns in the map's
key order. OTP 26+ does not sort atom keys, so the SQL column order can differ
from the literal select it replaces, and between boots. Interpolate one key per
call and chain `select_merge`, which appends in call order.

## Ecto fragment CTEs cannot start with WITH

`from(x in fragment(sql))` wraps `sql` as `FROM (sql)`. If `sql` starts with
`WITH`, PostgreSQL sees `FROM WITH` and raises a syntax error. Wrap the CTE in
`SELECT * FROM ( WITH ... ) AS alias`, and cover the query with a test that runs it.

Fragment selects have no schema types, so UUID columns come back as 16-byte
binaries. `where: t.id in ^ids` then raises `cannot be dumped to type {:in,
:binary_id}`. Load each id with `Ecto.UUID.load!/1` before an `in` query or a
string comparison.

## Do not add a Repo.transact result as an integer

The function given to `Repo.transact/2` must return `{:ok, result}` or
`{:error, reason}`; a bare `:ok` or integer raises inside the transaction. The
call returns that same tuple, so do not write `acc + Repo.transact(...)`. Match
the tuple and return the integer from that match.

## Module attributes referenced before definition

Define a module attribute before every function that reads it. Elixir compiles
attributes in source order, and CI treats the warning as an error.

## Asserting on a compile-time value

Do not compare a module attribute with a literal in a test, as in
`assert @paths != []`. Newer Elixir types the attribute at compile time, reports
a comparison that is always true, and the test step fails under
`--warnings-as-errors` after every test passes. Read the value inside the test body.

## Guard-only empty clauses before a range loop

Do not add an all-underscore clause such as `when total_pages <= 1, do: []`
before a clause that loops over `2..total_pages`. Use `2..total_pages//1` in one
clause; the range is empty below 2. Mutation-testing tools can generate an unused
variable for the guard clause and fail to compile.

## Tagged tuples before generic 2-tuples

Match a tagged result such as `{:ok, {:snooze, seconds}}` before
`{:ok, {count, ids}}`. `{:snooze, 1}` is itself a 2-tuple, so the generic clause
binds `count` to `:snooze` and crashes on arithmetic. Keep an `is_integer(count)`
guard on the count clause.

## A `with` clause that can miss on a success tuple

A `with` without `else` returns the first value that does not match. When a
clause matches `{:ok, %{key: value}}` and the success map can lack `key`, the
`{:ok, map}` passes through as if the whole chain succeeded and later writes
never run. A schemaless `apply_action/2` result omits every field with no change,
so give the changeset data a default for each field the caller matches. Test the
path with the optional value absent.

## Complex else clauses in with

Normalize each fallible operation into its documented result before you compose
it with `with`. This keeps the origin of an error instead of mixing booleans,
missing records, and domain errors in one `else`.

## Non-assertive truthiness

Use `and`, `or`, and `not` when operands have a boolean contract. Keep `&&` and
`||` for intentional value selection, optional values, and HEEx conditional
attributes. Never read a value that can be `false` through a `||` fallback:
`false || other` drops it, and a stored `false` setting is silently replaced.

## Non-assertive map access

Use dot access, `Map.fetch!`, or patterns for required internal fields; reserve
defaults for optional input. An empty fallback must not hide a missing list that
controls transaction locking or linking.

## Alternative return types

Give each operation one success shape; expose separately named functions when
callers need different result detail. An option must not change tuple arity or
replace an entity with unrelated metadata.

## Exceptions for control flow

Use non-bang parsers and match documented failures for expected invalid input.
Do not rescue malformed provider values into plausible data or hide unrelated
programming failures. A sorting sentinel never becomes a stored timestamp.

## Long boolean chains over struct fields

Do not write a predicate as one `and` chain over many struct fields. Each operand
adds a branch, and Credo fails when cyclomatic complexity passes its limit
(commonly 9). Compare a module-attribute keyword list of `field: neutral_value`
pairs with `Enum.all?/2`, and keep only the non-equality checks in the chain. Run
`mix credo --strict <changed files>` before a push if format and compile do not
run Credo.

## Long parameter lists

Group related request fields into a named map or struct when positional
arguments obscure call intent. Keep required fields assertive with dot access or
pattern matching. Credo `max_arity` is commonly 8. Read values that already live
in an opts keyword from that keyword instead of repeating them. After you drop an
argument, collapse the function head to one line so `mix format --check-formatted`
passes.

## Large code generation and unnecessary macros

Keep repeated runtime workflows in ordinary functions and generate only the
callbacks or declarations a framework needs. Use a direct framework declaration
(`on_mount MyAppWeb.SomeHook`) when a wrapper macro only emits that declaration.

## Nested modules that callers reference

Define one module per file, at the path its name mirrors:
`MyApp.Finance.Overview.Projection` lives in
`lib/my_app/finance/overview/projection.ex`. A result struct, request, or entry
that another module matches, builds, or names in a `@spec` is part of the
contract, so it gets its own file. Nest only a module that nothing outside its
parent names: a `defimpl` of the parent's struct, or a group of declaration-only
modules a library expects together (such as OpenApiSpex schemas).

## Structs with 32 fields or more

Keep new transient data structures focused and group related fields. Existing
Ecto schemas can exceed the flat-map threshold; profile before you propose a
schema split. Do not remove persisted fields or move public fields into metadata
only to satisfy a field count.

## Unsupervised processes

Start shared, long-lived processes under their owning supervisor before their
consumers. Do not lazily start and unlink a named process from an arbitrary
request or caller.

## A named child that a dependency starts once per instance

A library supervisor can start a configured child for every instance, such as a
session store under each server instance. A second instance then fails with
`already_started`, and the release does not boot. The test environment often
disables the child, so CI stays green. When you add a second instance, start the
named child once in the application supervisor, before every instance, and make
its `start_link/1` return `:ignore` for `already_started`. An owner under one
instance dies when that instance restarts, and the other loses it.

## Confusing local state with shared guarantees

Treat ETS and local registries as node-local. Route transient follow-ups to
their existing OTP owner; use a shared atomic store for provider-wide quotas.
Security revocation reads authoritative state instead of depending on eventual
cache invalidation.

## Cluster reads that fail on a departing peer

A read that fans out over `Node.list()` must not fail because one peer is
leaving or still booting. A rolling deploy keeps a node connected while its
supervisor stops the stores, and clustering connects a node before its stores
start. Treat `{:erpc, :noconnection}` and an ETS `badarg` with cause `:id` as
"no rows on that peer"; keep a timeout as an error, because the owner may be
alive. A background pass with no user turn does not register many refs through a
per-ref `:erpc.multicall`: a batch fails whenever one peer is slow. Verify against
a local map instead.

## A Logger filter that raises

`:logger` removes a primary filter that raises, for the rest of the VM, and logs
only `removed_failing_filter`. For a PII-redaction filter that ends redaction.
`function_exported?/3` is false for a module that is not loaded yet, and
`Map.new/2` on a struct raises `Protocol.UndefinedError`. Walk a struct with
`Map.from_struct/1`, and test the filter with an unloaded association struct.

## Cache expiry and invalidation races

Give TTL caches a supervised cleanup path for keys that are never read again.
Invalidation must fence or cancel outstanding loads before they can publish
stale values.

## Serializing independent Redis requests

Keep connection ownership supervised, but send independent commands from their
callers through Redix. A GenServer that waits for every network response defeats
connection concurrency; use atomic Redis operations for shared updates.

## Reading a rate-limit window without spending it

Read the current count with the limiter's `get`-style function. Do not call
`hit` with an increment of 0 or a lowered limit to peek: the generated spec
rejects that call, and only Dialyzer reports it. Compute the time left in a fixed
window from `System.system_time(:millisecond)`, because windows count from the epoch.

## Per-checkout or regex values in compile-time config

Do not put a `~r` regex or a per-worktree value such as `PORT` in the app config
of `config/config.exs`, `config/dev.exs`, or `config/test.exs`. Mix stores each
app's compile-time config in the build manifest and rebuilds every module when it
differs. A compiled regex never compares equal after that round trip, a
per-worktree value differs in every cloned worktree, and a value generated at
evaluation time (a key pair, a random token) differs on every evaluation, so CI
recompiles everything after a build-cache restore. Put values that Phoenix reads
at runtime in `config/runtime.exs`. A test that evaluates the compile-time config
twice and compares the results catches this.

## Styler (or formatter plugin) quirks

A formatter plugin can insert a blank line after a one-line assignment when the
next expression is multiline. Collapse a `Logger.info/1` call that fits on one
line. `mix format --check-formatted` fails CI even when Dialyzer passes.

When the plugin re-sorts an unsorted `alias` block, it keeps section comments at
their old line numbers, so each comment lands in a different function or inside a
`@spec`. Add a new `alias` in its sorted position, and after `format` check the
diff for moved `#` lines.
