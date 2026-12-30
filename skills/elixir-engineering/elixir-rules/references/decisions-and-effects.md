# Separate decisions from effects

Put a rule with more than one condition, a boundary or a calculation in a pure function. It takes values and returns a decision. The service loads the data, calls it and runs the effects.

- Pass `now`, `today`, limits and loaded records as arguments. Do not read the clock, the configuration or the database inside the rule.
- Return a value the service can act on: a boolean, a tagged tuple, a changeset or a list of effects as data.
- Do not extract a single condition or a workflow that only calls steps in order.

Why: each boundary then costs one line in a test, so people write it. When the rule sits between a query and an email, its tests use values far from the limit and miss mistakes.

This does not conflict with [no production code for tests](no-prod-code-for-tests.md). The service calls the pure function, so production uses it. An option that only a test passes is still forbidden.

When a test is hard to write, change this structure before you add a helper or a double. Keep one test through the service that proves it uses the rule.

Litmus test: can you test the last refused value and the first accepted value without a database, a double or a sleep?
