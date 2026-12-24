# Property Tests

Use StreamData only when a pure invariant covers useful input space better than more examples.

## Good property shapes

- Tiling or partition relationships.
- Invariance across a state change.
- Algebraic identities and bounds.
- Deterministic key generation.
- Disjointness and never-merge rules.
- Totality across valid public inputs.
- Money sign and magnitude rules.

Keep database, LiveView, resolver, and mock behavior in focused examples. Generated database setup
multiplies expensive inserts, while mock expectations usually describe one test execution.

## Authoring rules

- Use `ExUnit.Case, async: true` for a pure subject.
- Use `ExUnitProperties` and `@moduletag :property`.
- Put the property beside the example file in `*_property_test.exs`.
- Extract reusable generators into named private functions.
- Use fixed generator bounds that do not depend on the current date.
- Assert a relationship instead of reimplementing the production algorithm.
- Include generated values in a useful assertion message.
- Keep the runtime below approximately one second per property.
- Build valid generators instead of filtering most generated values.

Keep named boundary examples when they document a unique exact result. A property can replace
repetitive examples only after the retained contract and failure quality remain clear.

When a property finds a defect, keep the shrunk counterexample as an explicit regression example.
The property continues to search the wider space.

## Mutation testing

Do not add a mutation-testing library without an explicit dependency evaluation. Some releases
(for example older `muzak` or `exavier` versions) do not work with current Elixir toolchains and can
report invalid results. Use only a maintained implementation that the project has already adopted.

Use properties and hand-selected counterexamples when stronger evidence is necessary for money,
tenant, or compatibility behavior.
