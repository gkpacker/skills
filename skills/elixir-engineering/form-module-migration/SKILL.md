---
name: form-module-migration
description: "Move the casting, defaults and validation of a Phoenix LiveView create or edit form into its own embedded-schema module, with tests in the same change. Use for one form or to inventory and migrate many."
---

# Form Module Migration

The project's own rules and commands win over this skill.

## Build the inventory

For one named form, read that flow and skip to the contract. For a wider request:

1. Read the project's agent instructions and its LiveView form rules, if any.
2. Search LiveViews, LiveComponents, and HEEx, in the project's own web directory:

   ```sh
   rg -n "phx-submit|phx-change|to_form|embedded_schema|changeset" lib/my_app_web
   ```

3. Record each flow's route, owning module, template, state shape, domain write, tests, and files shared with other flows.
4. Classify it as already module-backed, candidate, or intentionally without a form module. Give a reason for the last group.
5. Show the complete inventory before you edit. Include small modals, inline editors, admin forms, onboarding steps, and settings sheets.

A flow is a candidate when it holds user-editable fields, casts, validates, normalizes, or sets defaults, and submits to the domain. Exclude confirmation modals, one-click toggles, and uploads that own no form state.

Create and edit are one flow when they share fields, validation, and owner. Split them when their domain commands or contracts differ.

## Move one flow at a time

- Lock uncertain behavior with a test before you move it.
- Keep the extraction and its tests in the same change.
- Migrate flows that share a LiveView, helper, or translation catalog in sequence, not in parallel.
- Extract a shared helper first only when several flows need it now. Keep that change behavior-neutral.

## The form contract

Create an embedded Ecto schema next to its LiveView. It owns:

- editable fields and types;
- defaults and initialization from an entity;
- casting and validation;
- merging of partial params;
- normalization of masked or localized input;
- the attributes or command given to the domain.

Authorization, persistence, analytics, messages, and side effects stay where they are. The LiveView must:

- store state with `to_form/2`;
- validate on `phx-change` and merge partial params through the form module;
- call `Ecto.Changeset.apply_action/2` before the domain write;
- render each field's error in reserved space;
- keep localization, theme, responsiveness, and authorization behavior.

When `elixir-rules` is installed, read its LiveView forms reference for error timing, money masks, and digit-only fields.

## Tests

1. Form module: defaults, casting, validation, merging, and submission shape.
2. LiveView or LiveComponent, with `Phoenix.LiveViewTest`: open the flow, trigger a visible error, correct it, submit, and assert the visible result and the persisted state.
3. Browser test: only for behavior that needs a browser, such as a JavaScript hook or a third-party SDK. Use the project's existing tool.

Select by stable IDs or `data-*` attributes. Read persisted state through a public domain function when one exists. Do not assert localized flash text when a structural or persisted assertion proves the contract.

## Finish

Run the project's checks and the affected tests. Compare the inventory with the code and report the flows migrated, the ones that remain, the ones excluded with their reason, and what you did not run. Commit, push, open pull requests, or merge only when asked.
