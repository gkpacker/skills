# Elixir notes for metaprogramming-audit

```sh
rg -n 'defmacro|defguard|@before_compile|@external_resource|quote do' lib
rg -n '__using__|File\.(read|ls|stream)!?\b.*__DIR__|Code\.eval' lib
```

For `use`, inspect injected definitions, guards and module attributes. Check file inputs against `@external_resource`.
