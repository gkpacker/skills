---
name: ecto-changeset-audit
description: "Review Ecto.Changeset pipelines for external input, internal updates, validation timing, nested associations and constraint mapping. Use for create and partial-update behavior."
---

# Ecto Changeset Audit

Read AGENTS.md, CLAUDE.md and the applicable project rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

Narrow this search to the requested area.

```sh
rg -n '\b(cast|change|put_change|cast_assoc|cast_embed|validate_required|unsafe_validate_unique|unique_constraint|foreign_key_constraint)\(' lib
```

1. Compare `cast/4` permitted fields with the operation’s input contract. Trace server-owned values separately through `change/2` or `put_change/3`. Check how mixed key types, empty values, omitted fields and explicit `nil` behave for the installed Ecto version.
2. Follow create and update on an existing record. Contrast `get_change/3` with `get_field/3` and validations on changed fields with requirements on the final state. For `cast_assoc` and `cast_embed`, inspect preload scope, nested IDs and replacement behavior.
3. Compare each constraint annotation with the actual database constraint and its name. A valid changeset can still fail at persistence. Check conversion to field errors, including composite uniqueness. An early uniqueness query cannot guarantee a concurrent write.

Report schema, operation, field, input and resulting change or error. Specify a pure changeset case and a persistence test for database-enforced behavior. Use `ecto-types-audit` for custom conversion callbacks.
