# Reuse existing owners before adding logic

Search for an existing owner before adding or copying a helper, calculation,
validation, query, or workflow. Search by domain concept and distinctive
operations, including sibling entrypoints and tests; a different function name
does not mean the behavior is new. Read candidate implementations and contracts
before reusing or extending the smallest matching owner.

Why: separate callers drift apart on the same business rule.

- Reuse an existing owner immediately, even for the first caller in a new feature.
- Check framework functions before adding a helper. Input validation follows
  [Ecto validation](ecto-validation.md).
- When a second real caller needs the same rule, calculation, or transformation,
  centralize it in the same change. Two callers introduced together count; do
  not wait for a third copy. Update the matching callers in scope.
- With one caller and no existing owner, keep the simplest local implementation.
  A general-looking function or hypothetical future caller does not justify a
  shared module. Existing domain, service, repository, and worker boundaries
  still apply even with one caller.
- Share a contract, not just similar syntax. Compare tenant scope, defaults,
  errors, precision, dates, ordering, and side effects. Keep different policies
  in their owners; extract only the common part when that part has one contract.
- Preserve lazy fallback access when extracting helpers. Do not require a
  fallback field in the function head when an earlier value already satisfies
  the caller's contract.
- Use the narrowest owning domain or layer and preserve dependency direction.
  Do not create a catch-all `Utils` or `Common` module, a pass-through service,
  or caller-name switches. Parameters must represent actual contract inputs.
- Before completing an extraction, check caller coverage and preserved behavior.
  Search the affected area for remaining copies. If a reviewed reuse candidate
  stays separate, state the concrete contract difference in the PR; do not
  expand unrelated scope.

## Formatting on every surface, not just templates

Money, dates, and other locale-sensitive values must go through the project's
existing formatting helpers everywhere they render: templates, LiveViews,
emails, push notification bodies, API messages, and AI tool output.

Never hand-roll a private `format_currency` with `Decimal.round(2)` plus
`String.replace(".", ",")` plus a hard-coded currency prefix. That forks locale
handling, currency conversion, and nil/masked cases.

Litmus test for reviews: grep the diff for `Decimal.round`,
`String.replace(".", ",")`, and hard-coded currency symbols outside the
formatting helper module. Each hit is likely a re-implementation.
