# Elixir notes for test-design-feedback-audit

Read the skill first. These commands find leads. Run them from the repository root and narrow them to the scope.

```sh
# Modules swapped by configuration: compare production and test config for each key
rg -n 'Application\.(get_env|fetch_env!?|compile_env!?)\(' lib
rg -n 'Mox\.defmock|Hammox\.defmock|Mimic\.copy' test
# Clock reads inside a decision
rg -n 'utc_now|utc_today|System\.(system_time|os_time)' lib
# Test files with the most interaction setup
rg -c '\b(expect|stub)\(' test | sort -t: -k2 -rn | head -20
```

In a functional codebase there is no object graph to reshape. The usual answer is to separate the decision from the effects:

```elixir
# Before: a boundary case needs a stored user and a real clock.
def remind(user_id) do
  user = Repo.get!(User, user_id)
  cutoff = DateTime.shift(DateTime.utc_now(), day: -45)
  if DateTime.compare(user.left_at, cutoff) != :gt, do: Mailer.remind(user)
end

# After: the service loads, asks and acts. The rule needs no database.
def remind(user_id, now \\ DateTime.utc_now()) do
  user = Repo.get!(User, user_id)
  if Reminders.due?(user, now), do: Mailer.remind(user)
end
```

- `Reminders.due?/2` is production code: the service calls it. An option in `lib/` that only a test passes is not. If `now` would only ever come from a test, keep the clock read in the service and pass the value to `due?/2`.
- Follow the project's naming and layers for the pure module. Do not add a process, a behaviour or a protocol to hold a pure rule.
- When a decision selects effects, return them as data, for example `{:notify, :expired}` or an `Ecto.Changeset`, and let the service run them.
- A module swapped in `config/test.exs` with one production implementation is a lead. Prefer to run it and put the double at the network edge, for example `Req.Test` or the mail library's test adapter.
- A `GenServer` that holds a calculation makes the test start a process. Test the function that computes the next state, and keep process tests for ordering, timeouts and restarts.
