# Elixir notes for property-testing-audit

```sh
rg -n 'use ExUnitProperties|@moduletag :property|check all' test
rg -n 'Decimal\.(add|sub|mult|div)|def (total|split|allocate|merge|encode|decode|parse|reverse|normalize)\w*' lib
```

Use ExUnitProperties with StreamData. Follow `design-elixir-tests` when installed. Construct Decimal values exactly and use `Decimal.equal?/2` when scale is irrelevant.
