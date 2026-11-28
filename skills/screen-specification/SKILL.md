---
name: screen-specification
description: Specify a screen or view for building without guessing — layout, components, data fields, actions, states, responsive and keyboard behaviour, wireframe. Use when a feature needs UI design or a build-ready spec, or a built screen needs checking.
---

# Screen specification

## Procedure
1. **Purpose.** The user task, entry points (from the flow), and success condition.
2. **Content priority.** What the user must see first, second, and on demand.
3. **Layout regions.** Header, primary content, secondary content, actions. The visual order matches the reading and DOM order.
4. **Components.** From the design system by name and variant; justify any new component (`design-system`).
5. **Data fields.** Per field: label, source, format (dates, numbers, currency and units per locale), truncation rule, and the empty value.
6. **Actions.** One primary action where possible; secondary actions; destructive actions with a confirmation that names the consequence; disabled actions explain why.
7. **States.** Reference the `interaction-states` matrix for this screen.
8. **Responsive behaviour.** Use the product's breakpoints and describe the layout at each. Content reflows at 320 CSS px wide without horizontal page scrolling (tables and diagrams may scroll inside their own container). Pointer targets are at least 24 × 24 CSS px (WCAG 2.2 AA); 44 × 44 is recommended for primary touch actions.
9. **Keyboard and focus.** Tab order; shortcuts; dialogs move focus in, trap it, and return it on close; skip links on long pages.
10. **Accessibility notes.** Landmarks, heading levels, labels, live regions for asynchronous updates (`accessibility-review`).
11. **Copy.** Every string, via `ux-writing`.
12. **Analytics.** Events and properties (`product-metrics` naming).
13. **Wireframe.** ASCII for low fidelity; a throwaway HTML prototype when interaction or layout behaviour matters.

## Output
Use [spec-template.md](spec-template.md).

## Quality checklist
- [ ] Every field has a source, format, and empty value.
- [ ] Every action has its enabled and disabled conditions.
- [ ] States, responsive behaviour, and keyboard order are specified.
- [ ] Components come from the design system or are justified.
- [ ] All copy is written, not "lorem ipsum".

## Pitfalls
- Specifying only the ideal, data-rich state.
- Desktop-only layouts that break on small screens.
- Visual order that differs from focus order.
