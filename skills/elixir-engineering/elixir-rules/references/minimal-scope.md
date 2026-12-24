# Minimal Scope - No Speculative Infrastructure

Implement the simplest version that solves the *current* state. Do not build for hypothetical futures unless explicitly requested.

## Rule

When implementing a feature or change, do NOT add:

- **Feature flags** for the change itself ("just in case we want to roll back")
- **Backfills / data migrations** for states that don't exist yet
- **Cutover / timed-deletion jobs** (e.g. "delete after 90 days", "transition period" handling)
- **Migration shims** or dual-path code for a transition nobody asked for
- **Special-casing for plan tiers** (free/pro/premium) unless the request mentions tiers

If you believe one of these is genuinely needed, say so in one sentence and ask - don't build it preemptively.

## A fix never gets a feature flag

Fixing broken behavior means the old behavior is the thing nobody wants. A kill
switch that restores it is dead config, a second branch through the code, a
flag someone has to clean up, and a test asserting the broken path still works.
Ship the fix; the rollback path is `git revert`.

Flags are for **new** behavior that is risky to expose, needs a staged rollout,
or must be switchable without a deploy. If you cannot name which of those three
applies, don't add the flag.

## One flag per product, not per sub-feature

A product that already has a kill switch does not get a second flag for one of
its parts. A nested flag doubles every gate, every test matrix, and every
"which flag is off" support question, and it invents product states nobody
asked for. Gate the whole product on the one switch; ship its parts as plain
code behind it.

## One-off data repair: give the IEx, don't ship a module

A cleanup that runs once, against a cohort the fix itself prevents from growing,
does not need a `lib/` module, a test, and a runbook. Put the query and the
`Repo.update_all` in the PR description as an IEx snippet for the operator to
paste into a remote console, with a read-only preview line first.

Ship a compiled module with a test only when the operation needs chunking,
resumability, or repeated runs. Avoid `priv/scripts/*.exs` for production
repairs: a release has no Mix.

## Common over-build hotspots

| Area | Typical mistake |
|------|-------------|
| Free tier / paywall lifecycle | Inventing cutover jobs, grace periods, and timed deletions nobody requested |
| Notifications | Wrapping new notification types in feature flags by default |
| Bug fixes | Wrapping the fix in a kill switch that restores the bug |
| Sub-features | Adding a second flag under an existing product flag |
| One-off data repair | Shipping a module + test + runbook for a single `update_all` |

## Litmus test

If the diff contains a new Oban job, flag, or config knob that the user's request didn't name - cut it and mention the omission in your summary instead.
