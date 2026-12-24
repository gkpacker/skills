# Elixir notes for code-readability-audit

Read the skill first. These commands find leads in an Elixir and Phoenix project; run them from the repository root.

## Choose the code

```sh
rg -n 'defp? (get|list|fetch|find|build|calculate|check|valid\w*|format)_\w*|defp? \w+\?' <files>
rg -n '@doc' -A3 <files>
rg -n '# .*(must be called|before calling|after calling|for now)' <files>
```

Read `@doc` text against the body. Credo and the formatter own what they can detect.

## Read as a caller

| Lens | In Elixir |
|---|---|
| Return contract | `get_`, `fetch_`, `list_`, `?` and `!` follow the Elixir convention |
| One level | Extract map surgery; keep the pipeline of steps |
| Flag argument | Two functions, or an atom that names the variant |
| Position | Use a keyword list, map or struct |
| Hidden input | The process dictionary also counts |

Clause heads, `with` chains and long pipelines at one level are idiomatic.
