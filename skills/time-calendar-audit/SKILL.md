---
name: time-calendar-audit
description: Find date and time errors in Elixir production code. Use for a figure that is wrong at night or on the first or last day of a month, UTC used as the local day, a calendar month where a custom period applies, a hidden clock read in a query or job, date math with a fixed number of days, or a window that differs between two surfaces.
---

# Audit time and calendar logic

Read AGENTS.md, CLAUDE.md, and the project's date rules, then the rules of the
requested area. Report first. Apply only on an implementation request or in
audit-tree apply mode.

First find the module that owns the clock and the windows: the local "today",
the conversion of an instant to a local day, and any custom period (billing
cycle, fiscal month, a month with a configurable start day). Find which zone
applies: one per application, per tenant or per user.

```sh
rg -n 'def (today|now|local_today|to_local\w*|\w*(period|month|cycle)_range)\b' lib
```

## Find candidates

Exclude the clock owner with `-g '!<path>'`.

```sh
rg -n 'Date\.utc_today|NaiveDateTime\.utc_now|DateTime\.utc_now' lib
rg -n 'CURRENT_DATE|CURRENT_TIMESTAMP|now\(\)|date_trunc|::date|AT TIME ZONE' lib
rg -n 'Date\.(beginning|end)_of_month|Date\.days_in_month|Date\.new!?\(\w+, \w+, (1|28|30|31)\)|Date\.add\(\w+, -?(28|29|30|31|365)\)' lib
rg -n 'DateTime\.to_date|NaiveDateTime\.to_date' lib
rg -n '"(Etc|Africa|America|Asia|Europe|Australia|Pacific)/\w+|shift_zone' lib
```

## Classify each site

| Finding | Evidence | Repair |
|---|---|---|
| UTC as the local day | `Date.utc_today/0` or `DateTime.to_date/1` on a UTC instant decides a day the user sees | The clock owner's local today or conversion. West of UTC, the UTC day is already tomorrow in the evening; east of UTC, it is still yesterday after midnight |
| Hidden clock | A service, query or job reads the clock inside | Take `today:` or `as_of:` from the entrypoint, defaulting to the clock owner |
| Database clock | `CURRENT_DATE` or `now()` in a fragment | Pass the date as a parameter |
| Calendar month for a custom period | `Date.beginning_of_month/1` where the tenant has a period start day | The period function with the configured start |
| Fixed-length month or year | `+30`, `+365`, day `31` | Shift by months and clamp to the month's length |
| Boundary | A window that includes or excludes its last day by accident; a timestamp compared with a date | Compare the same type; state the bound as inclusive or exclusive |
| Two windows for one question | Two surfaces (web, API, job, export) cut the same period differently | One read owns the window |
| Zone literal | A zone name or offset outside the clock owner | Call the owner |

A timestamp of when something happened stays in UTC. Only a day, a window, or
text shown to the user needs the local date.

Test each repair with explicit dates at the edges: 23:30 and 00:30 local around
a month change, a start day of 29 to 31 in February, 31 December, the first day
of a custom period, and a DST change when the zone has one. Pass the date into
the code under test instead of overriding a global clock.

Rank figures and due dates first. Report each site, the instant that gives a
wrong answer, the owner to call and the boundary test. Hand copies of the same
rule to [rule-owner-audit](../rule-owner-audit/SKILL.md).
