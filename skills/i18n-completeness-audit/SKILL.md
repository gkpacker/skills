---
name: i18n-completeness-audit
description: Find user-facing copy that is not fully localized. Use for hard-coded text in HEEx, GraphQL errors, emails, push, chat messages or AI output, an empty or fuzzy msgstr, a string built by concatenation, a plural without ngettext, a date, number or currency formatted by hand, or text stored in the database in one language.
---

# Audit i18n completeness

Read AGENTS.md, CLAUDE.md, and the applicable rules, especially any on
translation style, localized catalog data, layering and email templates, then
the rules of the requested area. Report first. Apply only on an implementation
request or in audit-tree apply mode.

First find the supported locales (`ls priv/gettext`, `rg -n 'locales|default_locale' config`).
By default, copy is localized at the transport, in every supported locale in the
same change. This audit covers every surface that reaches a user: web, API and
GraphQL errors, email, push, messaging channels, AI and MCP output, exports and
share pages.

## Find candidates

```sh
rg -n '>\s*[A-ZÀ-Ú][a-zà-ú]+( [a-zà-ú]+)+\s*<' lib/*_web -g '*.heex' -g '*.ex'
rg -n '(placeholder|title|aria-label|alt|label)="[A-ZÀ-Úa-zà-ú][^"{]*"' lib/*_web
rg -n 'put_flash\(\w+, :\w+, "' lib/*_web
rg -n 'gettext\("[^"]*" <>|gettext\("[^"]*#\{' lib
rg -c '^msgstr ""$' priv/gettext -g '*.po'
rg -n '^#, fuzzy' priv/gettext
rg -n 'Calendar\.strftime|:erlang\.float_to_binary|Float\.round|"[$€£] ?#\{' lib
rg -n 'message: "' lib -g '*schema*' -g '*resolver*' -g '**/schema/**' -g '**/resolvers/**'
```

Count `msgstr ""` per file after subtracting the header entry of each
catalog, and check multi-line entries, whose first line is also `msgstr ""`.
Run `mix gettext.extract --check-up-to-date` for stale references.

## Classify each site

| Finding | Evidence | Repair |
|---|---|---|
| Hard-coded copy | Literal text in a template, flash, error or notification | Gettext at the transport, every locale in the same change |
| Empty or fuzzy entry | The reader falls back to the msgid or to a guess | Fill the `msgstr`; review each fuzzy match |
| Built sentence | Concatenation or interpolation of translated pieces | One msgid with named bindings; word order differs per language |
| Plural | `if count == 1` around two strings | `ngettext` |
| Hand formatting | A date, number, percent or currency built by hand | The shared formatter with the locale and the display currency |
| Stored text | A translated string written to a column | Store the kind; translate on read |
| Wrong locale source | Email, push or chat message rendered in the process locale | Render with the recipient's stored language |
| Catalog copy | A name or description of a seeded catalog in one language | Key each record to a msgid or store one value per locale |
| Missing surface | Web is translated; the GraphQL error or the AI tool is not | Translate at each transport that reaches a user |

Skip log messages, admin and operator pages, developer docs, and provider
identifiers. Legal documents follow the project's own process.

Prove a repair by rendering in every supported locale and asserting each copy.
Check that the longest translation does not overflow its container.

Rank by reach: onboarding, checkout, notifications, then settings. Report
each site with its surface, the expected string per locale, the msgid and the test.
Hand copy in the domain to [presentation-boundary-audit](../presentation-boundary-audit/SKILL.md) and tone or
terminology to the project's translation style guide.
