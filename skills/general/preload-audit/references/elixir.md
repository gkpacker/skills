# Elixir notes for preload-audit

Run the source inventory in a separate VM from the repository root; `<skill-dir>` is this skill's directory. Pass paths to narrow it. Never parse repository sources inside the running app.

```sh
elixir <skill-dir>/scripts/sites.exs lib
```

Each line lists location, syntax and top-level associations or helper. Prioritize these candidates.

- `loop` and `helper_loop` mark a repository preload or a function named `preload_*` in a comprehension or inline enumeration callback. Follow the helper to the read. Check already-loaded associations, forced reloads, empty inputs, conditional branches and writes. A list preload usually issues one query per association level with IDs. N+1 requires evidence that query count grows with the parent list.
- `check_join` marks a separate load sharing an association or binding name with a visible join. Compare parent, filters, select fields and soft deletion. A join may filter parents while a separate preload fetches all children. A reporting subquery may select computed fields absent on the ordinary association.
- Review `repo`, `separate`, `joined`, `mixed` and `dynamic` for unused data and high fan-out. Trace nested specs, named captures, aliases, indirect helper calls and joins composed elsewhere manually. The inventory covers literal Elixir syntax and makes no claim about runtime reachability.

For a to-one join compare `preload([customer: c], customer: c)` with a separate load. Count parallel Ecto tasks.

Run the scanner regression tests with `elixir <skill-dir>/scripts/test_sites.exs`. The inventory itself is advisory.
