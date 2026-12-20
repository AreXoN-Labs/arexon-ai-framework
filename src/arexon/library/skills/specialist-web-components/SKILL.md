---
name: specialist-web-components
description: "Define interoperable custom-element lifecycle behavior. Use when custom elements expose attributes, properties, events or shadow DOM interactions."
license: MIT
---

# Define interoperable custom-element lifecycle behavior

## Activation

Use when custom elements expose attributes, properties, events or shadow DOM interactions. Do not use for wrapping ordinary markup in custom elements without an interoperability need.

## Procedure

1. Identify which public inputs are attributes and which are JavaScript properties. Define conversion and reflection rules without treating every string attribute as a correctly typed application value.

2. Keep connected and disconnected lifecycle work repeatable because elements can be moved or reattached. Pair event listeners and observers with their owning connection lifecycle.

3. Choose event bubbling and composition intentionally across shadow boundaries. Preserve accessible native controls and document which parts of the implementation are public styling or interaction surfaces.

4. Exercise construction before definition, attribute changes, property assignment and detach/reattach behavior. Test the public element as an external consumer rather than reaching directly into private implementation state.

## Variant and failure path

A property assigned before custom-element upgrade can shadow an accessor defined later. Apply the established upgrade pattern where needed and test that pre-definition assignment survives without bypassing future updates.

## Acceptance

- Attributes, properties and public events retain their documented conversion and propagation behavior.
- Reattachment and upgrade tests avoid duplicate listeners, lost values or inaccessible interactions.

Return the changed behavior, observed checks and remaining limitations. A successful fixture does not establish unexecuted production or platform behavior.

## Provenance

Original procedure, copyright AreXoN Labs, MIT. Public inventory metadata informed topic selection only; no upstream instruction text copied. Content status: CONTENT_CANDIDATE.
