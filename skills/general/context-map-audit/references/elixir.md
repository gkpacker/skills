# Elixir notes for context-map-audit

Read the skill first. These commands find leads in an Elixir and Phoenix project; run them from the repository root.

## Name each relationship

```sh
rg -n 'MyApp\.Provider\b' lib -g '!lib/my_app/provider/**'   # who calls into a provider's namespace
rg -n '(belongs_to|has_one|has_many) :\w+, ' lib/my_app/<context>  # then resolve each alias to its context
rg -n '\["[a-zA-Z_]+"\]' lib/my_app/<core context>          # raw provider keys; leave out tool and form params
```

An Ecto association (`belongs_to`, `has_many`) across contexts is a shared database contract.
