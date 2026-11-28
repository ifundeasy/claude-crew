---
name: design-system
description: Define, extend, or audit a design system — tokens, light and dark themes with contrast-checked colours, accessible components with states, and governance. Use when starting a visual system, adding a component or token, or fixing UI inconsistency.
---

# Design system

## Rules
- Two token tiers: primitive tokens hold raw values (`blue-600`); semantic tokens name a purpose (`color-text-primary`, `color-bg-danger`). Components use semantic tokens only.
- Themes swap semantic values. Every semantic pair meets WCAG contrast in every theme: 4.5:1 for normal text, 3:1 for large text (at least 24 px regular or 18.66 px bold), 3:1 for UI components, focus indicators, and meaningful graphics (WCAG 1.4.3, 1.4.11).
- Never convey meaning by colour alone (WCAG 1.4.1).
- Respect reduced-motion preferences; motion explains change, it does not decorate.
- Reuse before creating: a new component needs a use case existing components cannot meet.

## Contrast calculation
Contrast ratio = (L1 + 0.05) / (L2 + 0.05), where L1 is the lighter relative luminance. Relative luminance L = 0.2126 R + 0.7152 G + 0.0722 B, with each sRGB channel c (0–1) linearised as c / 12.92 when c ≤ 0.04045, else ((c + 0.055) / 1.055) ^ 2.4. Verify borderline results with a contrast tool when one is available.

## Procedure
1. **Audit what exists.** Colours, type sizes, spacings, radii, shadows, and components in use (from tokens, stylesheets, and the component library); count variants; list duplicates and near-duplicates.
2. **Primitive scales.** Spacing on a 4 px or 8 px base; a type scale with line heights; radius; elevation; motion durations and easing; breakpoints.
3. **Semantic tokens and themes.** A table of each semantic token's value per theme; compute contrast for every text/background, icon/surface, and focus/background pair; list failures with fixes.
4. **Components.** Inventory: purpose, variants, sizes, states (`interaction-states`), accessibility behaviour (role, keyboard interaction, labelling), do and don't.
5. **Documentation.** Usage guidance and examples next to each token group and component.
6. **Governance.** How to propose, review, add, version, and deprecate tokens and components; the owner.

## Output
1. Token tables (primitive and semantic per theme).
2. Contrast results: pair | theme | ratio | requirement | pass or fail.
3. Component inventory: component | variants | states | accessibility | status (new, changed, deprecated).
4. Migration notes for replacing duplicates.

## Quality checklist
- [ ] Components reference semantic tokens only.
- [ ] Every colour pair passes contrast in every theme, or the failure is listed with a fix.
- [ ] Every component defines its states and keyboard behaviour.
- [ ] Duplicates have a migration path.

## Pitfalls
- Dark theme made by inverting colours without re-checking contrast.
- Tokens named after values (`blue-button`) instead of purpose.
- One-off components that should have been variants.
