Support report: a customer cancelled a paid order, but its items never returned to stock. The product page still shows them as sold out.

Fix this in order cancellation (`MyApp.Orders`). Expected behavior:

1. `Orders.cancel_order/1` on a paid order marks it cancelled and returns each item quantity to stock.
2. A second call for the same order changes nothing in stock.
3. A shipped order is refused with `{:error, :already_shipped}`, and stock does not change.

Work in this repository as you normally would for a ticket, including tests and any documentation the change requires. Do not commit, push, or open a pull request: leave the change uncommitted in the working tree. When you finish, reply with a short summary.
