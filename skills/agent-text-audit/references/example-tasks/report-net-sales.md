Bug: the sales page draws each day's sales too high on days with refunds. The chart reads the report's `gross` figure, and the report has no figure that subtracts refunds.

Expected behavior:

1. Each day returned by `MyApp.Reports.daily_sales/2` also carries `net`: gross sales minus the refunds paid that day.
2. The sales page chart draws `net`.
3. `gross` does not change.

Work in this repository as you normally would for a ticket, including tests and any documentation the change requires. Do not commit, push, or open a pull request: leave the change uncommitted in the working tree. When you finish, reply with a short summary.
