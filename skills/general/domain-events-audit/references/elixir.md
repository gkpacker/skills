# Elixir notes for domain-events-audit

Read the skill first. These commands find leads in an Elixir and Phoenix project; run them from the repository root.

## Inventory facts and reactions

```sh
rg -l 'PubSub\.broadcast|def broadcast' lib                      # publishers, and private copies of one
rg -l 'Oban\.insert|Job\.new\(' lib/<app>/<context>
rg -n '(defer|skip|suppress)_\w+|broadcast\?|notify\?' lib       # flags that turn a reaction off
rg -n 'def track_\w+|\.capture\(' lib                          # analytics emitters; then search their callers
rg -n 'crontab|Cron' config lib                                  # jobs that repair later
```
