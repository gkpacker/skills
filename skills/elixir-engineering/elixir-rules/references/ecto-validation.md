# Prefer Ecto casting and validators

Use schema types, `cast`, and built-in Ecto validators before writing manual
input checks or validation helpers. This keeps type handling and error metadata
consistent across callers.

- Use `validate_required`, `validate_number`, `validate_inclusion`,
  `validate_subset`, `validate_format`, and `validate_length` for their existing
  contracts. Do not recreate numeric comparison options in a helper.
- Normalize localized input (decimal commas, currency masks) at the boundary
  before typed casting. When replacing existing validation, preserve Decimal
  precision, rounding order, blank defaults, localized errors, and error
  visibility.
- When a masked form field must keep its display text, validate a parsed typed
  projection with Ecto validators at the caller; keep parsing separate from
  bounds.
- Check when validation runs, not only what it accepts. Many Ecto validators
  run only when their target field changes. Cross-field rules must still run
  when either dependency changes; keep custom validation where needed.
- Keep domain algorithms, checksums, authorization, and external availability
  checks in their existing owners when no Ecto validator preserves the contract.
  Do not replace valid guards or custom callbacks based on syntax alone.
