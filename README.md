# Skills

Audit, product, marketing and engineering skills for coding agents. Most work in any language or stack; the Elixir and Phoenix groups are optional.

128 audit skills for software projects, `audit-tree`, which runs many of them in parallel, 6 product management skills, 9 marketing skills, 10 Elixir engineering skills and `install-code-rules`, which writes agent rules for a repository.

They work in Claude Code, Codex and other agents that read `SKILL.md`. Each audit covers one subject, looks for your project's rules before it judges and, by default, only writes a report: it edits code only when you ask. `domain-language-audit` also creates or updates your project's glossary file. The product skills change your tracker only when you ask. The marketing skills write copy and plans in the conversation, and publish or send nothing unless you ask. The engineering skills and `install-code-rules` write code, tests or rules when you use them.

There are five groups:

- [**General**](#general) (`skills/general`): 100 audits you can use across languages, plus `audit-tree` and `install-code-rules`. Pick audits that match your project. For example, `graphql-overfetch-audit` needs GraphQL and `query-plan-audit` targets PostgreSQL. Many include optional Elixir commands in `references/elixir.md`.
- [**Elixir**](#elixir) (`skills/elixir`): 28 audits specific to Elixir, Phoenix, Ecto, Oban and the BEAM.
- [**Elixir engineering**](#elixir-engineering) (`skills/elixir-engineering`): 10 skills: engineering rules, tests, queries, data scripts, a faster test suite and step-by-step refactors.
- [**Product**](#product) (`skills/product`): 6 skills to challenge ideas, write specs, cut scope, plan projects, turn audit findings into tickets and review a roadmap, in any stack and with any tracker.
- [**Marketing**](#marketing) (`skills/marketing`): 9 skills to understand customers, design and test a value proposition, and turn it into a clear brand story, page and funnel.

## Install

In an Elixir project, install the general and Elixir groups: the Elixir skills refer to general ones. In any other project, install the general group. The Elixir engineering, product and marketing groups work alone. Skill descriptions use context in every session.

### Claude Code

```
/plugin marketplace add gkpacker/skills
/plugin install general-code-audit@gkpacker-skills
/plugin install elixir-code-audit@gkpacker-skills
/plugin install elixir-engineering@gkpacker-skills
/plugin install product-management@gkpacker-skills
/plugin install marketing@gkpacker-skills
```

Plugin skills have a prefix, for example `/general-code-audit:domain-language-audit`.

### Claude Code on the web

Cloud sessions do not load the plugins installed on your computer. Add them to your account:

1. Open [claude.ai/customize/plugins](https://claude.ai/customize/plugins).
2. Select **Add > Add marketplace** and enter `gkpacker/skills`.
3. Turn on the plugins and start a new session.

Or install the skills in your project with the command below and commit the files it creates, including `.claude/skills/`.

### Codex and other agents

```sh
npx skills add gkpacker/skills                                             # all groups
npx skills add https://github.com/gkpacker/skills/tree/main/skills/general  # general only
npx skills add https://github.com/gkpacker/skills/tree/main/skills/elixir-engineering  # Elixir engineering only
npx skills add https://github.com/gkpacker/skills/tree/main/skills/product  # product only
npx skills add https://github.com/gkpacker/skills/tree/main/skills/marketing  # marketing only
```

You can also copy the skill folders into `.claude/skills/` (Claude Code) or `.agents/skills/` (Codex). Copy the folders inside `general`, `elixir`, `elixir-engineering`, `product` and `marketing`, not the groups themselves, and keep them side by side: some skills use files from others.

## Use

Ask for a skill by name:

> Use `domain-language-audit` on the orders context.

> Use `product-manager`: should we build shared carts?

> Use `review-brand-message` on our home page.

To run several, use the `audit-tree` skill. With the Codex CLI installed, there is also a command:

```sh
python3 <skill-dir>/scripts/launch.py --list
python3 <skill-dir>/scripts/launch.py --audit-only --skills domain-language-audit,context-map-audit
python3 <skill-dir>/scripts/launch.py --audit-only --skills test-audit,mocking-audit,flaky-test-audit
python3 <skill-dir>/scripts/launch.py --audit-only --skills general --max-agents 8
python3 <skill-dir>/scripts/launch.py --audit-only --skills elixir --max-agents 8
python3 <skill-dir>/scripts/launch.py --audit-only --skills all --max-agents 8 --dry-run
```

The `general` group includes `solid-audit`, `duplication-audit` and `magic-literal-audit`. If you previously invoked them through Claude Code's Elixir plugin, switch to the `general-code-audit:` prefix. Select `all` for both audit groups or `elixir` for the 28 specialized audits alone.

Each audit in `audit-tree` uses one agent. Start with a few. Use `--dry-run` to preview the selection and `--max-agents` to limit concurrent agents. This limit does not reduce the number of audits selected.

The report separates what is wrong today from what a refactor would help. For each proposal to centralize code, it counts the places you would fix now and after. It also shows which functions have tests that protect their behavior, starting with the ones it proposes to refactor. With `--apply`, missing tests come before the refactor, each correction gets a regression test, and the PR explains what changed and why. See [Safe refactor](skills/general/audit-tree/references/safe-refactor.md).

## General

### Architecture and DDD

| Skill | What it checks |
|---|---|
| [`domain-language-audit`](skills/general/domain-language-audit/SKILL.md) | Synonyms, homonyms and terms that differ between the code, the product copy and the business; keeps a glossary file |
| [`context-map-audit`](skills/general/context-map-audit/SKILL.md) | Subdomain classes and the kind of relationship between contexts and providers |
| [`domain-boundary-audit`](skills/general/domain-boundary-audit/SKILL.md) | Context cohesion and competing owners |
| [`domain-contract-audit`](skills/general/domain-contract-audit/SKILL.md) | Public API contracts and leaked internals |
| [`domain-events-audit`](skills/general/domain-events-audit/SKILL.md) | Implicit business facts and reactions that differ between write paths |
| [`aggregate-invariants-audit`](skills/general/aggregate-invariants-audit/SKILL.md) | Consistency owners, transitions and concurrency |
| [`cross-surface-policy-audit`](skills/general/cross-surface-policy-audit/SKILL.md) | Compare permissions and outcomes across user-facing surfaces |
| [`provider-signal-owner-audit`](skills/general/provider-signal-owner-audit/SKILL.md) | External provider signals parsed in more than one module |
| [`rule-owner-audit`](skills/general/rule-owner-audit/SKILL.md) | Business rules, literal lists and figures decided in more than one place |
| [`context-dependency-audit`](skills/general/context-dependency-audit/SKILL.md) | Trace cycles and access to private domain modules |
| [`schema-responsibility-audit`](skills/general/schema-responsibility-audit/SKILL.md) | Schemas and facades that hold logic owned by services, reads or translators, and polymorphic relations without foreign keys |
| [`presentation-boundary-audit`](skills/general/presentation-boundary-audit/SKILL.md) | Text, formatting and URLs built inside the domain instead of at the transport |
| [`entrypoint-centralization-audit`](skills/general/entrypoint-centralization-audit/SKILL.md) | Find workflows rebuilt across delivery channels |
| [`dependency-direction-audit`](skills/general/dependency-direction-audit/SKILL.md) | Trace policy dependencies on concrete infrastructure |

### Code quality

| Skill | What it checks |
|---|---|
| [`code-readability-audit`](skills/general/code-readability-audit/SKILL.md) | Misleading names, hidden effects, flags, call order and contradicting comments |
| [`change-coupling-audit`](skills/general/change-coupling-audit/SKILL.md) | Files that change together, hotspots and expensive decisions in Git history |
| [`duplication-audit`](skills/general/duplication-audit/SKILL.md) | Repeated code and business rules that can drift across consumers |
| [`dead-code-audit`](skills/general/dead-code-audit/SKILL.md) | Unused exports, obsolete delegates and test-only APIs |
| [`abstraction-audit`](skills/general/abstraction-audit/SKILL.md) | Missing shared concepts, oversized dependencies and narrow test doubles |
| [`solid-audit`](skills/general/solid-audit/SKILL.md) | Assess SOLID principles in modules, classes and workflows |
| [`magic-literal-audit`](skills/general/magic-literal-audit/SKILL.md) | Find unnamed thresholds, magic strings and scattered closed sets |
| [`metaprogramming-audit`](skills/general/metaprogramming-audit/SKILL.md) | Review macros, code generation and build inputs |
| [`behavioral-contract-audit`](skills/general/behavioral-contract-audit/SKILL.md) | Compare observable guarantees of interchangeable adapters |
| [`kiss-audit`](skills/general/kiss-audit/SKILL.md) | Simplify working code while preserving its contracts |
| [`yagni-audit`](skills/general/yagni-audit/SKILL.md) | Find speculative features and unused extension points |
| [`code-smell-audit`](skills/general/code-smell-audit/SKILL.md) | Diagnose misplaced behavior and coupled changes |
| [`cognitive-complexity-audit`](skills/general/cognitive-complexity-audit/SKILL.md) | Trace nested decisions and difficult control flow |
| [`law-of-demeter-audit`](skills/general/law-of-demeter-audit/SKILL.md) | Find callers coupled to distant object internals |
| [`tell-dont-ask-audit`](skills/general/tell-dont-ask-audit/SKILL.md) | Locate decisions made outside the responsible owner |
| [`command-query-separation-audit`](skills/general/command-query-separation-audit/SKILL.md) | Separate promised reads from state-changing commands |
| [`primitive-obsession-audit`](skills/general/primitive-obsession-audit/SKILL.md) | Identify primitives that erase domain distinctions |
| [`defensive-programming-audit`](skills/general/defensive-programming-audit/SKILL.md) | Check redundant guards and silent fallbacks |
| [`idiomatic-code-audit`](skills/general/idiomatic-code-audit/SKILL.md) | Check usage against language and project idioms |

### Types and contracts

| Skill | What it checks |
|---|---|
| [`money-types-audit`](skills/general/money-types-audit/SKILL.md) | Trace amounts, currencies, signs and units in types |
| [`invalid-states-audit`](skills/general/invalid-states-audit/SKILL.md) | Check constructors and impossible domain states |
| [`error-contract-audit`](skills/general/error-contract-audit/SKILL.md) | Check error propagation, rollback and caller handling |
| [`compiler-inference-audit`](skills/general/compiler-inference-audit/SKILL.md) | Review compiler inference and unreachable clauses |

### Data consistency

| Skill | What it checks |
|---|---|
| [`concurrency-audit`](skills/general/concurrency-audit/SKILL.md) | Lost updates, check-then-act races and duplicate work between concurrent actors |
| [`idempotency-audit`](skills/general/idempotency-audit/SKILL.md) | Repeated commands, lost responses and duplicate durable effects across retries |
| [`data-lifecycle-audit`](skills/general/data-lifecycle-audit/SKILL.md) | Reset, erasure, retention and delayed effects |
| [`time-calendar-audit`](skills/general/time-calendar-audit/SKILL.md) | Clock reads, timezone, custom period and period boundary errors |
| [`deploy-compatibility-audit`](skills/general/deploy-compatibility-audit/SKILL.md) | Old and new code running together during a rolling deploy, and rollback safety |
| [`post-commit-effects-audit`](skills/general/post-commit-effects-audit/SKILL.md) | Side effects inside a transaction, before the commit, or lost after it |

### Security

| Skill | What it checks |
|---|---|
| [`authorization-scope-audit`](skills/general/authorization-scope-audit/SKILL.md) | Principal, tenant scope and operation permissions |
| [`sensitive-data-audit`](skills/general/sensitive-data-audit/SKILL.md) | Trace secrets across inspection, logs and encoders |

### Reliability and operations

| Skill | What it checks |
|---|---|
| [`external-call-resilience-audit`](skills/general/external-call-resilience-audit/SKILL.md) | Timeouts, retries, idempotency and user-visible failure of provider calls and webhooks |
| [`operability-audit`](skills/general/operability-audit/SKILL.md) | Failures that leave no log, metric, alert or way to diagnose and repair |
| [`telemetry-cost-audit`](skills/general/telemetry-cost-audit/SKILL.md) | Measure handler overhead, series growth and exporter drains |
| [`backpressure-audit`](skills/general/backpressure-audit/SKILL.md) | Trace queue limits and behavior under excess load |
| [`graceful-degradation-audit`](skills/general/graceful-degradation-audit/SKILL.md) | Check behavior when optional dependencies fail |
| [`graceful-shutdown-audit`](skills/general/graceful-shutdown-audit/SKILL.md) | Verify drain order and interrupted work recovery |
| [`resource-lifecycle-audit`](skills/general/resource-lifecycle-audit/SKILL.md) | Trace acquisition and cleanup on every exit path |
| [`disaster-recovery-audit`](skills/general/disaster-recovery-audit/SKILL.md) | Check restore evidence against recovery objectives |

### Database and reads

| Skill | What it checks |
|---|---|
| [`repeated-read-audit`](skills/general/repeated-read-audit/SKILL.md) | Equivalent reads and repeated work within a request, event or job |
| [`multi-owner-read-audit`](skills/general/multi-owner-read-audit/SKILL.md) | Find reads repeated across the owners of one operation |
| [`aggregate-batching-audit`](skills/general/aggregate-batching-audit/SKILL.md) | Batch aggregate totals across periods and categories |
| [`incremental-computation-audit`](skills/general/incremental-computation-audit/SKILL.md) | Bound recomputation across windows, backfills and retries |
| [`runtime-query-audit`](skills/general/runtime-query-audit/SKILL.md) | Measure SQL fan-out and repeated reads per operation |
| [`query-plan-audit`](skills/general/query-plan-audit/SKILL.md) | Separate PostgreSQL planning, scans and execution costs |
| [`query-budget-audit`](skills/general/query-budget-audit/SKILL.md) | Check SQL growth limits for requests and workers |
| [`preload-audit`](skills/general/preload-audit/SKILL.md) | Trace ORM association loads, joins and N+1 reads |
| [`graphql-overfetch-audit`](skills/general/graphql-overfetch-audit/SKILL.md) | Trace work for unselected GraphQL fields |
| [`database-maintenance-audit`](skills/general/database-maintenance-audit/SKILL.md) | Inspect pruning, retention and database maintenance costs |
| [`migration-safety-audit`](skills/general/migration-safety-audit/SKILL.md) | Assess migration locks, rewrites and backfill risk |
| [`database-integrity-audit`](skills/general/database-integrity-audit/SKILL.md) | Verify constraints across all write paths |
| [`index-efficiency-audit`](skills/general/index-efficiency-audit/SKILL.md) | Assess redundant indexes and their write costs |
| [`transaction-boundary-audit`](skills/general/transaction-boundary-audit/SKILL.md) | Check commit scope and partial persistence |
| [`pagination-audit`](skills/general/pagination-audit/SKILL.md) | Check page boundaries, stable ordering and cursor use |

### Performance

| Skill | What it checks |
|---|---|
| [`production-performance-audit`](skills/general/production-performance-audit/SKILL.md) | Rank production costs and compare deployed versions |
| [`runtime-regression-audit`](skills/general/runtime-regression-audit/SKILL.md) | Compare runtime budgets and outputs on matched inputs |
| [`memory-retention-audit`](skills/general/memory-retention-audit/SKILL.md) | Trace memory growth to object, queue and cache lifetimes |
| [`cache-efficiency-audit`](skills/general/cache-efficiency-audit/SKILL.md) | Measure misses, expiry, invalidation and duplicate loads |
| [`serialization-audit`](skills/general/serialization-audit/SKILL.md) | Measure encoded payload sizes and serialization costs |
| [`application-startup-audit`](skills/general/application-startup-audit/SKILL.md) | Separate compilation, application boot and readiness |
| [`compile-dependency-audit`](skills/general/compile-dependency-audit/SKILL.md) | Trace build dependencies and incremental rebuilds |

### APIs

| Skill | What it checks |
|---|---|
| [`api-design-audit`](skills/general/api-design-audit/SKILL.md) | Review API semantics and consistency across operations |
| [`api-compatibility-audit`](skills/general/api-compatibility-audit/SKILL.md) | Detect breaking changes for existing API clients |
| [`api-documentation-audit`](skills/general/api-documentation-audit/SKILL.md) | Compare API examples and schemas with real behavior |

### Interface

| Skill | What it checks |
|---|---|
| [`page-accessibility-audit`](skills/general/page-accessibility-audit/SKILL.md) | Keyboard, focus, accessible names, contrast and motion across a whole page |
| [`i18n-completeness-audit`](skills/general/i18n-completeness-audit/SKILL.md) | Hard-coded copy, empty translations and locale-unsafe formatting across surfaces |

### Tests

| Skill | What it checks |
|---|---|
| [`mutation-coverage-audit`](skills/general/mutation-coverage-audit/SKILL.md) | Find surviving mutants and missing owner test paths |
| [`property-testing-audit`](skills/general/property-testing-audit/SKILL.md) | Test domain invariants with bounded generated inputs |
| [`test-audit`](skills/general/test-audit/SKILL.md) | Map business behavior to meaningful assertions and find functions with no protecting test |
| [`test-smell-audit`](skills/general/test-smell-audit/SKILL.md) | Find tests that obscure intent or failure causes |
| [`test-isolation-audit`](skills/general/test-isolation-audit/SKILL.md) | Trace state leaks and order-dependent tests |
| [`flaky-test-audit`](skills/general/flaky-test-audit/SKILL.md) | Diagnose inconsistent outcomes on the same revision |
| [`mocking-audit`](skills/general/mocking-audit/SKILL.md) | Check test doubles against real collaborator behavior |
| [`test-design-feedback-audit`](skills/general/test-design-feedback-audit/SKILL.md) | Read hard-to-write tests as evidence about the design |
| [`test-pyramid-audit`](skills/general/test-pyramid-audit/SKILL.md) | Review coverage distribution across test layers |
| [`test-performance-audit`](skills/general/test-performance-audit/SKILL.md) | Attribute suite time to setup, work and waiting |
| [`contract-testing-audit`](skills/general/contract-testing-audit/SKILL.md) | Check consumer expectations against provider behavior |

### Engineering and maintenance

| Skill | What it checks |
|---|---|
| [`configuration-audit`](skills/general/configuration-audit/SKILL.md) | Trace effective settings across environments |
| [`feature-flag-audit`](skills/general/feature-flag-audit/SKILL.md) | Review rollout decisions and expired flag paths |
| [`dependency-hygiene-audit`](skills/general/dependency-hygiene-audit/SKILL.md) | Review dependency use, scope and maintenance cost |
| [`documentation-drift-audit`](skills/general/documentation-drift-audit/SKILL.md) | Verify instructions and examples against the code |
| [`ci-efficiency-audit`](skills/general/ci-efficiency-audit/SKILL.md) | Find wasted CI work and delays on the critical path |
| [`build-reproducibility-audit`](skills/general/build-reproducibility-audit/SKILL.md) | Trace build variance to missing or unstable inputs |
| [`developer-experience-audit`](skills/general/developer-experience-audit/SKILL.md) | Trace friction from setup to the first verified change |
| [`technical-debt-audit`](skills/general/technical-debt-audit/SKILL.md) | Prioritize workarounds by ongoing cost and risk |

### Text for agents

| Skill | What it checks |
|---|---|
| [`agent-text-audit`](skills/general/agent-text-audit/SKILL.md) | Agent instructions that cost context without changing behavior |
| [`install-code-rules`](skills/general/install-code-rules/SKILL.md) | Not an audit: writes the few path-scoped agent rules a repository needs |

### Orchestration

| Skill | What it does |
|---|---|
| [`audit-tree`](skills/general/audit-tree/SKILL.md) | Run a selection of audits in parallel, with optional implementation |

## Elixir

### Code quality

| Skill | What it checks |
|---|---|
| [`elixir-polymorphism-audit`](skills/elixir/elixir-polymorphism-audit/SKILL.md) | Choose protocols, behaviours or explicit clauses |
| [`elixir-anti-patterns-audit`](skills/elixir/elixir-anti-patterns-audit/SKILL.md) | Check Elixir code against documented anti-patterns |
| [`pattern-matching-audit`](skills/elixir/pattern-matching-audit/SKILL.md) | Review Elixir match coverage and clause ordering |
| [`with-clause-audit`](skills/elixir/with-clause-audit/SKILL.md) | Trace Elixir with failures to the step that produced them |

### Types and contracts

| Skill | What it checks |
|---|---|
| [`elixir-types-audit`](skills/elixir/elixir-types-audit/SKILL.md) | Check value objects, typespecs and opaque boundaries |
| [`ecto-types-audit`](skills/elixir/ecto-types-audit/SKILL.md) | Verify Ecto cast, dump, load and equality contracts |
| [`atom-modeling-audit`](skills/elixir/atom-modeling-audit/SKILL.md) | Choose strings, closed atom types and Ecto enums |
| [`atom-safety-audit`](skills/elixir/atom-safety-audit/SKILL.md) | Trace atom creation and validate external input |
| [`typespec-coverage-audit`](skills/elixir/typespec-coverage-audit/SKILL.md) | Find missing and removed public Elixir specs |
| [`typespec-precision-audit`](skills/elixir/typespec-precision-audit/SKILL.md) | Replace vague contracts with verified domain shapes |
| [`nil-contract-audit`](skills/elixir/nil-contract-audit/SKILL.md) | Find types that allow a nil nobody produces or deny one that production holds |
| [`dialyzer-suppressions-audit`](skills/elixir/dialyzer-suppressions-audit/SKILL.md) | Review Dialyzer exclusions and stale warning filters |

### Reliability and operations

| Skill | What it checks |
|---|---|
| [`otp-reliability-audit`](skills/elixir/otp-reliability-audit/SKILL.md) | Check process ownership, timeouts and stale messages |
| [`oban-runtime-audit`](skills/elixir/oban-runtime-audit/SKILL.md) | Compare job backlog, wait time, retries and run duration |
| [`supervision-tree-audit`](skills/elixir/supervision-tree-audit/SKILL.md) | Verify OTP restart scope and child dependencies |
| [`genserver-necessity-audit`](skills/elixir/genserver-necessity-audit/SKILL.md) | Assess the need for a serialized process boundary |
| [`task-concurrency-audit`](skills/elixir/task-concurrency-audit/SKILL.md) | Check Task lifetimes, limits and failure handling |
| [`oban-worker-audit`](skills/elixir/oban-worker-audit/SKILL.md) | Review job arguments, uniqueness and retry decisions |

### Database and reads

| Skill | What it checks |
|---|---|
| [`ecto-pool-audit`](skills/elixir/ecto-pool-audit/SKILL.md) | Separate Ecto checkout wait from database and decode time |
| [`ecto-changeset-audit`](skills/elixir/ecto-changeset-audit/SKILL.md) | Review casting, validation and persistence errors |

### Performance

| Skill | What it checks |
|---|---|
| [`beam-performance-audit`](skills/elixir/beam-performance-audit/SKILL.md) | Measure copies, retained binaries and repeated work |
| [`process-pressure-audit`](skills/elixir/process-pressure-audit/SKILL.md) | Measure BEAM queue pressure and active process work |

### Interface

| Skill | What it checks |
|---|---|
| [`liveview-component-audit`](skills/elixir/liveview-component-audit/SKILL.md) | LiveView components, reusable control ownership, Storybook coverage and UI contracts |
| [`liveview-runtime-audit`](skills/elixir/liveview-runtime-audit/SKILL.md) | Measure connected LiveView events and process lifetime |
| [`liveview-assigns-audit`](skills/elixir/liveview-assigns-audit/SKILL.md) | Check assign ownership and HEEx change tracking |

### Tests

| Skill | What it checks |
|---|---|
| [`ecto-sandbox-audit`](skills/elixir/ecto-sandbox-audit/SKILL.md) | Verify SQL Sandbox ownership across test processes |
| [`exunit-assertion-audit`](skills/elixir/exunit-assertion-audit/SKILL.md) | Find ExUnit tests that pass without checking their promise |
| [`exunit-setup-audit`](skills/elixir/exunit-setup-audit/SKILL.md) | Find ExUnit setup that is copied or that bypasses the application |

## Elixir engineering

| Skill | What it does |
|---|---|
| [`elixir-rules`](skills/elixir-engineering/elixir-rules/SKILL.md) | Rules to write and review Elixir code, opened by subject |
| [`design-elixir-tests`](skills/elixir-engineering/design-elixir-tests/SKILL.md) | Design focused, durable ExUnit tests at the right layer |
| [`speed-up-exunit-suite`](skills/elixir-engineering/speed-up-exunit-suite/SKILL.md) | Profile, speed up and stabilize ExUnit tests in rounds |
| [`graphql-operation-contract-tests`](skills/elixir-engineering/graphql-operation-contract-tests/SKILL.md) | Test Absinthe operations with one client-shaped document each |
| [`composable-queries`](skills/elixir-engineering/composable-queries/SKILL.md) | Build Ecto reads as pipelines of small, named steps |
| [`iex-scripts`](skills/elixir-engineering/iex-scripts/SKILL.md) | Write safe IEx scripts for data repairs and backfills |

### Refactors

These fix problems that audits such as `entrypoint-centralization-audit` and `oban-worker-audit` find. They assume a domain layer with services or contexts, and follow your project's layering when it differs.

| Skill | What it does |
|---|---|
| [`entry-point-orchestration`](skills/elixir-engineering/entry-point-orchestration/SKILL.md) | Move a workflow rebuilt by several entrypoints into one service |
| [`repository-query-migration`](skills/elixir-engineering/repository-query-migration/SKILL.md) | Move Ecto access into Queries and Repository modules |
| [`thin-oban-worker-migration`](skills/elixir-engineering/thin-oban-worker-migration/SKILL.md) | Move business logic out of Oban workers |
| [`form-module-migration`](skills/elixir-engineering/form-module-migration/SKILL.md) | Move LiveView form logic into its own module |

## Product

The skills find the tracker your project uses (Linear, Jira, GitHub Issues or another), map its fields and relate new tickets to existing ones.

- **From an idea:** `product-manager` > `write-spec` > `cut-scope` > `plan-project`
- **From an audit:** `audit-tree` or any audit > `plan-audit-fixes`

Use only the steps you need.

| Skill | What it does |
|---|---|
| [`product-manager`](skills/product/product-manager/SKILL.md) | Challenge a product idea and recommend what to build |
| [`write-spec`](skills/product/write-spec/SKILL.md) | Turn an idea into a short spec with a first milestone |
| [`cut-scope`](skills/product/cut-scope/SKILL.md) | Reduce a plan to the smallest version worth shipping |
| [`plan-project`](skills/product/plan-project/SKILL.md) | Turn an agreed scope into milestones and ready tickets |
| [`plan-audit-fixes`](skills/product/plan-audit-fixes/SKILL.md) | Turn audit findings into a short, ordered set of tickets |
| [`review-roadmap`](skills/product/review-roadmap/SKILL.md) | Decide what to build next, defer and drop |

## Marketing

- **New offer:** `profile-customer` > `design-value-proposition` > `test-value-proposition`
- **New message:** `write-brand-story` > `write-one-liner` > `write-landing-page` > `plan-sales-funnel`
- **Something exists already:** `review-value-proposition` for the offer, `review-brand-message` for the words

Use only the steps you need. The skills mark assumptions and missing proof instead of inventing customers, numbers or testimonials.

### Value proposition

| Skill | What it does |
|---|---|
| [`profile-customer`](skills/marketing/profile-customer/SKILL.md) | Map a segment's jobs, pains and gains from evidence |
| [`design-value-proposition`](skills/marketing/design-value-proposition/SKILL.md) | Connect a product to the jobs, pains and gains that matter |
| [`review-value-proposition`](skills/marketing/review-value-proposition/SKILL.md) | Assess a value proposition and compare it with alternatives |
| [`test-value-proposition`](skills/marketing/test-value-proposition/SKILL.md) | Turn risky assumptions into small tests with a clear threshold |

### Brand story

| Skill | What it does |
|---|---|
| [`write-brand-story`](skills/marketing/write-brand-story/SKILL.md) | Turn an offer into a clear story with the customer as the hero |
| [`write-one-liner`](skills/marketing/write-one-liner/SKILL.md) | Say what a business does in one clear, repeatable sentence |
| [`write-landing-page`](skills/marketing/write-landing-page/SKILL.md) | Write a page that is clear in seconds and leads to one action |
| [`plan-sales-funnel`](skills/marketing/plan-sales-funnel/SKILL.md) | Plan the lead magnet, emails, testimonials and referrals |
| [`review-brand-message`](skills/marketing/review-brand-message/SKILL.md) | Find where a page, ad or email confuses the customer |

These skills are an independent interpretation, in original words, of ideas from *Value Proposition Design* (Alexander Osterwalder, Yves Pigneur, Greg Bernarda and Alan Smith) and *Building a StoryBrand* and *Marketing Made Simple* (Donald Miller; the second with J.J. Peterson). They are not affiliated with or endorsed by the authors, Strategyzer or StoryBrand, whose names and trademarks belong to their owners. Read the books for the full methods.

## License

[MIT](LICENSE). You can use, change and sell these skills. Keep the copyright and license notice in copies or substantial portions.
