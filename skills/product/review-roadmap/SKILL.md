---
name: review-roadmap
description: "Review a roadmap or backlog and recommend what to build next, what to defer and what is missing, or run a weekly planning check. Use to prioritize features, choose the next project or find stalled work."
---

# Review Roadmap

End with one clear recommendation, not a ranked list of everything.

1. **Gather.** Read AGENTS.md, CLAUDE.md, the product docs, planned and in-progress work, what shipped recently and user feedback. To read states, priorities and dependencies in the project's tracker, use [Work with any tracker](../plan-project/references/trackers.md). Find the sources for usage, conversion, retention and support volume. Without access to one, say which conclusion it weakens.
2. **Weigh each candidate.**
   - **Impact:** the measured share of users affected, times how much it matters to them. Do not rank on an unmeasured impact as if it were known.
   - **Effort:** time to the first useful version, not to the full vision.
   - **Must-have:** would someone cancel, or not buy, over this?
   - **Foundation:** it earns its place when you can name the next work it unblocks.
   - **Timing:** what gets worse or more expensive if it waits?
   - **Validation:** can someone reach the result and check it?
3. **Prefer** finishing work to starting it, and the reliability of what users depend on to a new feature. Say so when you recommend against either one.
4. **Look for the gap.** Name what users need that nobody planned.

## Recommend

For a question about what comes next:

```markdown
## Recommendation: <what to focus on>

**TL;DR:** <one sentence>

### Why this, why now
<Reasoning grounded in user value and in numbers with source and period.>

### What I would defer
- <Item>: <why, and what would change the decision>

### Risks and assumptions
<What would make this wrong, and the smallest measurement that would tell.>
```

For a review of the whole roadmap, use these sections instead: Current state, What looks right, What I would change, Missing from the roadmap, and an honest one-paragraph overall assessment.

## Weekly planning check

Report only what needs a decision, with a proposed fix for each:

- planned or in-progress projects without a lead, priority, target, milestones or estimates;
- blockers older than seven days, and projects without an update for 14 days;
- overdue targets;
- milestones without an unblocked next ticket;
- tickets in progress without testable criteria or a validation path;
- more than three strategic projects in progress. Ask which one to pause before another starts. Support and maintenance do not count.

Use the project's own limits when it has them. Do not change scope, dates, priority or state, and do not post updates, unless the user asks.
