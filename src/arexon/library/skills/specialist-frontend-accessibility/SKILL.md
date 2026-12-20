---
name: specialist-frontend-accessibility
description: "Implement or review accessible frontend interactions, semantics, focus and readable state changes."
---

# Frontend accessibility

- Scope: The affected user interaction and rendered content; retain the product's design system and existing behavior.

1. Identify the user's task and the states they must perceive or control. Choose semantic elements that match the interaction; do not replace a button with a clickable container solely for styling convenience.
2. Check keyboard navigation, visible focus, labels and error association along the actual path. Dynamic loading, validation and empty states must communicate useful information without relying only on color or animation.
3. Verify contrast, zoom and narrow-layout behavior on the relevant surface. Inspect real rendered output when available, including overflow and focus after updates; source attributes alone do not prove an accessible interaction.
4. Test the changed path with representative content and failure cases. Keep automated findings separate from manual keyboard or assistive-technology observations, and mark unavailable checks explicitly.

Return the implementation and observed accessibility scope. Do not claim universal compliance from one scanner result or hide content to improve a visual score.

Content status: CONTENT_CANDIDATE. Copyright AreXoN Labs. License: MIT.
