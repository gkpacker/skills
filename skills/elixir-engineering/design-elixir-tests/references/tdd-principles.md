# Test-driven principles in functional code

Ideas from two books, adapted to functions, values and processes. Read this when you
write tests first, when a test is hard to write, or when you decide what a good test is.

- **TDD**: Kent Beck, *Test-Driven Development: By Example*.
- **GOOS**: Steve Freeman and Nat Pryce, *Growing Object-Oriented Software, Guided by Tests*.

These are summaries in our own words, not quotes.

## What changes without objects

| In the books | In Elixir |
|---|---|
| An object with collaborators | A function with arguments, or a service that coordinates pure functions |
| Mock the roles an object talks to | Double a behaviour at the edge of the system. Pass data to everything else. |
| Tell, don't ask | Return a decision as data, then let one owner run the effects |
| Object state after a call | The returned value, the stored row, or the message received |
| Inject a collaborator | Pass a value. Pass a module only when production has two. |
| A mock to discover an interface | A typespec or `@callback` written from the caller's need |

GOOS uses interaction tests to design messages between objects. Functional code has fewer
messages to design, so it needs fewer doubles. Its advice about edges still applies in full.

## Principles to keep

| Principle | Source | Practice |
|---|---|---|
| Test list | TDD | Write the cases before the code, including limits and refusals. Turn one into a test at a time. |
| See it fail | TDD, GOOS | Run the test before the fix. It must fail on the behavior, with a message that names the problem. |
| Assert first | TDD | Write the expected result, then the call, then the smallest data it needs. |
| Evident data | TDD | Show in the test why the expected value follows from the input. |
| Triangulate | TDD | If a constant passes, add an example with another result. A property does this for many inputs. |
| Isolated tests | TDD | Order and parallel runs do not change a result. Each test owns its rows, names and processes. |
| Listen to the test | GOOS | Difficult setup is feedback about the production design. Change the design first. |
| Allow queries, expect commands | GOOS | Stub what returns data. Verify what changes something outside. |
| Only double types you own | GOOS | Wrap the third-party client. Test the wrapper against the real protocol. |
| Say no more than needed | GOOS | Check the values that matter to this behavior. Extra checks break for unrelated changes. |
| Useful failures | GOOS | The message alone should point to the cause. |
| Start end to end | GOOS | First make one thin path work through the real entrypoint, then fill in the rules below it. |
| Behavior, not structure | Beck, [Test Desiderata](https://testdesiderata.com/) | A refactor keeps the tests green. A behavior change turns one red. |

The desiderata compete: a test that predicts production well is often slower. Combine many
fast tests of the rules with a few through storage and transport, instead of one kind for all.

## Added by functional practice

- **Pure decisions, thin effects.** Most cases become a call and a comparison. See the
  `decisions-and-effects` reference of `elixir-rules` when it is installed.
- **Properties** state a law over many inputs. Read [property-tests.md](property-tests.md).
- **All the cases.** When the inputs are a few atoms, test every combination in a table.
- **Processes only for process behavior.** Test ordering, timeouts and restarts with a
  process, and the state change as a function. Wait for a message, never for time.
- **A contract that both sides check.** A behaviour gives the names. Typespecs checked in
  tests, or a shared test that runs against each adapter, give the meaning.

Do not apply these as a quota. A coordination service with one path needs one good
integration test, not a pure module, a property and three doubles.
