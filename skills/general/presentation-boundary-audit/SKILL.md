---
name: presentation-boundary-audit
description: Find presentation built inside domain logic. Use for translation calls, labels, formatted money or dates, CSS variants, HTML, URLs or translated text stored in a column outside the web layer, and for notification copy mixed into the service that delivers it.
---

# Audit the presentation boundary

Read AGENTS.md, CLAUDE.md, and the project's layering and translation rules.
Report first. Apply only on an implementation request or in audit-tree apply mode.

Trace which layer turns native domain values into localized text or links. Identify the renderer for each surface, including background notifications.

## Find candidates

Search domain sources for translation keys, formatting helpers, markup, routes and link builders. Exclude actual renderers. See the [Elixir notes](references/elixir.md) for search commands.

The counts are leads. Open each hit and classify it.

| Class | Evidence | Repair |
|---|---|---|
| Stored text | A translated or formatted value reaches a write or bulk update | Store the kind and native values; the reader builds the text. State what happens to rows already written |
| Schema or read returns text | A label, sentence, CSS variant or formatted figure in the result | Return `{kind, native values}`; name the web helper that owns the sentence |
| Service owns its copy | One module decides, delivers and writes the title or body | Move the text to a renderer taking kind, values and locale |
| URL in the domain | A web endpoint, a route helper or a URL template | Return the record; the boundary or email renderer builds the link |
| Legitimate transport | Email, AI or chat output, a copy module | No finding |

## Decide

For each finding trace one caller per transport. Report whether each already
translates the same kind, and whether the text is compared, parsed or stored
downstream. A user-facing literal with no localization is a finding as well.
Distinguish untranslated validation keys from messages already rendered.

Reject a repair that only moves a translation call to another domain module, or
that adds a locale argument to a calculation.

Report source and caller locations, the kind and values to return, the
boundary owner, the tests to keep, and the guard or ratchet that stops a new
one. Hand error shapes to
[error-contract-audit](../error-contract-audit/SKILL.md) and copy quality to
[i18n-completeness-audit](../i18n-completeness-audit/SKILL.md). Stored text needs a decision
on existing rows: state it and do not write a data migration without a request.
