# Elixir notes for abstraction-audit

Run from the repository root (`<skill-dir>` is this skill's directory), passing
facade source paths in scope.

```sh
elixir <skill-dir>/scripts/interfaces.exs lib/my_app/{orders,billing}.ex
rg -n 'Mimic\.(copy|stub)|Mox\.defmock|expect\(' test
```

The script counts explicit public name/arity pairs, including defaults.
Macros can generate additional exports. Compare with the current compiled
module only when that build matches the checkout.
