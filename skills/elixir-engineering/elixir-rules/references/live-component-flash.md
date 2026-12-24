# A LiveComponent sends its flash to the parent LiveView

`put_flash/3` inside a LiveComponent writes the component's own `@flash`.
Phoenix copies it to the page only when the component calls `push_navigate/2` or
`push_patch/2`, so a message from a click handler is silently lost.

From a component, `send(self(), {:flash, kind, message})` and handle
`{:flash, kind, message}` in the parent LiveView with `put_flash/3`. Test the
message through the rendered page, not the component's assigns.

A LiveView without an application layout must render `Layouts.flash_group/1`
itself before it uses `put_flash/3`. Test a rejected event through the rendered
alert and retain the submitted form.
