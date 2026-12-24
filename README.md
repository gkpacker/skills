# Skills

73 skills de auditoria para projetos Elixir e Phoenix, e o `audit-tree`, que roda várias em paralelo.

Funcionam no Claude Code, no Codex e em outros agentes que leem `SKILL.md`. Cada skill cobre um assunto, procura as regras do seu projeto antes de julgar e, por padrão, só gera um relatório: ela edita código apenas quando você pede. As instruções estão em inglês.

## Instalar

```sh
npx skills add gkpacker/skills
```

Ou copie as pastas de `skills/` para `.claude/skills/` (Claude Code) ou `.agents/skills/` (Codex). Mantenha as pastas lado a lado: algumas skills usam arquivos de outras.

## Usar

Peça pelo nome:

> Use a `domain-language-audit` no contexto de pedidos.

Para rodar várias, use a skill `audit-tree`. Com o Codex CLI instalado, há também um comando:

```sh
python3 <pasta-da-skill>/scripts/launch.py --list
python3 <pasta-da-skill>/scripts/launch.py --audit-only --skills domain-language-audit,context-map-audit
```

Cada audit do `audit-tree` é um agente e consome tokens. Comece com poucos.

## Skills

### Arquitetura e DDD

| Skill | O que verifica |
|---|---|
| [`domain-language-audit`](skills/domain-language-audit/SKILL.md) | Synonyms, homonyms and code terms that differ from the business language |
| [`context-map-audit`](skills/context-map-audit/SKILL.md) | Subdomain classes and the kind of relationship between contexts and providers |
| [`domain-boundary-audit`](skills/domain-boundary-audit/SKILL.md) | Context cohesion and competing owners |
| [`domain-contract-audit`](skills/domain-contract-audit/SKILL.md) | Public API contracts and leaked internals |
| [`domain-events-audit`](skills/domain-events-audit/SKILL.md) | Implicit business facts and reactions that differ between write paths |
| [`aggregate-invariants-audit`](skills/aggregate-invariants-audit/SKILL.md) | Consistency owners, transitions and concurrency |
| [`context-dependency-audit`](skills/context-dependency-audit/SKILL.md) | Trace cycles and access to private domain modules |
| [`cross-surface-policy-audit`](skills/cross-surface-policy-audit/SKILL.md) | Compare permissions and outcomes across user-facing surfaces |
| [`schema-responsibility-audit`](skills/schema-responsibility-audit/SKILL.md) | Schemas and facades that hold logic owned by services, reads or translators, and polymorphic relations without foreign keys |
| [`presentation-boundary-audit`](skills/presentation-boundary-audit/SKILL.md) | Text, formatting and URLs built inside the domain instead of at the transport |
| [`provider-signal-owner-audit`](skills/provider-signal-owner-audit/SKILL.md) | External provider signals parsed in more than one module |
| [`rule-owner-audit`](skills/rule-owner-audit/SKILL.md) | Business rules, literal lists and figures decided in more than one place |

### Qualidade do código

| Skill | O que verifica |
|---|---|
| [`code-readability-audit`](skills/code-readability-audit/SKILL.md) | Misleading names, hidden effects, flags, call order and contradicting comments |
| [`change-coupling-audit`](skills/change-coupling-audit/SKILL.md) | Files that change together, hotspots and expensive decisions in Git history |
| [`duplication-audit`](skills/duplication-audit/SKILL.md) | Repeated code and business rules that can drift across consumers |
| [`dead-code-audit`](skills/dead-code-audit/SKILL.md) | Unused exports, obsolete delegates and test-only APIs |
| [`abstraction-audit`](skills/abstraction-audit/SKILL.md) | Missing shared concepts, oversized dependencies and narrow test doubles |
| [`solid-audit`](skills/solid-audit/SKILL.md) | Assess SOLID principles in Elixir modules and workflows |
| [`magic-literal-audit`](skills/magic-literal-audit/SKILL.md) | Magic strings and numbers, and closed sets kept as strings instead of atoms |
| [`metaprogramming-audit`](skills/metaprogramming-audit/SKILL.md) | Review macros, guards and compile-time resources |
| [`elixir-polymorphism-audit`](skills/elixir-polymorphism-audit/SKILL.md) | Choose protocols, behaviours or explicit clauses |
| [`behavioral-contract-audit`](skills/behavioral-contract-audit/SKILL.md) | Compare observable guarantees of interchangeable adapters |

