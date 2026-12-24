# Elixir notes for sensitive-data-audit

```sh
rg -n '@derive|redact:|defimpl Inspect|defstruct' lib
rg -n 'Logger\.|inspect\(|Jason\.|capture\(' lib
```

Check `Inspect` allowlists for structs and Ecto field redaction independently of Jason encoders.
