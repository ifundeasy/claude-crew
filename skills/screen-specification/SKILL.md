---
name: screen-specification
description: Specify a screen or view for building without guessing — layout, components, data fields, actions, states, responsive and keyboard behaviour, wireframe. Use when a feature needs UI design or a build-ready spec, or a built screen needs checking.
---

# Screen specification

## Rules
- A screen specification is the UI contract: build to it, never to a guess or to memory of another product.
- For parity or clean-room work (`reverse-engineering`, `clean-room-protocol`) a slice is **ready to build** only when it has a measured reference (sizes, positions, styles, and events per breakpoint and theme, from the UI measurement record of `behavioral-specification`) and ruled copy (every string written in our words by its owning role and approved). A missing piece goes back to the specification side before the slice is briefed.
- A parity UI contract carries no code, style class lists, DOM identifiers, copied identifiers, or reference UI copy; reference strings are cited by location only. Our icons and illustrations come from our own design made without reference to the reference's, or from a licensed set; reference icons are never redrawn or traced.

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
14. **Parity UI contract** (parity or clean-room work only): fill the parity sections of the template (Parity UI contract).

## Parity UI contract
| Section | Content |
|---|---|
| Routes | Paths and entry points of the area in our own naming; deep links |
| Layout per breakpoint | Regions, order, sizes, and positions at each breakpoint and theme, from measured values |
| Components | Our design-system component and variant per element (`design-system`) |
| Interactions and events | Trigger, response, focus movement, keyboard path |
| Animation | What moves, duration, easing, reduced-motion behaviour |
| Use cases | The user tasks the area serves, each linked to parity rows |
| Data and permissions | Fields, sources, and what each role may see and do |
| Edge cases | Empty, error, loading, overflow, long text, many items, offline (`interaction-states`) |
| Acceptance checks | Given/When/Then per use case and edge case (`acceptance-criteria`) |
| Coverage | Parity rows and specification IDs covered; rows not covered and why |
| Review | Reviewer roles, date, ruling on each open question, copy ruling |
| Measured reference | Link to the UI measurement record: viewports, themes, pixel ratios, fixture, simulated rows |

## Output
Use [spec-template.md](spec-template.md).

## Quality checklist
- [ ] Every field has a source, format, and empty value.
- [ ] Every action has its enabled and disabled conditions.
- [ ] States, responsive behaviour, and keyboard order are specified.
- [ ] Components come from the design system or are justified.
- [ ] All copy is written, not "lorem ipsum".
- [ ] Parity work: the slice has a measured reference and ruled copy before it is briefed; every parity section is filled or marked not applicable with a reason.

## Pitfalls
- Specifying only the ideal, data-rich state.
- Desktop-only layouts that break on small screens.
- Visual order that differs from focus order.
- Briefing a parity slice from screenshots or memory before the measurement and copy ruling exist.
