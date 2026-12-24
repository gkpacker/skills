---
name: write-spec
description: "Write a short product spec from an idea, conversation or tracker item: problem, evidence, first milestone, exclusions and testable acceptance criteria. Use for a spec, PRD or feature definition before work is split into tickets."
---

# Write Spec

An engineer should be able to build from the spec, and a tester to check it, without guessing.

1. **Gather.** Read AGENTS.md, CLAUDE.md, the product docs, related tracker items and the code the idea touches. Name what the product already does. Look up facts yourself instead of asking for them.
2. **Challenge the premise.** If the problem is not real, or a smaller change solves it, say so before you write. State what you would do instead.
3. **Close the gaps.** Ask only about decisions that change what gets built: who has the problem, what they do today, how you will know it worked, and the riskiest assumption. Ask one question at a time and give your recommended answer first. Stop when you could write the test plan. When nobody can answer, record the gap under Open questions with your recommendation.
4. **Find Milestone 1.** Name it before the full plan. It reaches real users, uses the durable data model and has an objective exit condition. Everything else goes to a later milestone, never into the first one "while we are there". When several clients are involved, start with the one that is fastest to validate.
5. **Write.** Use the project's template and language. Without a template, use the one below and drop empty sections, except the exclusions and the open questions.

```markdown
## Feature: <name>

**One-liner:** <what it does, in plain language>
**User story:** As a <user>, I want to <action> so that <benefit>
**Priority:** <critical, high, medium or low> - <why>

### Problem
<The pain, how users handle it today, and the number behind it with source and period. If there is no number, say so.>

### Proposed solution
<The simplest version that delivers value.>

#### Milestone 1
- <Concrete behavior>
- **Exit condition:** <objective check>

#### Not included
- <What waits, and what would bring it back>
- <What we skip on purpose, and why>

### Acceptance criteria
- [ ] <Observable, testable behavior>

### Technical considerations
<Existing code this touches, data or contract changes, and risks. No implementation plan.>

### Validation and rollout
<How to reach this state in a running environment, what to measure, and how to turn it off or revert it.>

### Open questions
- <Question> - recommended: <answer>
```

Check before you finish:

- The spec never describes a feature as existing unless you saw it in the code, and never invents a user's answer.
- A product built on derived data settles how the data is derived in Milestone 1. Changing it later rebuilds what users already saw. Enrichment on top can wait.
- New personal data has a reason to collect it, a retention period and a deletion path.
- A silent feature is not finished. If you cannot say how you will know it works, the spec is not ready.

Return the spec in the conversation. Save it to the docs or the tracker only when the user asks. To save it, use [Work with any tracker](../plan-project/references/trackers.md) to find where specs live. The next step is `plan-project`.
