---
name: cut-scope
description: "Cut a spec, project, ticket or pull request to the smallest version that still delivers value, and say what leaves and why. Use for an MVP, a first milestone or a plan that grew too big."
---

# Cut Scope

Cut breadth, not quality. What stays ships with its tests, error states and a way to see that it works.

1. **Name the outcome** in one sentence. Two outcomes are two pieces of work. Read the plan and the code it touches, so you do not keep something that already exists.
2. **Test every item.** For each behavior, setting, client and piece of infrastructure, ask: without this, do most users still get the outcome? If yes, it leaves.

| Item | Replace it with |
|---|---|
| A setting or toggle | One good default |
| An edge case for few users | Nothing, or a clear message, until the numbers justify it |
| A second client or platform | The one that is fastest to validate |
| Functions or tables for future use | Each one, later, with its first consumer |
| A temporary path that a later milestone replaces | The durable path, with less on it |
| A feature flag on a bug fix | The fix. The rollback is `git revert` |
| A refactor that helps no named ticket | Nothing |
| Performance work without a measurement | The measurement |
| A copy of a competitor's feature | The problem behind it, if your users have it |

3. **Keep what makes it real.** Do not cut authorization, data integrity, privacy, accessibility, the tests, the signal that shows it works or the durable data model. For derived data, keep every change to how it is derived and cut the enrichment that only reads it.
4. **Check what is left.** It is useful alone even if nothing else ships, has an objective exit condition and can be reached in a running environment. If not, you cut in the wrong place. Ask also whether a mock, a survey or a manual process could test the idea first.

Take a position on each item and report:

- **Ships first:** the outcome, what is in and the exit condition.
- **Later:** each item, with the evidence that would bring it back.
- **Dropped:** each item and why.
- **Risk:** what the cut could make worse.

Do not edit the spec, ticket or pull request unless the user asks.
