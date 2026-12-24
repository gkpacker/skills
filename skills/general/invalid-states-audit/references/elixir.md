# Elixir notes for invalid-states-audit

```sh
rg -n 'defstruct|@enforce_keys|@opaque|struct!|def new\(' lib
rg -n 'defmodule [\w.]*(Verified|Validated|Normalized|Identity|Plan|Request)\w*' lib test
```

`@enforce_keys` requires keys but permits `nil`. Check `Inspect` separately from serialization.
