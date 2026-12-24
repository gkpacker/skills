---
name: page-accessibility-audit
description: Audit the accessibility of a whole web page or flow. Use to check keyboard-only use, focus order and focus return, accessible names, headings and landmarks, form errors, color contrast in both themes, text zoom, reduced motion, live updates announced to a screen reader, or before the release of a new page.
---

# Audit page accessibility

Read AGENTS.md, CLAUDE.md, the project's style guide and UI rules (modals,
menus, animation, color), then the rules of the requested area. Report first.
Apply only on an implementation request or in audit-tree apply mode.

A component audit checks one control. This audit checks the page a person
actually crosses. Use the running app through a browser tool (the
`chrome-devtools` tools when available); source reading alone does not prove
focus, contrast or announcements.

## Static leads

```sh
rg -n '<(div|span)[^>]*phx-click' lib -g '*.heex' -g '*.ex'
rg -n '<button[^>]*>\s*<\.icon' lib | rg -v 'aria-label'
rg -n '<img(?![^>]*alt=)' -P lib
rg -n '<input|<select|<textarea' lib -g '*.heex' | rg -v 'aria-label|id='
rg -n 'outline-none|focus:outline-none' lib assets/css | rg -v 'focus-visible|ring'
rg -n 'tabindex="[1-9]' lib
```

A hit is a lead. A `div` with `phx-click` inside a real button, or a fix in
the shared component, changes the verdict.

## Walk the page

Take the accessibility snapshot, then use the page with the keyboard only,
in every theme, at 320 px wide and at 200% zoom.

| Lens | Pass condition |
|---|---|
| Keyboard | Every action is reachable and operable with Tab, Enter, Space, arrows and Escape; nothing traps focus |
| Focus | The order follows the reading order; focus is visible; a sheet or menu takes focus on open and returns it on close; focus survives a LiveView patch |
| Names | Every control, icon button, input and image has a name that says what it does; a figure has its label |
| Structure | One `h1`, headings in order, landmarks for navigation and main, lists and tables marked as such |
| Forms | Each error is text tied to its field and announced; required and invalid states are exposed |
| Color | Text and control contrast meets WCAG AA in every theme; no meaning by color alone (status, up and down) |
| Live updates | A flash, a loading state or an async result is announced; a stream update does not steal focus |
| Motion | `prefers-reduced-motion` removes non-essential motion |
| Target | A touch target is at least 24 px and does not overlap its neighbor |
| Language | The page `lang` matches the rendered locale |

Fix a failure in the shared component when the component causes it, so
every page gains the repair. Record which pages were walked; never call the
app accessible from one page.

Rank by flow: sign in, onboarding, the main task, checkout. Report each
failure with the page, the step, the WCAG criterion, the owner component,
the repair and the proof (snapshot or screenshot). Hand one component's
contract to [liveview-component-audit](../liveview-component-audit/SKILL.md)
and missing translations to
[i18n-completeness-audit](../i18n-completeness-audit/SKILL.md).