### Tipos e contratos

| Skill | O que verifica |
|---|---|
| [`elixir-types-audit`](skills/elixir-types-audit/SKILL.md) | Check value objects, typespecs and opaque boundaries |
| [`ecto-types-audit`](skills/ecto-types-audit/SKILL.md) | Verify Ecto cast, dump, load and equality contracts |
| [`money-types-audit`](skills/money-types-audit/SKILL.md) | Trace amounts, currencies, signs and units in types |
| [`invalid-states-audit`](skills/invalid-states-audit/SKILL.md) | Check constructors and impossible domain states |
| [`atom-modeling-audit`](skills/atom-modeling-audit/SKILL.md) | Choose strings, closed atom types and Ecto enums |
| [`atom-safety-audit`](skills/atom-safety-audit/SKILL.md) | Trace atom creation and validate external input |
| [`error-contract-audit`](skills/error-contract-audit/SKILL.md) | Check error tuples, rollback and caller handling |
| [`typespec-coverage-audit`](skills/typespec-coverage-audit/SKILL.md) | Find missing and removed public Elixir specs |
| [`typespec-precision-audit`](skills/typespec-precision-audit/SKILL.md) | Replace vague contracts with verified domain shapes |
| [`dialyzer-suppressions-audit`](skills/dialyzer-suppressions-audit/SKILL.md) | Review Dialyzer exclusions and stale warning filters |
| [`compiler-inference-audit`](skills/compiler-inference-audit/SKILL.md) | Review compiler inference and unreachable clauses |

### Consistência dos dados

| Skill | O que verifica |
|---|---|
| [`concurrency-audit`](skills/concurrency-audit/SKILL.md) | Lost updates, check-then-act races and duplicate work between concurrent actors |
| [`idempotency-audit`](skills/idempotency-audit/SKILL.md) | Repeated commands, lost responses and duplicate durable effects across retries |
| [`post-commit-effects-audit`](skills/post-commit-effects-audit/SKILL.md) | Side effects inside a transaction, before the commit, or lost after it |
| [`data-lifecycle-audit`](skills/data-lifecycle-audit/SKILL.md) | Reset, erasure, retention and delayed effects |
| [`time-calendar-audit`](skills/time-calendar-audit/SKILL.md) | Clock reads, timezone, custom period and period boundary errors |
| [`deploy-compatibility-audit`](skills/deploy-compatibility-audit/SKILL.md) | Old and new code running together during a rolling deploy, and rollback safety |

### Segurança

| Skill | O que verifica |
|---|---|
| [`authorization-scope-audit`](skills/authorization-scope-audit/SKILL.md) | Principal, tenant scope and operation permissions |
| [`sensitive-data-audit`](skills/sensitive-data-audit/SKILL.md) | Trace secrets across inspection, logs and encoders |

### Confiabilidade e operação

| Skill | O que verifica |
|---|---|
| [`external-call-resilience-audit`](skills/external-call-resilience-audit/SKILL.md) | Timeouts, retries, idempotency and user-visible failure of provider calls and webhooks |
| [`otp-reliability-audit`](skills/otp-reliability-audit/SKILL.md) | Check process ownership, timeouts and stale messages |
| [`oban-runtime-audit`](skills/oban-runtime-audit/SKILL.md) | Compare job backlog, wait time, retries and run duration |
| [`operability-audit`](skills/operability-audit/SKILL.md) | Failures that leave no log, metric, alert or way to diagnose and repair |
| [`telemetry-cost-audit`](skills/telemetry-cost-audit/SKILL.md) | Measure handler overhead, series growth and exporter drains |

