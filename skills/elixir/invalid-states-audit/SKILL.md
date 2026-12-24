---
name: invalid-states-audit
description: Find invalid states in Elixir structs, DTOs, value objects and maps. Use to review normalized versus verified data and impossible combinations.
---

# Invalid States Audit

Read AGENTS.md, CLAUDE.md and the applicable rules. Report by default. Edit only on an implementation request or in audit-tree apply mode. Narrow these starting points to the selected scope.

```sh
rg -n 'defstruct|@enforce_keys|@opaque|struct!|def new\(' lib
rg -n 'defmodule [\w.]*(Verified|Validated|Normalized|Identity|Plan|Request)\w*' lib test
```

1. Trace construction, deserialization, updates and pattern matches. Compare the states that storage, providers and users can produce with those the type permits. Read migrations before assuming nil or legacy data is impossible.
2. Separate raw input from resolved facts. Prefer required keys on a record and constructors for cross-field invariants. Required keys allow nil. An opaque type only helps if consumers do not inspect its representation. Preserve ownership checks under lock even with a verified DTO.
3. Test the constructor and actual consumer, including a stale authorization, replay or changed state where relevant. Check that Inspect and serializers expose only intended fields. Avoid manufacturing records in tests that production cannot produce.

Report the owner, caller, evidence, impact, smallest justified change and regression proof. Separate verified findings from candidates and name any checks left to CI.
