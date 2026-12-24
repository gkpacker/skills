# Elixir notes for telemetry-cost-audit

- Count handlers on the exact event with `length(:telemetry.list_handlers([:my_app, :repo, :query]))` (use the project's event name). Inspect the owning telemetry module for tag dimensions. Compare series counts for stable inputs and a small bounded set of synthetic distinct values. Avoid exporting identifying labels or inspecting span payloads.

For rotating ETS buffers sample both tables. Convert memory from words to bytes.
