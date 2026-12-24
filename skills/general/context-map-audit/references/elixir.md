# Elixir notes for context-map-audit

Read the skill first. These commands find leads in an Elixir and Phoenix project; run them from the repository root.

## Name each relationship

```sh
rg -n 'MyApp\.Provider\b' lib -g '!lib/my_app/provider/**'   # who calls into a provider's namespace
rg -n '(belongs_to|has_many) :\w+, MyApp\.OtherContext' lib/my_app/<context>
rg -n '\["[a-zA-Z_]+"\]' lib/my_app/<core context>          # raw provider keys in the domain
```

An Ecto association (`belongs_to`, `has_many`) across contexts is a shared database contract.
