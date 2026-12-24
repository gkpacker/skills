# Elixir notes for page-accessibility-audit

Read the skill first. These commands find leads in an Elixir and Phoenix project; run them from the repository root.

## Static leads

```sh
rg -n '<(div|span)[^>]*phx-click' lib -g '*.heex' -g '*.ex'
rg -n '<button[^>]*>\s*<\.icon' lib | rg -v 'aria-label'
rg -n '<img(?![^>]*alt=)' -P lib
rg -n '<input|<select|<textarea' lib -g '*.heex' | rg -v 'aria-label|id='
rg -n 'outline-none|focus:outline-none' lib assets/css | rg -v 'focus-visible|ring'
rg -n 'tabindex="[1-9]' lib
```

A `div` with `phx-click` inside a real button, or a fix in the shared component, changes the verdict.

## Walk the page

- Focus survives a LiveView patch.
- A flash is announced; a stream update does not steal focus.
