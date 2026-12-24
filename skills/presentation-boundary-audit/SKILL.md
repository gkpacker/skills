---
name: presentation-boundary-audit
description: Find presentation built inside the Elixir domain layer. Use for Gettext, labels, formatted money or dates, CSS variants, HTML, URLs or translated text stored in a column outside the web layer, and for notification copy mixed into the service that delivers it.
---

# Audit the presentation boundary

Read AGENTS.md, CLAUDE.md, and the project's layering and translation rules.
Report first. Apply only on an implementation request or in audit-tree apply mode.

The contract: the domain returns kinds and native values; a transport
(LiveView, controller, resolver, email, chat or AI output, a `*_copy.ex`
module) builds the text.

## Find candidates

Set `domain` to the non-web source directory, for example `lib/my_app`.

```sh
rg -n 'gettext|use Gettext' "$domain" -g '!**/{emails,ai}/**' -g '!**/*_copy.ex'
rg -n 'format_money|format_currency|Money\.to_string|Calendar\.strftime|Number\.' "$domain" -g '!**/{emails,ai}/**' -g '!**/*_copy.ex'
rg -n '(description|title|name|label|summary):\s*d?gettext' "$domain"
rg -n '<[a-z]+[ >]|~H' "$domain" -g '!**/{emails,ai}/**'
rg -n 'Web\.(Endpoint|Router)|~p"' "$domain"
```

The counts are leads. Open each hit and classify it.

| Class | Evidence | Repair |
|---|---|---|
| Stored text | A translated or formatted value reaches a changeset, `insert_all` or `update_all` | Store the kind and native values; the reader builds the text. State what happens to rows already written |
| Schema or read returns text | A label, sentence, CSS variant or formatted figure in the result | Return `{kind, native values}`; name the web helper that owns the sentence |
| Service owns its copy | One module decides, delivers and writes the title or body | Move the text to a sibling `*_copy.ex` taking kind, values and locale |
| URL in the domain | A web endpoint, a route helper or `~p` | Return the record; the boundary or email renderer builds the link |
| Legitimate transport | Email, AI or chat output, a copy module | No finding |

## Decide

For each finding trace one caller per transport. Report whether each already
translates the same kind, and whether the text is compared, parsed or stored
downstream. A user-facing literal with no Gettext call is a finding as well.
Changeset messages are msgids; `dgettext_noop` marks one that the domain builds.

Reject a repair that only moves the Gettext call to another domain module, or
that adds a locale argument to a calculation.

Report source and caller locations, the kind and values to return, the
boundary owner, the tests to keep, and the guard or ratchet that stops a new
one. Hand error shapes to
[error-contract-audit](../error-contract-audit/SKILL.md) and copy quality to
[agent-text-audit](../agent-text-audit/SKILL.md). Stored text needs a decision
on existing rows: state it and do not write a data migration without a request.
