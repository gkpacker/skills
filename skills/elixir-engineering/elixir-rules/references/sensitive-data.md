# Sensitive values do not leak through diagnostics

- Mark a sensitive Ecto field `redact: true`. For a plain struct, use an allowlist:
  `@derive {Inspect, only: [:id, :status]}`.
- Redaction covers `inspect/1` only. `Jason`, `Map.from_struct/1`, and log metadata
  bypass it, so pass only the fields the recipient needs.
- Do not derive `Jason.Encoder` for a whole schema. List the fields with `only:`.
- Pass an id in Oban arguments, never a token or personal data. Arguments stay in
  the database after the job ends.
- Log ids and the error kind, not the struct, params, changeset, or provider body.
- A changeset and a `FunctionClauseError` can carry the raw input to the error
  reporter. Check the failure path, not only the success path.
- Add new parameter names to `:filter_parameters` in the Phoenix config.
- Store a token hashed when you only need to compare it.
- For a new table or file with personal data, decide what account deletion does
  with it, and delete remote copies before you lose their ids.

Test with a synthetic marker: run the failure path, then assert the marker is
absent and the id is present, so the test proves that something was logged.
