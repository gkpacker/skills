---
name: domain-contract-audit
description: Audit public domain APIs for coherent operations, caller obligations, leaked internals, and compatibility. Use when reviewing facade exports, Request/Result contracts, unscoped primitives, or which functions can become private during decomposition. Produces an operation-level report; domain-boundary-audit decides context ownership.
---

# Domain Contract Audit

Assess whether consumers can use a domain capability through a clear contract
without assembling its internal rules. A facade is not a useful abstraction
merely because it delegates every call.

## Scope and authority

An audit request authorizes inspection and a report, not API removals, renames,
changed return types, or external actions. Keep local reports in an untracked
scratch directory unless directed elsewhere; report inline if file access is unavailable.
An existing request to implement findings authorizes
only its scoped changes and normal repository delivery.

Read `AGENTS.md`, `CLAUDE.md` and the applicable rules, especially any on data
access, boundaries, service naming, validation, entry points, shared helpers and
tenant scoping. Load domain rules as needed.

## Enumerate contracts and consumers

Inventory functions and arities, including defaults, generated functions, and
delegates. Distinguish text declarations from callable API size. Trace real
callers through aliases, imports, captures, dynamic registries, operator code,
and persisted worker/module references where relevant.

| Operation | Consumers / exposure | Scope and input obligations | Native result / errors | Effects and consistency | Owner / disposition |
| --- | --- | --- | --- | --- | --- |

Classify each operation as a public domain capability, an internal collaboration
protocol, a simple read, a transport adapter, or a compatibility bridge. A public
Elixir function may be public for internal module collaboration without belonging
to the consumer-facing facade. Keep that distinction in the report.

Identify consumers outside the repository and serialized contracts before
proposing removal. A grep with no matches is incomplete evidence of no callers.
Mark unknown reachability instead of inventing a consumer or assuming absence.

## Assess the operation

- Describe the caller's business intent and the owner's responsibility. Flag
  APIs that make callers reproduce authorization, branching, calculations,
  multi-step writes, or provider semantics across surfaces.
- Trace internal verbs such as `lock`, `upsert`, `preload`, and
  `*_in_transaction`. They are leads, not automatic violations: a legitimate
  collaborating transaction owner may require a narrow internal protocol.
  Identify its consumers and explain whether a public facade exposes too much.
  Internal collaboration is not permission for cross-context bypasses: a protocol
  used by another context still follows the facade and Boundary rules.
- Inspect scope and actor requirements, every client-controlled ID/FK,
  normalization, defaults, validation timing, and supported input forms.
  Use `form-module-migration` (if installed) for transport
  Forms/Params and input coercion; use `authorization-scope-audit` for a full permission assessment.
- Compare actual returns and errors across clauses and consumers. Identify
  unstable tuple shapes, ambiguous nil outcomes, transport-specific payloads,
  and undocumented side effects without rewriting intentional contracts.
- Distinguish domain calculations (amounts, units) from display conversion and
  localization.
  Preserve native domain values and leave presentation at the transport boundary
  as the project's rules require; inspect callers before moving conversions.
- Separate observations from commands and document unexpected writes on a read
  path. This does not require CQRS infrastructure or separate databases.
- Reuse existing Request schemas, Result structs, and domain helpers where they
  define a useful contract. Use Ecto casting/validation for typed input; do not
  introduce a wrapper or value object solely to rename an argument.
- Keep a direct facade-to-Repository read when it owns no business decision.
  Do not add pass-through services as a universal requirement.

To find starting points, look for broad delegation surfaces
(`rg -c '^\s*defdelegate ' lib`) and for services that expose several
collaboration levels (`rg -n 'def \w*(_in_transaction|lock_|upsert_|preload_)\w*' lib`).
These need caller tracing. They are leads, not proof that an export is wrong.

## Decide and prove

Give each reviewed operation a disposition: keep public, narrow its contract,
move to another owner, keep as internal collaboration, retain temporarily for a
named compatibility reason, or investigate reachability. Explain the concrete
consumer benefit and the behavior that must remain stable.

Keep external GraphQL/API/MCP contracts and serialized Oban names/args distinct
from internal Elixir APIs. Internal caller migration can remove an obsolete
facade function while the transport contract stays unchanged. Follow the
usual additive GraphQL evolution and preserve authorization, errors, precision, dates,
idempotency, and retry behavior unless a separate change is authorized.

Map existing proof to the operation's contract, not its implementation helpers.
Add the smallest missing oracle (with `design-elixir-tests`, and
`graphql-operation-contract-tests` for transport compatibility, when the
skills are installed). Do not replace independent transport or
authorization proof with a delegation assertion.

Return the operation matrix, actionable findings with file/caller evidence,
compatibility constraints, and a proposed minimal public API. Record unresolved
reachability, policy decisions, and checks actually run. Use
[domain-boundary-audit](../domain-boundary-audit/SKILL.md) for ownership
disputes. A migration needs its own authorization. Do not delete exports to meet a count target.
