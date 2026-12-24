# Elixir notes for i18n-completeness-audit

First find the supported locales (`ls priv/gettext`, `rg -n 'locales|default_locale' config`).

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

Use `ngettext` for plural forms.
