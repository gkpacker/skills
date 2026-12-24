# Elixir notes for magic-literal-audit

```sh
rg -oN --no-filename '(==|!=|in|:)\s+"[a-z][a-z_]{2,24}"' lib -g '*.ex' -g '*.heex' | rg -o '"[a-z_]+"' | sort | uniq -c | sort -rn | head -60
rg -n 'validate_inclusion\(:\w+, (~w|\[")' lib
rg -n 'field :\w+, :string' lib | rg 'status|type|kind|period|cycle|source|reason|frequency|role|mode|state'
rg -n 'String\.to_(existing_)?atom|Atom\.to_string|to_string\(\w+\) ==' lib
rg -n '(<=?|>=?|==)\s*\d{2,}\b|Date\.add\(\w+, -?\d{2,}\)|Decimal\.new\("0?\.\d+"\)|\* 0\.\d+|div\(\w+, \d{2,}\)' lib
rg -n '@\w+ \d+$|@\w+ Decimal\.new' lib | sort -t' ' -k2 | head -80
```

| Kind | Evidence | Repair |
|---|---|---|
| Closed set as string | The code enumerates every value; a `validate_inclusion` or a `case` with string clauses | `Ecto.Enum` on the field and atoms in the domain. Check that the enum maps to the existing stored strings. Parse once at the transport |
| Closed set, no owner | The same list in several modules | One function on the owning schema (`Order.statuses/0`); `Ecto.Enum`, typespec and GraphQL enum read it |

Never call `String.to_atom/1` on external input. For a string to atom conversion, check every representation before proposing
it: the column type and its stored values, JSON and Oban arguments (atoms
arrive as strings after a round trip), GraphQL enum values, cache keys,
analytics properties, and pattern matches on the old string in `lib` and
`test`. GraphQL stays additive: the wire value does not change.

Hand the union type design to
`atom-modeling-audit`, atom creation from input to
`atom-safety-audit`, and a predicate behind a literal list to
`rule-owner-audit`.
