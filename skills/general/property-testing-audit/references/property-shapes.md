# Property shapes

Ask these questions about a pure function. Most functions fit one or two.

| Shape | Question | Example | A wrong implementation it accepts |
|---|---|---|---|
| Round trip | Does an inverse exist? | Decode what you encoded | Both sides share the same mistake |
| Invariant | What stays fixed? | Installments add up to the total | All the amount in the first installment |
| Same destination | Do two orders of steps agree? | Filter then sum by day, or sum then pick the days | Both paths return zero |
| Idempotence | Does a second run change anything? | Normalize a name twice | A function that does nothing |
| Smaller problem | Does the result for a list follow from its parts? | Total of two lists joined | Every total is zero |
| Easy to verify | Is an answer cheaper to check than to find? | A payment plan covers the debt and no payment exceeds the limit | A valid but poor plan |
| Reference | Is there a slow, obvious version? | Compare with a simple recursive version | The reference has the same mistake |

The last column is why one property is rarely enough. Combine two shapes, or add an
example with a value written by hand. When the inputs are few, such as every status
and plan, test all of them instead of random samples.

The shapes come from Scott Wlaschin's
[Choosing properties for property-based testing](https://fsharpforfunandprofit.com/posts/property-based-testing-2/).