### Banco e leituras

| Skill | O que verifica |
|---|---|
| [`runtime-query-audit`](skills/runtime-query-audit/SKILL.md) | Measure SQL fan-out and repeated reads per operation |
| [`query-plan-audit`](skills/query-plan-audit/SKILL.md) | Separate PostgreSQL planning, scans and execution costs |
| [`query-budget-audit`](skills/query-budget-audit/SKILL.md) | Check SQL growth limits for requests and workers |
| [`preload-audit`](skills/preload-audit/SKILL.md) | Trace Ecto association loads, per-row reads, join reuse and row multiplication |
| [`graphql-overfetch-audit`](skills/graphql-overfetch-audit/SKILL.md) | Trace work for unselected Absinthe fields |
| [`repeated-read-audit`](skills/repeated-read-audit/SKILL.md) | Equivalent reads and repeated work within a request, event or job |
| [`multi-owner-read-audit`](skills/multi-owner-read-audit/SKILL.md) | Find reads repeated across the owners of one operation |
| [`aggregate-batching-audit`](skills/aggregate-batching-audit/SKILL.md) | Batch aggregate totals across periods and categories |
| [`incremental-computation-audit`](skills/incremental-computation-audit/SKILL.md) | Bound recomputation across windows, backfills and retries |
| [`ecto-pool-audit`](skills/ecto-pool-audit/SKILL.md) | Separate Ecto checkout wait from database and decode time |
| [`database-maintenance-audit`](skills/database-maintenance-audit/SKILL.md) | Inspect pruning, retention and database maintenance costs |

### Performance

| Skill | O que verifica |
|---|---|
| [`production-performance-audit`](skills/production-performance-audit/SKILL.md) | Rank production costs and compare deployed versions |
| [`runtime-regression-audit`](skills/runtime-regression-audit/SKILL.md) | Compare runtime budgets and outputs on matched inputs |
| [`beam-performance-audit`](skills/beam-performance-audit/SKILL.md) | Measure copies, retained binaries and repeated work |
| [`process-pressure-audit`](skills/process-pressure-audit/SKILL.md) | Measure BEAM queue pressure and active process work |
| [`memory-retention-audit`](skills/memory-retention-audit/SKILL.md) | Trace memory growth to process, ETS and cache lifetimes |
| [`cache-efficiency-audit`](skills/cache-efficiency-audit/SKILL.md) | Measure misses, expiry, invalidation and duplicate loads |
| [`serialization-audit`](skills/serialization-audit/SKILL.md) | Measure encoded payload sizes and serialization costs |
| [`application-startup-audit`](skills/application-startup-audit/SKILL.md) | Separate compilation, application boot and readiness |
| [`compile-dependency-audit`](skills/compile-dependency-audit/SKILL.md) | Measure xref edges and compilation fan-out |

### Interface

| Skill | O que verifica |
|---|---|
| [`liveview-component-audit`](skills/liveview-component-audit/SKILL.md) | LiveView components, reusable control ownership, Storybook coverage and UI contracts |
| [`liveview-runtime-audit`](skills/liveview-runtime-audit/SKILL.md) | Measure connected LiveView events and process lifetime |
| [`page-accessibility-audit`](skills/page-accessibility-audit/SKILL.md) | Keyboard, focus, accessible names, contrast and motion across a whole page |
| [`i18n-completeness-audit`](skills/i18n-completeness-audit/SKILL.md) | Hard-coded copy, empty translations and locale-unsafe formatting across surfaces |

### Testes

| Skill | O que verifica |
|---|---|
| [`mutation-coverage-audit`](skills/mutation-coverage-audit/SKILL.md) | Find surviving mutants and missing owner test paths |
| [`property-testing-audit`](skills/property-testing-audit/SKILL.md) | Test domain invariants with bounded StreamData inputs |

### Texto para agentes

| Skill | O que verifica |
|---|---|
| [`agent-text-audit`](skills/agent-text-audit/SKILL.md) | Agent instructions that cost context without changing behavior |
