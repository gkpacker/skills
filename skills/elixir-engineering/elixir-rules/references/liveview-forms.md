# LiveView forms

## Embedded schema, co-located

Every LiveView form that validates uses an embedded Ecto schema, co-located with
its LiveView (`lib/my_app_web/live/orders/create_order_form.ex`). Only shared
utilities (`FormHelpers`) live in a shared forms directory.

- Store form state with `to_form(changeset, as: "my_form")`, never `to_form(%{"name" => ""})`.
- `phx-change` runs the real changeset with `Map.put(:action, :validate)`. Merge
  params with the previous `form.params` so fields are not lost.
- `phx-submit` calls `Ecto.Changeset.apply_action/2` and passes the typed struct
  to the domain layer.
- Validation lives in the changeset (`validate_required/2`, `field :amount, :decimal`),
  not in hand-rolled `if blank?` checks or a manual `@errors` map. Follow the
  [Ecto validation](ecto-validation.md) reference for built-in validators and masked input projections.
- Prefer `<.input field={@form[:name]}>`, which displays errors itself. A raw
  `<input>` needs explicit error styling and a message. Use `phx-debounce="300"`
  on text inputs.
- The form module owns casting, defaults, partial-param merging, and submission
  shaping. Authorization, persistence, and analytics stay in their domain boundaries.

## Error timing: never block submit, never scold mid-typing

1. The submit button is never disabled for invalid input. Disable it only while
   the write is in flight or while an explicit confirmation gate states its own reason.
2. A field's error appears once the user has touched it and moved on, not while
   typing in it.
3. Once revealed, an error stays visible and re-validates on every change.
4. A submit attempt reveals every error.

Keep this state in one shared helper (touched fields, submitted flag, visible
errors), initialized when the form opens and updated after `phx-change` and before
`apply_action` in `phx-submit`. Reserve space for every error line so validation
never shifts layout. This does not apply to single-field inline edits or to
server outcomes that are not field validation (duplicate detected, provider
rejected); those are flashes or warning blocks.

## Masked money inputs

A text input whose value reaches a money parser carries the project's money mask
hook. An unmasked field that starts as `"2.000"` and receives one more digit holds
`"2.0000"`, which misreads or rejects a correct entry. The mask makes the malformed
string impossible; never widen the parser instead. Seed values through the
project's cents-to-input helper. The form that receives a masked value parses it
with the shared currency normalizer before the cast: a bare `field :amount, :decimal`
cast reads the mask's `"3.000"` as 3 and rejects `"7461,64"` in decimal-comma notation.
Grep the diff for `inputmode="decimal"`; each hit needs the hook.

## Numeric fields accept only digits

A field whose value is a number or a code (postal code, tax id, phone, card
number, expiry, CVV) drops every other character as the user types or pastes.
`inputmode="numeric"` only picks the mobile keyboard; a desktop keyboard still
types letters, and the error then appears only on submit.

- Mount a mask hook (built on a shared `createMaskHook`) and give the input an `id`; a hook needs one.
- Keep `inputmode="numeric"` and a `maxlength` that fits the masked value.
- The server still validates the digits (`validate_format`) and strips the mask
  before a provider call, because a request can skip the browser.
- A masked field with `phx-change` keeps `phx-debounce` so the hook and the diff
  do not fight for the caret.

## Tests

Form-module tests and affected LiveView tests ship in the same change as the form.
They own validation, error display, partial-param merging, and persisted state
through `Phoenix.LiveViewTest`. Do not add a browser E2E for a form; E2E grows only
for behavior that needs a browser (JS hook glue, a third-party SDK boundary).

## Checklist

- [ ] No `disabled=` on submit derived from validity or blank fields.
- [ ] Errors read through the shared visible-errors helper, not the raw changeset error map.
- [ ] The open/reset path initializes the error-timing state.
- [ ] Every `inputmode="decimal"` input has the money mask hook, and the form parses it before an Ecto `:decimal` cast.
- [ ] Every numeric or code field mounts a digit mask hook and the server validates its digits.
