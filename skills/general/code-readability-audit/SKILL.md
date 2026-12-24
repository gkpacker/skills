---
name: code-readability-audit
description: Audit code for names that mislead, hidden side effects, mixed levels of abstraction, boolean flags, required call order, and comments that contradict the code. Use for clean code, naming or readability reviews of a module or context.
---

# Code Readability Audit

Read AGENTS.md, CLAUDE.md and the applicable rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

The test is a wrong prediction: a reader sees the name and the signature, predicts the behavior, and the body does something else. Style preferences, function length and line counts are not findings. The formatter and the linter own what they can detect.

## Choose the code

Take the requested module, or the hotspots from `change-coupling-audit`: clarity pays where people read and change the most.

Search for names that promise a read or a check (`get`, `list`, `find`, `build`, `check`, `validate`, `format`), and names that promise to remove or keep something (`redact`, `strip`, `sanitize`, `exclude`, `normalize`, `filter`). In an Elixir project, use the search commands in [references/elixir.md](references/elixir.md).

In a large file, read in this order: names that promise a read or a check, following the private functions they call until you reach a write; names that promise to remove or keep something, against what their pattern really matches; doc text against the body, including each promised default against the code that applies it; then each public parameter and doc promise ("visible", "active", "for this account") against the filter of the final query.

Compare sibling functions step by step, not only their docs. When `a_breakdown` applies a filter or a normalization that `b_breakdown` lacks, find out if the caller expects them to agree.

## Read as a caller, then open the body

| Lens | Finding when | Repair |
|---|---|---|
| Honest name | The name omits a write, message, job or provider call, or promises a set the query does not return | Rename, or separate the effect |
| Return contract | A `get`, `fetch`, `list` or predicate name breaks the convention the project and its language use | Follow the convention |
| Distinct names | Two names nobody can tell apart (`build_summary`, `make_summary`, `summary_data`) | Say the difference in the name, or merge |
| One level | A function mixes a business step with parsing, SQL or data reshaping, so the steps cannot be read in order | Extract the detail; keep the sequence of steps |
| Flag argument | A boolean chooses between two behaviors | Two functions, or a named variant |
| Position | Two or more adjacent arguments of the same type can be swapped with no error | Named arguments or a typed object |
| Call order | `b` is wrong unless `a` ran before, and nothing enforces it | Make `a` return what `b` requires |
| Hidden input | The result depends on the clock, global or thread-local state, config or locale, and the signature does not say so | Pass it |
| Comment | It contradicts the code, or explains what a better name would say | Correct or delete; keep the comments that say why |

Before you report, find a caller, commit or bug where the misreading happened or is likely. If a new reader would predict the behavior, there is no finding. Idioms of the language are not findings.

## Report

For each finding: file and line, the prediction, the actual behavior, who is misled, the new name or shape, and the callers to change. Limit the list to what you would defend in review, ranked by harm: wrong use of money, access or data first. Group a repeated pattern into one finding with its count, and propose a check when a tool can detect it.

A readability repair changes names and structure, not behavior: existing tests pass unchanged except for renamed calls. When the wrong prediction already gives a user a wrong result, report it as a bug, say that its repair changes behavior, and ask for a failing test first. Hand business words to `domain-language-audit`, duplicated decisions to `rule-owner-audit`, context splits to `domain-boundary-audit` and oversized models or facades to `schema-responsibility-audit`.
