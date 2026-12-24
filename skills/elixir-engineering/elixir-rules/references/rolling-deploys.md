# Old and new releases run together

During a rolling deploy both versions share the database, Oban, the cache, and
the cluster. Installed mobile apps stay old for months. If the project stops
every node before a deploy, only the queue, cache, token, and public API rows
apply.

| Shape | Safe order |
|---|---|
| New column | Nullable or with a default, deploy, backfill, then enforce |
| Removed column | Stop reading and writing it, deploy, remove it in a later release |
| New `Ecto.Enum` value | Release the code that loads it before the code that writes it |
| Oban arguments | Add keys as optional. Keep the old clause until the queue drains |
| Worker or queue name | Keep the old module delegating until its jobs are gone, scheduled ones too |
| Cached struct | Put a version in the key, or accept both shapes for one release |
| PubSub or process message | Add the new shape and keep the old clause for one release |
| Session or signed token | Accept both until the old one expires |
| GraphQL or public API | Add only. Never remove, rename, or narrow a field |

- Oban arguments come back from JSON with string keys and string values.
- If the previous release cannot read what this one writes, the change is
  one-way. Say it in the PR and split the change.
- Prove a job or message change with a test that passes the old shape to the new
  code.
- Add compatibility code only for a shape that really crosses a release, and say
  when to delete it.

Locks, indexes, and timeouts of the migration are in [migration safety](migration-safety.md).
