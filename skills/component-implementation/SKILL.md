---
name: component-implementation
description: Build UI components and pages in any framework from the screen spec, states, and design tokens — accessible, responsive, localisable, with data states and tests. Use when implementing or changing a screen, component, or form, or fixing spec drift.
---

# Component implementation

## Rules
- The specification is the scope: screen specification, interaction-state matrix, design-system tokens and components, copy table, API contract, and acceptance criteria. A missing or contradictory item is a question for the product designer (design) or the tech lead (contract), through the orchestrator — never a guess.
- Reuse the design system's components and variants before writing a new one. A new component or variant is the designer's decision.
- Semantic HTML first. Use ARIA only when no native element exists, and then follow the WAI-ARIA Authoring Practices pattern for that widget (https://www.w3.org/WAI/ARIA/apg/): ARIA roles add no keyboard behaviour or styling by themselves.
- Semantic tokens only. No literal colour, spacing, font size, line height, radius, shadow, z-index, breakpoint, or duration in component code. A missing token is requested from the designer, not invented.
- Every state in the matrix is implemented, or marked N/A in the spec. Never only the ideal state.
- The client is untrusted and public. Client validation is for feedback only; the server stays the authority. Anything in the bundle, source maps, or client-exposed environment variables is readable by every user.

## Procedure
1. **Collect the spec set** and build the coverage table (Output). Note every gap; ask in one batch, each question with a recommended answer.
2. **Find what exists:** design-system components, tokens, layout primitives, data-fetching and form utilities, and one existing screen built the same way. Copy its pattern.
3. **Structure.** Landmarks, one `h1` and an ordered heading outline, lists, tables with headers, `button` for actions and `a` for navigation. DOM order equals visual and focus order.
4. **Style** with semantic tokens; build mobile-first with the product's breakpoints; use container queries for components that live in regions of different widths where the browser support policy allows. Reflow at 320 CSS px without horizontal page scrolling; pointer targets at least 24 × 24 CSS px (`accessibility-review`); respect `prefers-reduced-motion`; check light and dark themes.
5. **States.** Implement each row of the `interaction-states` matrix, including the data states below. Loading placeholders reserve the final size so content does not shift (`web-performance`).
6. **Keyboard and focus** (table below).
7. **Names and announcements.** Every interactive element has an accessible name that contains its visible label; icon-only controls get a label; images get `alt` (empty for decoration); inputs have a `label`; errors are linked with `aria-describedby` and set `aria-invalid`; asynchronous results are announced through a polite live region (`role="status"`).
8. **Copy and localisation.** Take every string from the copy table (`ux-writing`) into the project's message catalogue: no concatenated sentences, plural and gender rules in the message format (for example ICU MessageFormat), dates, numbers, currency, and units through `Intl` or the project's formatter with the user's locale and time zone. Use CSS logical properties so right-to-left layouts work. Translations of labels up to 10 characters average 200–300% of the English length (W3C, citing IBM figures); test with a pseudo-locale.
9. **Forms and validation.** Mirror the server's rules from the contract (type, required, length, range, pattern, allowed values) — generated from the shared schema where the project supports it. Validate on blur and on submit, not on every keystroke; on submit, move focus to the first invalid field or an error summary. Map server validation errors (for example 400 or 422 with field details) onto the same fields. Keep user input on every error. Prevent double submission.
10. **Security pass** (client subset of `secure-coding`, table below).
11. **Tests** (`automated-testing`): one component test per specified state, keyboard interaction, and validation rule, querying by role and accessible name. Run the project's automated accessibility check in component tests where configured.
12. **Verify by hand:** keyboard-only pass, 320 CSS px, 200% zoom, both themes, and a screen-reader smoke test where available; capture screenshots per breakpoint and state for the designer's review. Then report through `implementation-workflow`.

## Data states
| Outcome | Show | Implementation note |
|---|---|---|
| Pending | Loading state of the matrix | Skeleton of the final size; region-level, not page-level |
| Success with data | Ideal or overflow state | Truncation and formatting as specified |
| Success, no data | First-use or empty-result state | Distinguish "nothing yet" from "nothing matches" |
| 401 | Session-expired state | Preserve input; return to the same place after sign-in |
| 403 / 404 | Permission-denied or not-found state | Do not reveal whether a protected resource exists |
| 409 | Concurrent-change state | Show the conflict; never silently overwrite |
| 400 / 422 | Field errors | Map to fields; keep input |
| 429, 5xx, timeout, offline | Error, partial, or offline state with retry | Retry automatically only idempotent reads, with backoff |
| Superseded request | Nothing | Cancel or ignore stale responses (for example `AbortController`) so the last request wins |

## Keyboard and focus
| Situation | Behaviour |
|---|---|
| Tab order | Follows DOM order; no positive `tabindex` |
| Focus indicator | Always visible, token-based, never obscured by sticky content |
| Composite widget (tabs, menu, listbox, grid) | One tab stop; arrow keys inside (roving `tabindex` or `aria-activedescendant`) per the APG pattern |
| Dialog | Focus moves in, is trapped, `Escape` closes, focus returns to the trigger (a native modal `dialog` makes the rest of the page inert and closes on `Escape`) |
| Client-side route change | Move focus to the new page's main heading or announce the new title |
| Content removed (item deleted) | Move focus to a logical neighbour, never to `body` |

## Client-side security
| Do | Never |
|---|---|
| Render untrusted data through the framework's escaping | `innerHTML` or its framework equivalents with untrusted data; if HTML must render, sanitise with the project's vetted sanitiser |
| Use publishable, scope-restricted keys only when a third-party SDK needs a client key | Ship secret keys, private tokens, or internal URLs in code, environment variables, or source maps |
| Keep session tokens where the security design says (typically `HttpOnly` cookies set by the server) | Move tokens into `localStorage` or URLs without security review |
| Validate redirect targets against an allow-list | Navigate to a user-supplied URL or `javascript:` scheme |
| Send analytics events with the specified properties only | Send personal data, form contents, or tokens to analytics, logs, or error trackers |

## Output
| Spec item (screen, state, breakpoint, string, rule) | Implementation (`path:line`) | Test | Manual check | Status |
|---|---|---|---|---|

Then: screenshots per breakpoint and state, open spec gaps with the question raised, and the `implementation-workflow` report.

## Quality checklist
- [ ] Every spec item in the coverage table is implemented and tested, or listed as an open gap.
- [ ] No literal design values in component code; all styling uses semantic tokens.
- [ ] Every interactive element is reachable and operable by keyboard, has a visible focus indicator, and has an accessible name.
- [ ] Loading, empty, error, and stale-response handling exist for every data request.
- [ ] Client validation matches the server's rules, and server errors map to fields without losing input.
- [ ] No hard-coded user-facing strings; no secrets or personal data in the bundle, logs, or analytics.
- [ ] Layout checked at every breakpoint, at 320 CSS px, at 200% zoom, and in every theme.

## Pitfalls
- A `div` with a click handler instead of a `button`: no keyboard access, no role, no name.
- Building only the data-rich state seen in the mock-up, then discovering empty, error, and slow-network states in production.
- Validation rules copied by hand from the server that drift apart after the next contract change.
