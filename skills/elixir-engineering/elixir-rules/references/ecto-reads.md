# The number of queries does not grow with the list

- Do not call `Repo` or a function that queries inside `Enum`, `for`, or a
  function component. Collect the ids and load once.
- `Repo.preload/2` on a list runs one query per association. In a loop it runs one
  per parent.
- Preload only what the caller reads.
- Use a join preload for a to-one association that is already joined with the same
  filters: `preload([account: a], account: a)`. Do not join two collections: their
  rows multiply, and so does a `sum`.
- `limit` with a joined collection limits joined rows, not parents. Limit the
  parent ids in a subquery, then load the collection.
- Filter and aggregate in SQL, not with `Enum.filter/2` after a broad read.
- Use one grouped query for several months or categories, and fill the empty ones.
- Load a value once and pass it down. Read it again after a lock or a write when
  correctness needs it.
- In GraphQL, load nested fields with Dataloader, not with a query per parent.
- Do not add a cache to hide a repeated read.

For a read that grows, count the queries in a test. Attach to the repo's
`[:my_app, :repo, :query]` telemetry event, run the read with one parent and with
ten, and assert the same count and the correct rows. Fewer queries is not proof of
lower latency: measure it on the same data before you claim it.
