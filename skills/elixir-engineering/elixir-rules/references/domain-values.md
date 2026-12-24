# The domain speaks in kinds and native values

## Closed sets are atoms

- Use `Ecto.Enum` for a new status, type, role, or period. One function on the
  schema returns its values, and the typespec and GraphQL enum follow it.
  `Ecto.Enum` can sit on an existing string column without a migration when every
  stored value is listed.
- Keep an open set (a provider label, slug, or id) as a string.
- Convert a wire value once, at the edge, with an explicit map.
  `String.to_existing_atom/1` is not validation: it accepts any atom already loaded.
- Do not repeat a literal such as `"annual"`. Call a predicate on the schema.
- Name a limit or window with its unit: `@stale_after_days 45`.

## Text is built at the edge

- A context, service, or schema returns atoms, structs, `Decimal`, and `Date`.
  The LiveView, resolver, email, or notification copy module builds the sentence.
- Never store translated or formatted text. Store the kind and its values, so the
  reader's language can change.
- Do not call Gettext, the Endpoint, or a `~p` route in the domain. An Ecto error
  is an English msgid that the web layer translates.
- Keep `Decimal` precision until display. Do not turn money into a float.
- Keep the currency beside the amount when it can vary.

A schema holds fields, changesets, and predicates over its own fields. A rule that
reads another record, the clock, or a provider value belongs to a service.
