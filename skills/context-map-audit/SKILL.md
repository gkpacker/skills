---
name: context-map-audit
description: Map subdomains and the relationships between bounded contexts and external systems. Use to classify core, supporting and generic subdomains, find a missing anti-corruption layer, a shared kernel nobody owns, a provider model that leaks into the domain, or modeling effort spent in the wrong place.
---

# Context Map Audit

Read AGENTS.md, CLAUDE.md and the project's boundary and data-access rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

`domain-boundary-audit` judges the cohesion of one context and `context-dependency-audit` counts edges. This audit names what each relationship is and whether that is the right one.

## 1. Classify the subdomains

List the contexts, from the top-level modules and the project's docs. Classify the business capability, not the folder:

| Class | Test |
|---|---|
| Core | Customers choose the product for this. A competitor cannot buy it |
| Supporting | Needed and specific to this business, but not a reason to choose it |
| Generic | Solved the same way everywhere: identity, billing, mail, files |

Give evidence (positioning docs, pricing, usage) and mark a guess as a guess. With no positioning document, use the pricing page, the plan limits and the README. The product owner confirms the classification.

Then compare it with the investment: `git log --since='6 months ago' --format= --name-only -- lib | sort | uniq -c | sort -rn`, code size, and test depth. Report a core subdomain with a thin model, and a generic one with a rich custom model that a library or provider could replace.

## 2. Name each relationship

For each pair with real traffic, and each external system, read the calls, schemas, structs and messages that cross.

| Relationship | Sign in the code | Risk to check |
|---|---|---|
| Partnership | Two contexts change together and call each other | No owner for the joint rule |
| Shared kernel | Both use the same schema or value module | Does it stay small, and who approves a change? |
| Customer and supplier | One exposes a function made for the other | Does the supplier know its consumers' needs and tests? |
| Conformist | The consumer uses the supplier's structs as they are | Fine for a generic supplier; costly for a core consumer |
| Anti-corruption layer | A translator returns the consumer's own types | Is it complete, or do raw fields pass through? |
| Published language | A documented, versioned contract: API, event, webhook | Does it expose internal schemas? |
| Separate ways | No integration, on purpose | Is the duplication still cheaper than the link? |

State who is upstream: the side whose model change breaks the other.

```sh
rg -n 'MyApp\.Provider\b' lib -g '!lib/my_app/provider/**'   # who calls into a provider's namespace
rg -n '(belongs_to|has_one|has_many) :\w+, ' lib/my_app/<context>  # then resolve each alias to its context
rg -n '\["[a-zA-Z_]+"\]' lib/my_app/<core context>          # raw provider keys; leave out tool and form params
```

Run them per context or provider; over all of `lib` they return noise. When several providers feed one concept, compare how each writes its state: two parallel state fields mean a reader of one is blind to the other.

A translator can return the domain's struct and still pass the provider's words, sign, unit or time zone. For each field it fills, compare the value it writes with the literals and predicates that the domain tests (`== "SAVINGS"`, `negative?`). A value that no reader matches fails in silence.

## 3. Judge

First read the project's rules and architecture tests for relationships already decided. A recorded decision is not a finding.

- A provider's words, enums or nullable shapes in a core context: missing or partial anti-corruption layer. Show one change at the provider that would alter a domain decision.
- An Ecto association across contexts is a shared database contract. Name its owner and what each side may write.
- A consumer that rebuilds a concept its supplier owns, such as an income query: compare the filters one by one with the owner's.
- A context that translates nothing and decides nothing is a pass-through, not a context.
- A cycle between contexts often hides a third concept or a rule on the wrong side. Name it.

Do not propose an event bus, separate databases, services or a new context for symmetry. Propose the smallest translation or ownership change that removes a named risk.

## Report

A Mermaid context map (subdomain class per node, relationship and direction per edge, proposals marked), the classification table with confidence, the relationship table with file evidence, and findings ranked by risk to core subdomains. List what you did not trace. For a narrow scope, map and classify only the contexts in it and their direct neighbors. Hand splits to `domain-boundary-audit`, duplicated payload parsing to `provider-signal-owner-audit`, and word conflicts to `domain-language-audit`.
