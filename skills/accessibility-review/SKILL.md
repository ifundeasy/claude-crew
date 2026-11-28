---
name: accessibility-review
description: Review a design or built UI for WCAG AA accessibility with automated scans and manual keyboard, screen-reader, zoom, and contrast checks, giving severity-rated findings and fixes. Use before a UI ships, in an accessibility audit, or on a complaint.
---

# Accessibility review

## Rules
- Default target: WCAG 2.2 level AA unless the organisation states another. WCAG 2.2 has been a W3C Recommendation since 2023-10-05 and WCAG 3 was still a draft as of 2026-11; re-check the status when it matters.
- Automated tools catch only part of the issues. Keyboard and screen-reader checks are mandatory.
- A local browser run (Lighthouse, automated scans) is a heavy job: size and run it within the machine budget in `e2e-testing` (low priority, capped parallelism, peak CPU and RAM reported).
- Every finding cites its success criterion (SC) and location, and proposes a fix.

## Checks
| Area | Success criteria (level) |
|---|---|
| Text alternatives | 1.1.1 Non-text content (A) |
| Structure | 1.3.1 Info and relationships (A) — headings, landmarks, lists, table headers; 1.3.2 Meaningful sequence (A) |
| Colour and contrast | 1.4.1 Use of colour (A); 1.4.3 Contrast 4.5:1, large text 3:1 (AA); 1.4.11 Non-text contrast 3:1 (AA) |
| Resize and reflow | 1.4.4 Resize text 200% (AA); 1.4.10 Reflow at 320 CSS px (AA); 1.4.12 Text spacing (AA) |
| Keyboard | 2.1.1 Keyboard (A); 2.1.2 No keyboard trap (A); 2.4.3 Focus order (A); 2.4.7 Focus visible (AA); 2.4.11 Focus not obscured (AA) |
| Navigation | 2.4.1 Bypass blocks (A); 2.4.2 Page titled (A); 2.4.4 Link purpose (A); 2.4.6 Headings and labels (AA) |
| Pointer | 2.5.3 Label in name (A); 2.5.7 Dragging movements (AA); 2.5.8 Target size minimum 24 × 24 CSS px (AA) |
| Time and motion | 2.2.1 Timing adjustable (A); 2.2.2 Pause, stop, hide (A); 2.3.1 Three flashes or below (A) |
| Forms and errors | 3.3.1 Error identification (A); 3.3.2 Labels or instructions (A); 3.3.3 Error suggestion (AA); 3.3.4 Error prevention for legal, financial, data (AA); 3.3.7 Redundant entry (A); 3.3.8 Accessible authentication (AA) |
| Predictability | 3.2.1 On focus (A); 3.2.2 On input (A); 3.2.3 Consistent navigation (AA); 3.2.6 Consistent help (A) |
| Language | 3.1.1 Language of page (A); 3.1.2 Language of parts (AA) |
| Robust | 4.1.2 Name, role, value (A); 4.1.3 Status messages (AA) |

## Procedure
1. **Scope:** screens and flows, target level, browsers and assistive technologies in scope.
2. **Automated scan** where a tool is available (for example axe or Lighthouse, run by the orchestrator or frontend engineer); record the tool and version.
3. **Keyboard-only pass** through every flow: reach, operate, see focus, escape.
4. **Screen-reader smoke test** of key flows (for example NVDA or JAWS on Windows, VoiceOver on macOS and iOS, TalkBack on Android); state which were not tested.
5. **Zoom and reflow:** 200% text, 320 CSS px width, text-spacing override.
6. **Contrast** of every colour pair and focus indicator (`design-system` has the formula).
7. **Content:** alternative text, labels, error messages, page language.
8. **Findings** with severity and fixes.

| Severity | Meaning |
|---|---|
| Critical | Blocks a task for some users |
| Serious | Task possible only with great difficulty |
| Moderate | Causes friction or confusion |
| Minor | Annoyance or inconsistency |

## Output
1. Findings: # | severity | SC | location | issue | fix.
2. Conformance summary per SC: pass, fail, not applicable, not tested.
3. What was not tested and why.

## Quality checklist
- [ ] Keyboard and screen-reader checks were done, or their absence is stated.
- [ ] Every finding cites an SC, a location, and a fix.
- [ ] The conformance summary distinguishes "not tested" from "pass".

## Pitfalls
- Declaring conformance from an automated scan alone.
- ARIA added where native HTML elements would do.
- Focus indicators removed for visual reasons.
