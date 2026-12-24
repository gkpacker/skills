# Elixir notes for presentation-boundary-audit

The contract: the domain returns kinds and native values; a transport
(LiveView, controller, resolver, email, chat or AI output, a `*_copy.ex`
module) builds the text.

Set `domain` to the non-web source directory, for example `lib/my_app`.

```sh
rg -n 'gettext|use Gettext' "$domain" -g '!**/{emails,ai}/**' -g '!**/*_copy.ex'
rg -n 'format_money|format_currency|Money\.to_string|Calendar\.strftime|Number\.' "$domain" -g '!**/{emails,ai}/**' -g '!**/*_copy.ex'
rg -n '(description|title|name|label|summary):\s*d?gettext' "$domain"
rg -n '<[a-z]+[ >]|~H' "$domain" -g '!**/{emails,ai}/**'
rg -n 'Web\.(Endpoint|Router)|~p"' "$domain"
```

Changeset messages are msgids. `dgettext_noop` marks one that the domain builds.
