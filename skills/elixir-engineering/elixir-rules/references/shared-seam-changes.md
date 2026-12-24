# A change to a shared seam is tested through its callers

Some functions run on almost every request or render: entitlement or plan
resolution, the authentication `on_mount`, SQL access gates, a shared function
component or formatter. Their callers pass shapes that the feature's own tests
never build, such as a `%User{}` that is not saved yet, with `id: nil`.

## Rule

- Before you add a lookup to a shared seam, read the lookups next to it and copy
  each guard clause they have. If `plan_for_user(nil)` returns `nil`,
  the new lookup does too.
- Run the tests of every caller file, not only the tests of the feature. List
  the callers with `grep -rln "Module.function" lib`, map each file to its
  `test/` sibling, and run those paths.
- A resolver or controller's tests do not always mirror its path. Find them by
  grepping `test/` for the root field or route name.
- When you change the text a shared formatter returns, run every test that
  asserts that output.
- A shared function component is a seam too. Before you change its markup, grep
  `test/` for its old classes and icon selectors, run the tests of every page
  that renders it, and give the element a `data-*` attribute for tests to select.
- Before you move a class off a shared shell element (such as the padding of a
  shared sheet or layout), grep the stylesheets for selectors that target that
  element by id or class, and run the browser (E2E) features that measure it.
- After you merge the main branch into a branch that changes a shared seam, run
  the caller tests again. Main brings new tests that encode the old rule, and
  git reports no conflict for them.
- A value that appears in many assertions (a plan price, a limit) is a shared
  seam. After a change or a merge, grep `test/` for the old value in every form
  (formatted, cents, decimal) and run each file that asserts it as output.
- Widening the values a shared validator accepts widens every caller. List each
  entrypoint that passes client input to the validator, and keep each one to the
  values it sells or allows, with a test.
- A test that needs a user without access inserts the fixture that models it
  (for example a lapsed user), not a free-plan user who may keep access.

Why: a new lookup added to a hot function without its `nil` guard passed the
feature tests and failed dozens of unrelated tests in CI.
