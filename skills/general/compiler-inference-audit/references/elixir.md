# Elixir notes for compiler-inference-audit

```sh
rg -n 'warnings[-_]as[-_]errors|elixir' .tool-versions mix.exs .github
rg -n 'defp? .*when |struct!|%[A-Z][a-zA-Z.]+\{' lib   # narrow to the changed modules
```

Distinguish compiler inference, Dialyzer typespec results and runtime validation. Inspect pattern matches, guards, structs and `with` expressions.
