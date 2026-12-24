# Elixir notes for time-calendar-audit

Read the skill first. These commands find leads in an Elixir and Phoenix project; run them from the repository root.

## Find the clock owner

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

- UTC as the local day: `Date.utc_today/0`, or `DateTime.to_date/1` on a UTC instant.
- Hidden clock: take `today:` or `as_of:` as an option from the entrypoint.
- Database clock: `CURRENT_DATE` or `now()` in a fragment.
- Calendar month for a custom period: `Date.beginning_of_month/1` where the tenant has a period start day.
