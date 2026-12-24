---
name: liveview-component-audit
description: Audit Phoenix LiveViews, LiveComponents, function components, and HEEx for component boundaries, shared UI controls, Storybook coverage, assigns, lifecycle, events, accessibility, and rendering cost. Use for a LiveView component review, reusable-control inventory, or Storybook coverage audit; produces evidence and scoped repair recommendations.
---

# LiveView Component Audit

Assess how a page, its components, and its browser hooks cooperate. Find concrete
defects, misplaced responsibilities, and reusable UI that needs a shared owner
and Storybook coverage.

## Scope and authority

An audit request authorizes inspection and a report. Save artifacts in an
untracked scratch directory unless the caller supplies a report path. Follow existing authority
when the user also requests repairs; an audit alone does not authorize source
edits or publication. Preserve events, IDs, messages, navigation, and component
contracts unless the requested repair changes them explicitly.

Read `AGENTS.md`, `CLAUDE.md` and the applicable rules, especially any on the
design system, forms, hook state and flash messages. Use the project's own style
guide for visual rules (sheets, segmented controls, semantic colors, overflow,
animation, translation). Inspect current owners instead of copying a token or
markup inventory into the report.

Check `mix.lock` and the installed dependency source or version-matched official
documentation before applying framework API advice. Read the project's
architecture notes on the web and domain boundary, when it has them.

## Inventory the real component tree

Start at the requested route, page, component, or directory. Trace its parents
and callers, imported function components, slots, nested LiveComponents,
co-located Forms, hooks, and matching tests. Include layout and flash owners
when they affect the visible result. Search beyond the requested directory for
shared callers; record that wider dependency inspection separately from repair scope.

| Component / function | Kind and responsibility | Parents / callers | Inputs and state owner | Events / messages / hooks | Existing proof |
| --- | --- | --- | --- | --- | --- |

Distinguish routed LiveViews, stateful LiveComponents, function components,
and plain presentation helpers. Trace aliases, imports, dynamic component calls,
and `send_update` targets before declaring a component unused. Mark unknown
reachability rather than assuming a text search proves absence.

## Audit the contracts

Use these lenses where they apply. A search hit is a lead; trace the reachable
caller and observable consequence before reporting a defect.

| Lens | Questions and evidence |
| --- | --- |
| Responsibility | Does the component own coherent UI state or rendering? Do business policy, calculations, provider calls, or multi-step writes bypass the owning facade? Keep selection, navigation, subscriptions, and UI task handling at the web boundary. |
| Inputs and assigns | Are required inputs, types, defaults, slots, and global attributes clear? Check function-component `attr`/`slot` contracts and actual LiveComponent props. Find parent updates that overwrite edits or defaults that hide a missing required input. Trace each duplicated value to its authoritative owner. |
| Identity and lifecycle | Do component IDs remain stable for the intended entity? Check multiple instances, list reorder, entity replacement, removal and reopening. Trace `mount`, `update`, `update_many`, parameter changes, and navigation where present; find stale state and unintended resets. |
| Events and messages | Does each DOM event reach its intended parent or `@myself` target? Trace payload names, hook pushes, `send_update`, parent messages, visible flash, and navigation. Check lost or duplicate actions and stale updates after the selected entity changes. |
| Scope and permissions | Does the parent pass the current tenant and the required actor or scope? Trace tenant switches, revoked access, delayed results, and client-supplied IDs into domain authorization. Hiding a button does not authorize its event. |
| Forms | Inspect typed Forms, partial-param merging, validation timing, submit projection, retained input, reset paths, and input masks against the owning rules. Trace invalid and rejected submissions to visible errors. |
| Hooks and async work | Identify server-owned and client-owned DOM/state. Check patch behavior, hook cleanup, event listeners, timers, reconnect, and reopen. Trace subscriptions and task completion, cancellation or stale-result rejection; connected-only side effects must not repeat on the disconnected render. |
| Reuse and public API | Does every reusable control or composition have a shared component owner? Identify copied controls, competing implementations, missing variants, and callers that bypass the owner. Basic controls do not need a minimum caller count to warrant a component. |
| Storybook coverage | Does each shared component have stories that render its real implementation, supported variants, states, and interactions? Distinguish missing infrastructure, missing stories, stale stories, and unverified runtime behavior. |
| Accessibility and UI states | Inspect labels, accessible names, native semantics, keyboard activation, focus entry/return, Escape behavior, dialogs, and tab semantics where applicable. Check loading, empty, error, success, disabled and narrow-width states, both themes, localization, and reduced motion against relevant rules. |
| Rendering and data cost | Trace queries during rendering or component updates, repeated per-row loads, parent rerender work, unbounded assigns/collections, stream identity, and unnecessary full-assign passing that obscures dependencies. Measure before claiming excessive queries, diff size, memory, or latency. |

Choose a boundary for its responsibility, not a line-count target. A function
component suits presentation with explicit inputs. A LiveComponent can own
state and events while sharing its LiveView process; it is not a separate
process or an automatic performance improvement. Keep legitimate lifecycle
and presentation logic out of proposed domain services. Do not prescribe
streams, `update_many`, async loading, or component extraction without a
specific responsibility, lifecycle, reuse requirement, or measured cost that
the change resolves.

Do not mark a query in `mount` wrong solely because the initial request has
disconnected and connected stages. Trace which stage needs the data, the
navigation contract, and actual repeated work. Do not infer a missing
LiveComponent contract from the absence of function-component declarations.

