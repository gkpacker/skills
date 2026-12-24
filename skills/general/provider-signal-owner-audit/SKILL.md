---
name: provider-signal-owner-audit
description: Find and migrate interpretations of an external provider's payload (webhook fields, status strings, description patterns, category labels) that live in more than one module. Use when auditing for drifted copies, before adding a regex or field read over provider data, or when moving a copy to one owner module.
---

# Provider Signal Owner Audit

A provider signal is a fact that an external system encodes in its payload: a
webhook field, a status or event string, a phrase in a description, a metadata
key, a category label, or a fee type. When two modules interpret the same
signal, the copies drift, and the drift silently changes money, state or
deduplication. Typical case: a phrase list has several copies and one lacks an
exclusion.

The rule: one signal, one owner module. Read AGENTS.md, CLAUDE.md and the
applicable rules, and any inventory of signal owners the project keeps.

Other audits miss these copies because each copy is local and correct-looking:
they compare workflows across surfaces or review public APIs, not private
regexes and key reads across unrelated modules. This skill does.

## Scope and authority

An audit request authorizes inspection and a report. A request to migrate
authorizes one signal per PR, with the normal delivery flow.

Read the provider's payload before you accept a heuristic: a text or category
guess is weaker than a field that already carries the fact. Measure how often
that field is present and keep a fallback.

## Find copies

Search by the signal, not by function name. First find the provider boundaries,
then the reads of their data. Start from these probes and widen with the field
names, statuses and phrases you find:

- modules that call an HTTP client or receive a webhook;
- regular expressions in the source;
- reads of string keys, and matches on `status`, `type`, `event`, `code`, `category` or `metadata`;
- comparisons with literal lists and dotted event names (`invoice.paid`);
- fallback chains between two fields, in code and in SQL (`coalesce`).

In an Elixir project, use the search commands in [references/elixir.md](references/elixir.md).

For each signal, list every file:line that *implements* the interpretation
(not callers of an owner), and record how the copies differ: words, anchors,
accents, case, digit counts, integer versus string coercion, defaults for a
missing or unknown value, fallback order, exclusions.

## Report

| Signal | Copies (file:line) | Differences | Money, state or dedup impact | Proposed owner | Priority |
| --- | --- | --- | --- | --- | --- |

Priority: high when copies already disagree and decide money, payment state,
deduplication, access, or ignored rows; medium when they disagree on
classification; low when every copy agrees. When the project keeps an
inventory, add the open copies to it.

## Migrate one signal

1. Pick the owner: the provider's adapter or translator module for a fact of
   one provider or variant, a pure domain module for a signal that holds across
   providers. Follow an existing owner when the project has one.
2. Write the owner's test first with every phrase or shape the copies accepted
   between them, plus the exclusions. A union can widen a caller: decide per
   caller whether the wider set is a fix or a regression, and state it in the PR.
3. Move each copy to the owner. Keep a caller's deliberately different policy
   as a named owner function, never as a local regex. Keep raw provider
   metadata verbatim at the translation step.
4. Run the tests of every caller, the architecture tests, and the type
   checker when types change.
5. Update the project's owner inventory, when it has one.

Do not change a stored value or reclassify history in a migration PR. A fix
that changes which rows match ships with a production count of the affected
rows in the PR description.

When a repair moves, merges, splits or rewrites code, follow [safe-refactor.md](../audit-tree/references/safe-refactor.md): check the tests of each function it changes, and report what is wrong today separately from what the refactor helps.
