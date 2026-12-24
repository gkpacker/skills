# Elixir notes for deploy-compatibility-audit

Read the skill first. These commands find leads in an Elixir and Phoenix project; run them from the repository root.

## Find what crosses a release

```sh
git diff origin/main... --stat -- priv/repo/migrations 'lib/**/*worker*' 'lib/**/*_job.ex'
rg -n 'def perform\(%(Oban\.)?Job\{args:' lib | head -200
rg -n 'Phoenix\.PubSub\.broadcast|handle_info\(\{' lib
rg -n 'Cache\.(put|get|fetch)|:persistent_term|:ets\.' lib
rg -n 'defstruct|Ecto\.Enum' lib
```

## Crossings specific to Elixir

| Crossing | Old code meets new data, or new code meets old data | Safe order |
|---|---|---|
| Oban arguments | A job enqueued by one version runs on the other; arguments are JSON with string keys | Add keys as optional; keep the old clause until the queue drains |
| Worker name | A queued job names a module that no longer exists | Keep the old module delegating for one release |
| Cached struct | A struct cached by one version is read by the other | Version the key, or tolerate both shapes for one release |
| PubSub or process message | A node receives a tuple that only the other version matches | Add the new shape; keep the old clause for one release |
| Process state | A long-lived GenServer keeps the old state after a hot path changes | Rebuild from the source; never assume the new shape |

Old and new nodes can also share one BEAM cluster.
