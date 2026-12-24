# Elixir notes for serialization-audit

Measure `byte_size(Jason.encode!(value))` for JSON or `:erlang.iolist_size/1` for iodata. Use `liveview-runtime-audit` when installed to compare post-transfer term sizes.
