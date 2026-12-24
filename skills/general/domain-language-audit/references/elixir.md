# Elixir notes for domain-language-audit

Read the skill first. These commands find leads in an Elixir and Phoenix project; run them from the repository root.

## Collect the terms

```sh
rg -n '^\s*(schema "|field :\w+, Ecto\.Enum|@\w*(status|type|kind|categor)\w* )' lib/<app>/<context>
rg -n -i -B3 -A3 '<term>' priv/gettext -g '*.po'  # what the user reads, with its message id
rg -n -i '<term>' docs README.md <help dir>    # what the team and the help center write
rg -n '<code_name>' lib                       # every surface that returns it
```
