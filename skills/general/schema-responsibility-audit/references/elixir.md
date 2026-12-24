# Elixir notes for schema-responsibility-audit

Run from the repository root; `<skill-dir>` is this skill's directory.

```sh
rg -l 'use Ecto.Schema|use \w+\.Schema' lib | xargs wc -l | sort -rn | head -25
wc -l lib/*/*.ex | sort -rn | head -15
elixir <skill-dir>/../abstraction-audit/scripts/interfaces.exs <context files>
for f in <files>; do echo "$(git log --since='6 months ago' --format= --name-only -- $f | wc -l) $f"; done
```

```sh
rg -n "CHECK .*(kind|type).* IS (NOT )?NULL" priv
rg -n 'field :\w*(kind|type), Ecto.Enum' lib
rg -n 'field :\w*(able|target|subject|resource)_(type|id)\b' lib
```
