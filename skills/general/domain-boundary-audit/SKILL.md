---
name: domain-boundary-audit
description: Audit context cohesion, domain ownership, and oversized facades. Use when reviewing god modules, competing domain owners, dependency cycles, or a proposed context split. Use entrypoint-centralization-audit for duplicated workflows across transports.
---

# Domain Boundary Audit

Determine which capabilities belong together before proposing modules or moves.
A clean dependency graph does not establish a coherent domain. A facade made
of delegates can still expose an oversized, unrelated public API.

## Scope and authority

An audit request authorizes inspection and a report, not refactoring, policy
changes, new tickets, or external actions. Store working evidence in an untracked
scratch directory unless another destination is requested; report inline if file access is unavailable.
Honor an existing implementation
request without asking for the same authorization again.

Read `AGENTS.md`, `CLAUDE.md` and the applicable rules, especially any on data
access, context boundaries, service naming, shared helpers and atomic writes.
Load the rules for the audited domain. Keep uncertain product decisions open.

Distinguish a business bounded context, a code namespace, a public API
module, an aggregate, and a deployment unit. None determines the others by
itself. A table, screen, provider name, or large file is not sufficient evidence
for a new bounded context. This audit does not imply microservices.

## Inventory capabilities and consumers

Read the complete facade, delegation targets, and representative implementations.
Inventory public operations by function and arity; distinguish multiple clauses,
default arguments, delegates, generated APIs, and actual callable operations.
Line counts and textual definition counts are leads, not a size threshold.

For each capability record:

| Capability / meaning | Public operations | Callers | Invariants and lifecycle | Data / writer | Dependencies and effects | Evidence |
| --- | --- | --- | --- | --- | --- | --- |

Trace callers across web, GraphQL, other APIs, AI/MCP, workers, other domains,
and operator code in scope. Include aliases, captures, registries, serialized
module names, and dynamic dispatch when deciding whether an API is unused.
Inspect consumers' actual subsets of the API, not only total reference counts.

Start from the context the request names. For an open scope, rank the top-level modules by public
operations and pure delegates. Treat current organization as
evidence, not a target architecture. Data-access inventories find leads; they do
not measure domain cohesion.

## Evaluate candidate boundaries

Group capabilities using vocabulary, lifecycle, business decisions, shared
invariants, writer ownership, and consumer needs. Use focused git history when
co-change evidence can resolve a question; co-change alone does not prove cohesion.

For each proposed group, test:

- Can its purpose and authoritative data be stated without naming a UI screen?
- Do the same rules and lifecycle apply inside the group? Does one term change
  meaning across groups? Resolve ambiguous vocabulary with the product owner.
- Which writes must commit together, and who currently owns that transaction?
  Use [aggregate-invariants-audit](../aggregate-invariants-audit/SKILL.md) for unresolved consistency boundaries.
- Do callers need complete workflows or low-level primitives to assemble them?
  Identify orchestration that would remain after a split.
- Which dependencies cross the proposed boundary, in which direction, and why?
  Include shared tables, schema coupling, synchronous cycles, events, and providers.
- Would the split reduce unrelated public capabilities, or only rename a large
  facade and preserve all of its delegates elsewhere?

Compare retaining the context, extracting a cohesive internal service/read model,
and creating a distinct context with its own API. A cohesive context can need
smaller implementation modules without needing a new bounded context.
Avoid a mandatory context per entity or a universal maximum number of functions.

## Check rules and executable boundaries

Find the guards the project already has: architecture tests, declared
module boundaries, lint rules and their exception lists. In an Elixir project, use
[references/elixir.md](references/elixir.md) for this step and to rank the modules.
Record what their inventories and exceptions enforce. Passing them proves
neither semantic ownership nor a small, useful public contract. Declared legacy
references are known debt, not approved public APIs. Check new or expanded edges
and module-valued references; preserve any no-growth gate during migration.
Distinguish logical namespace ownership from the coarser compiler boundary, and
do not report recorded cycles as resolved.

Follow the project's rule for cross-context access, when it has one (commonly:
calls go through the owning facade and data access stays private). A new context
can have its own facade. Treat parallel public API modules inside one context as
a separate architecture proposal, not an available migration pattern, unless the
project sanctions them; do not silently authorize direct calls to internals.
Report any required rule or guard change with its rationale and affected
consumers. Adding a delegate can repair access through the owner, but does not
establish cohesion or justify growing the facade indefinitely. Never widen a
boundary's exports or exception list merely to accommodate existing violations.

## Deliver the assessment

Return the capability matrix, current and proposed dependency diagrams, and a
ranked decision for each candidate: retain, extract internally, split context,
or unresolved. Label proposed diagrams as proposals. Cite source and caller
paths, invariant owners, expected API reduction, compatibility obligations,
and the smallest coherent migration unit. Counts support the decision; they
are not the acceptance criterion.

Separate verified ownership conflicts, missing proof, and design alternatives.
State the inspected scope and checks actually run. Do not call the architecture
validated from a source inventory. An accepted migration is separate work; do
not start it from an audit-only request.

When a repair moves, merges, splits or rewrites code, follow [safe-refactor.md](../audit-tree/references/safe-refactor.md): check the tests of each function it changes, and report what is wrong today separately from what the refactor helps.