## Require shared owners for reusable UI

Inventory buttons, icon buttons, action links, inputs, selects/dropdowns,
checkboxes, radios, switches, segmented controls, badges, tooltips, and overlays.
Include reusable compositions such as a labeled field with errors or a modal
footer. Trace the existing owners and their callers before proposing another
implementation. Reusable primitives warrant a shared owner even when the
selected scope currently has only one caller.

| Control / pattern | Shared owner and API | Callers and copied implementations | Supported variants / states | Storybook entry / gaps |
| --- | --- | --- | --- | --- |

Pages compose these components. The owner contains the control's HTML,
semantic tokens, focus behavior, disabled/loading behavior, and accessibility
contract. Flag page-local copies of those responsibilities, including similar
controls with different classes or event wiring. A private helper in each page
does not supply one shared owner. Raw HTML inside the owning primitive is its
implementation, not a violation; use raw-tag counts as search leads rather
than automatic extraction totals.

Check buttons for action, submit, destructive, loading, and icon-only cases,
and keep navigation semantics on links. Preserve `type`, `form`, names/values,
global attributes, `phx-*` targets and payloads, IDs, hooks, and localized
accessible names. For selectors and inputs, preserve FormField binding,
selection, error timing, keyboard behavior, and focus return. Prefer explicit
variants of the current owner when they cover the real control contract.

If a repository rule still permits copying a reusable control, report that
policy conflict and the affected callers. Recommend updating the owning rule
alongside an authorized migration. An audit does not silently waive the shared
owner requirement or migrate unrelated pages.

## Audit Storybook as the component catalog

Discover the installed Storybook package/backend, route, story directory,
asset configuration, and commands instead of assuming filenames or versions.
For a LiveView-native catalog, check the installed `PhoenixStorybook` contract
or its [official documentation](https://phoenix-storybook.hexdocs.pm/).
Reuse the repository's chosen setup when one exists. Missing infrastructure is
an explicit catalog gap; an audit alone does not install it.

Require an identifiable story for every shared component in scope. Stories
call the production component with deterministic fixtures and the real theme
tokens and required hooks. Copied demonstration markup is not component
coverage. Use a fixture host when a stateful component needs parent messages
or event handling; do not trigger real writes, provider calls, or use customer
data to demonstrate a control.

Map applicable coverage rather than requiring a combinatorial product:

- Public variants and sizes; icon-only and text-plus-icon forms where supported.
- Default, selected, open/closed, loading, disabled, read-only, empty, error,
  and success states that belong to the component's contract.
- Light/dark themes, narrow containers, long labels, and content in every supported locale.
- Keyboard activation, focus entry/return, Escape, selection, and error behavior
  for interactive components, including reduced motion where relevant.

Check that stories explain required inputs, slots, emitted events/messages,
and expected state transitions. Record story paths and covered cases in the
control matrix. Separate a missing story from one that exists but does not
load, omits a supported state, or demonstrates an obsolete API.

When the runtime is available, open the relevant stories through the repository's
runtime tools and exercise the claimed interactions. Static story declarations
do not prove rendering or accessibility. Storybook is the visual and interaction
catalog; parent LiveView and domain tests still own authorization, navigation,
and persistence contracts. Report unavailable runtime checks as evidence gaps.

## Establish proof

Map each suspected defect to its smallest meaningful oracle:

- Presentation states and attributes: render the existing function component.
- Component events, parent messages, navigation, and authorization: exercise
  the real parent LiveView and assert a visible or persisted result.
- Casting and validation matrices: use the co-located Form; business branches
  belong to the domain owner.
- DOM patching, focus, keyboard behavior, layout, and hook integration: use
  a running browser (a browser MCP or test driver the project has).
- Performance: capture a bounded, repeatable scenario and report workload,
  query counts or timings, and conditions. Static suspicion is not a measurement.

For test changes, follow the project's LiveView test guidance (the
`design-elixir-tests` skill when it is installed).
`render_component/2` alone does not exercise stateful component events or
parent wiring. Await relevant async work instead of adding sleeps. Follow
the repository's local check limits; a source audit does not require a full
suite or a browser session unless its conclusions depend on runtime evidence.
State unavailable browser or runtime evidence as a gap.

For a measured interaction, use the [LiveView runtime audit](../liveview-runtime-audit/SKILL.md) to separate connected events, task copies and retained heap.

## Report and hand off

Return the component inventory, the reusable-control ownership and Storybook
coverage matrix, and prioritized findings. Each finding includes:

- Severity and confidence, exact source locations, and the parent/caller path.
- The reachable trigger, expected behavior, observed behavior or static evidence,
  and the concrete user or maintenance cost.
- The proposed owner and smallest repair, affected shared callers, and contracts
  to preserve, including event names, IDs used by hooks/tests, and messages.
- Existing proof, missing proof, checks actually run, and runtime limitations.

Separate confirmed defects, evidence gaps, and optional design improvements.
Record reviewed components with no finding and unreviewed paths. Never label
the entire application audited from one page or declare a runtime defect fixed
from source inspection.

Route broader permission questions to
[authorization-scope-audit](../authorization-scope-audit/SKILL.md). When they are
installed, route domain assembly findings to `entrypoint-centralization-audit`
and authorized repairs to `entry-point-orchestration`, input ownership to
`form-module-migration` and coverage ownership to `test-audit`. Keep those
follow-ups within the requested scope. An authorized repair also follows the
repository's documentation, verification, and PR requirements.
