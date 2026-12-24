# Calendar tests use explicit dates

Do not pin "today" in the process dictionary, `$callers`, Application env, or
another hidden override. That config is invisible when a LiveView, Task, or SQL
path disagrees with the test, and it is hard to debug. Pass the date as an
argument (`today:`, `as_of:`, or a `Date` the function already takes) so the test
and the production path use the same value without a second clock.

`Date.utc_today/0`, `DateTime.utc_now/0`, and Postgres `CURRENT_DATE` ignore a
process pin. If the production path uses those, change that path to take an
explicit date in the same change as the test. Do not work around it in the test.

## Banned shapes

```elixir
# WRONG - a second clock that ignores the date passed to the subject
due_date = Date.shift(Date.utc_today(), day: 5)

# WRONG - month-boundary bomb: on the last days of a month, today + N leaves
# the page's current-month window
due_date = Date.shift(MyApp.DateUtils.today(), day: 10)

# WRONG - loosen the oracle because a hidden pin "did not reach" the subject
assert length(generated) >= 3

# WRONG - time-of-day bomb: local "today" at 12:00 UTC is still in the future
# before 12:00 UTC, so `transacted_at <= utc_now()` filters drop it
transacted_at = DateTime.new!(MyApp.DateUtils.today(), ~T[12:00:00], "Etc/UTC")

# WRONG - weekday bomb: "the last Saturday" moves through today-0..-6, so on
# one weekday it shares a day with a fixed today-N fixture
outing_day = Date.add(today, -rem(Date.day_of_week(today) + 1, 7))
```

## Sanctioned shapes

1. **Pass the date into the function under test.** Use a mid-month date when the
   scenario uses `today + N days`, so the offset stays in the same month.

   ```elixir
   today = ~D[2026-06-15]
   bills = Finance.list_bills_for_month(scope, today, today: today)
   assert hd(bills).status == :open
   ```

2. **Seed fixtures with that same date.** The test process and the subject must
   not each invent "today".
3. **Assert exact counts and dates** against the passed day. If a LiveView or Task
   disagrees, the production path is reading a different clock - give it the same
   argument. Do not weaken the assertion.
4. **For a LiveView**, prefer an explicit session seam (an `as_of` param the
   mount reads) or seed from the project's "today" helper with offsets far from
   every boundary. Do not add a public API argument only for tests.

## Existing tests

Do not leave a process-dictionary clock in a test you touch. Convert it in the
same change: add a `today:` or `as_of:` option to the domain function, default
it to the project's "today" helper so production callers stay unchanged, and pass
it from the test.

## Checklist

- [ ] The function under test receives the calendar day as an argument.
- [ ] Fixtures and assertions use that same day.
- [ ] No process-dictionary or `$callers` clock in a test you touched, and no new one.
- [ ] No `Date.utc_today/0` or `DateTime.utc_now/0` as a second test clock.
- [ ] No `>= N` oracle whose count grows as the real calendar moves past a fixture date.
- [ ] A fixture dated "today" in a non-UTC business time zone uses the start of
      that local day or earlier; midnight UTC may belong to the previous local day.
- [ ] Billing-cycle days derived from today keep `due_day > close_day` on the
      last days of a month. Clamping both to 28 makes them equal.
- [ ] A period label is compared as exact text, never with `=~`: a cycle label
      such as "October 2026" contains the calendar label "October".
- [ ] A literal future `DateTime` that the page compares with the wall clock is
      derived from "today" plus an offset, not written as a literal date.
- [ ] A query-count bound on a LiveView pins the page date through its session
      seam; the statement count can change when a card's closing day passes.
- [ ] A fixture at a fixed `today - N` never shares a day and time window with a
      weekday-anchored fixture.
- [ ] A helper that offsets timestamps (`at(seconds_ago)`) takes one `now` from the
      test setup. Reading `DateTime.utc_now/0` per call and truncating to the
      second lets two offsets one second apart land in the same second across a
      tick, and an ordering assertion then fails on the tie.
