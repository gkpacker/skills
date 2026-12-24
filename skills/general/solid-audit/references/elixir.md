# Elixir notes for solid-audit

Read the skill first. Run commands from the repository root. `<skill-dir>` is this skill’s directory.

```sh
elixir <skill-dir>/../abstraction-audit/scripts/interfaces.exs <context files>
rg -n '@behaviour|@callback|@optional_callbacks|function_exported\?' lib
```
