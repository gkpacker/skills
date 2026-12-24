# Production-reachable states

Do not encode a nil, empty, or "legacy" branch until you prove production can still produce that row.

Why: branches for impossible states add code, tests, and doubt that nobody can remove later.

Check the column constraint, the changeset that writes the field, and whether a backfill already assigned every row. A factory insert is not proof. If the column is still nullable and domain code plus tests still name the shape (for example, orders with `account_id: nil` from before accounts existed), keep the branch. If nothing in `lib/` can write that shape anymore, do not copy it into a new helper and do not add a new test for it.

Test fixtures follow the same rule. Build records the way production builds them, scoped to the owner the test reads. A factory default that leaves an owner or scope field empty creates a row production cannot produce, and scoped reads will treat it as belonging to someone else.
