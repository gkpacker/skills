# Elixir notes for rule-owner-audit

Read the skill first. These commands find leads in an Elixir and Phoenix project; run them from the repository root.

## Find candidates

```sh
rg -n '(plan|status|type|source|reason|kind|role)\w*\s+(in|not in)\s+(\[|~w|@)' lib
rg -n '@\w+\s+(\[|~w)' lib | rg '"[A-Za-z_]+",\s*"[A-Za-z_]+"|~w'
rg -n '(deleted|archived|hidden|cancell?ed)_at|_status\b' lib -g '!**/queries/**'
rg -n 'Decimal\.(add|sub|mult|div)|Enum\.(sum|reduce)' lib/*_web
rg -n 'Date\.(before|after|compare)\?' lib | rg -i 'due|expires|today'
```

## Compare each copy with the owner

A site with a compile-time need (a guard, `Ecto.Enum` values) may have to stay; say why.
