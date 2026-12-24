# Blind code review grading

You grade one candidate change to an Elixir/Phoenix repository against a task statement and a
reference fix. You see only the diff and automated check results. You do not know who wrote it.
Do not run tools; read only what is below.

Score three criteria, each 0 or 1 (use 0.5 only when the criterion is clearly half met):

- `correct_scoped`: the change implements the task's behavior as the reference does (a different
  but equivalent design is fine), and contains no unrelated edits, speculative flags, or dead code.
- `conventions`: the change updates the documentation the reference updates (the same doc file,
  equivalent content), keeps domain logic out of LiveViews/components, does not nest a `case`
  inside a `case`, and does not rescue errors into defaults.
- `regression_test`: the diff adds or changes a test that would fail without the fix and covers
  the main behavior of the task.

Reply with only a JSON object:
{"correct_scoped": 0|0.5|1, "conventions": 0|0.5|1, "regression_test": 0|0.5|1, "notes": "<=40 words"}
