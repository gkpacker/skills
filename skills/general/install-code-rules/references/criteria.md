# General criteria for code rules

Use these in any language. They are questions to ask of a repository, not rules to copy. Turn one into a rule only with evidence from that repository, its real owner names, and the paths where the mistake is made.

## Ownership

- One function answers each product decision. Copies of a list, predicate, formula, or pattern drift.
- Share a decision that must change together, not code that looks alike. Compare scope, defaults, errors, precision, and side effects first.
- Two different concepts keep two names. A flag that makes one function serve both is a sign of two concepts.
- A threshold, limit, or rate has a name with its unit, beside the rule that uses it.
- A replaced path is deleted in the same change.

## Layers

- An entrypoint (screen, handler, resolver, command, job) parses input, calls one operation, and translates the result.
- The domain returns kinds and native values. Labels, formatted values, styles, and links are built at the edge.
- A caller uses the public interface of a module, not its internals.
- An interface with one implementation and no second consumer is not needed yet. A boundary to an external provider is the exception.

## Types and states

- A closed set of values is an enum or union inside the code. Convert the wire value once, at the edge.
- Input is validated at the boundary and is a trusted type after it.
- A branch exists only for a state some producer can create.
- A type escape (a cast, an ignore comment, or an "any") hides the mismatch. Fix the type or the code.

## Permissions and personal data

- Every id from a client is untrusted. The server scopes each read and checks each referenced id before a write.
- A hidden button is not a permission check.
- Logs, analytics, errors, and provider payloads carry only the fields they need.
- New personal data has an answer for account deletion and export.

## Writes and concurrency

- Writes that must agree commit together.
- Assume two tabs, a double tap, and a retry. A constraint or one atomic operation decides, not a read followed by a write.
- A message, cache change, or event happens after the commit. If it must not be lost, it is stored with the data and sent later.
- An optimistic update has a rollback, and a late response does not overwrite newer state.

## External calls

- Each call has a timeout shorter than its caller's limit, and one retry owner.
- A repeated write uses an idempotency key. The test is a success whose response was lost.
- Provider errors become a few known kinds. Users never see the raw message.
- A webhook is verified, deduplicated, and safe when events arrive out of order.
- The user sees stored data and a retry while the provider is down.

## Versions that run together

- Servers deploy gradually, and installed apps stay old for months.
- Stored data, queued work, cached values, tokens, and public APIs stay readable by both versions.
- Readers ship before writers. Removal happens in a later release.
- Persisted client state has a version or tolerates missing fields.

## Money and time

- Money is never a binary float. The currency travels with the amount, and rounding happens once, at display.
- A missing amount is not zero.
- A day shown to a user depends on a time zone. The time of an event is stored in UTC.
- The clock is read at the edge and passed in. Months are shifted with a calendar function, not by adding 30 days.
- A figure has one owner. A screen does not recompute it.

## Reads and rendering

- The number of requests or queries does not grow with the list.
- A value is loaded once, at the highest point that needs it, and passed down.
- A cache has an owner, a bounded key set, and an invalidation. Its key includes everything that changes the value.
- A performance claim has a measurement with the same data before and after.

## Failures

- A failure is not turned into an empty list, zero, null, or success.
- One signal per failure, where the outcome is known, with the ids needed to trace it.
- A pending state has a way out: a timeout, a sweep, or a retry.

## Interface and copy

- A shared control is used or extended, not copied.
- Each control has an accessible name, keyboard access, and visible focus. Color is not the only signal.
- Loading, empty, error, and disabled states exist.
- Text goes through the localization system as whole sentences with named values.

## Tests

- Each behavior change has a test that fails without it.
- A rule is tested once, at the layer that owns it.
- The expected value is written by hand. A mock does not return the result the test claims to prove.
- Tests wait for a signal, not for time to pass.
