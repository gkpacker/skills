---
name: i18n-completeness-audit
description: Audit user-facing text and formatting across locales. Use for untranslated templates, errors, messages, emails, exports, missing catalog entries, plurals and locale-sensitive dates or amounts.
---

# Audit i18n completeness

Read AGENTS.md, CLAUDE.md, and the applicable rules, especially any on
translation style, localized catalog data, layering and email templates, then
the rules of the requested area. Report first. Apply only on an implementation
request or in audit-tree apply mode.

Identify supported locales, fallback chains and catalog formats from configuration.

By default, copy is localized at the transport, in every supported locale in the
same change. This audit covers every surface that reaches a user: web, API and
GraphQL errors, email, push, messaging channels, AI and MCP output, exports and
share pages.

## Find candidates

Search rendered literals, accessibility attributes, error construction and hand formatting. Compare extracted keys with every locale, including empty, fuzzy and missing plural forms. Check what renders with fallback disabled. See the [Elixir notes](references/elixir.md) for Gettext commands.

## Classify each site

| Finding | Evidence | Repair |
|---|---|---|
| Hard-coded copy | Literal text in a template, flash, error or notification | Translation lookup at the transport, every locale in the same change |
| Empty or fuzzy entry | The reader falls back to the message key or to a guess | Fill the translation and review each fuzzy match |
| Built sentence | Concatenation or interpolation of translated pieces | One message key with named bindings; word order differs per language |
| Plural | `if count == 1` around two strings | Use locale-aware plural rules |
| Hand formatting | A date, number, percent or currency built by hand | The shared formatter with the locale and the display currency |
| Stored text | A translated string written to a column | Store the kind; translate on read |
| Wrong locale source | Email, push or chat message rendered in the process locale | Render with the recipient's stored language |
| Catalog copy | A name or description of a seeded catalog in one language | Key each record to a message key or store one value per locale |
| Missing surface | Web is translated; the GraphQL error or the AI tool is not | Translate at each transport that reaches a user |

Skip log messages, admin and operator pages, developer docs, and provider
identifiers. Legal documents follow the project's own process.

Prove a repair by rendering in every supported locale and asserting each copy.
Check that the longest translation does not overflow its container.

Rank by reach: onboarding, checkout, notifications, then settings. Report
each site with its surface, the expected string per locale, the message key and the test.
Hand copy in the domain to [presentation-boundary-audit](../presentation-boundary-audit/SKILL.md) and tone or
terminology to the project's translation style guide.
