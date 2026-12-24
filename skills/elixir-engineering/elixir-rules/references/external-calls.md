# External calls fail in known ways

The port, adapter, and translator shape is in [data access](ddd-data-access.md).

- Set `receive_timeout` in the adapter, shorter than the limit of the request,
  job, or task that calls it.
- Choose one retry owner. `Req` retries safe requests by default, so a job that
  also retries multiplies the calls. Set `retry: false` when the job owns it.
- Give a write an idempotency key that is stored before the call. If the provider
  has none, look the object up by your own reference before you create it.
- Translate each failure to a closed set such as `:rate_limited`, `:unavailable`,
  and `:rejected`. Keep a final `{:error, reason}` clause: a transport error is a
  struct, not an HTTP status.
- On a 429, honor `Retry-After` by snoozing the job. Use one job per call in a
  fan-out.
- Verify a webhook signature against the raw body, before the JSON parser
  discards it. Compare with `Plug.Crypto.secure_compare/2`.
- Deduplicate a webhook by event id, and compare the provider's timestamp or
  version so an old event cannot overwrite newer state.
- Answer the webhook quickly. Store the event and process it in a job.
- Do not log the request, the response body, or the headers.

Test with `Req.Test` or the port's mock: one case per failure kind, and one
repeated write where the first response was lost. Do not call the real provider.
