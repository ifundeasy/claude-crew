---
name: technical-editing
description: Edit technical documents in ordered passes — structure, plain language, style and glossary consistency, inclusive language, accessibility, accuracy, and proofreading — never silently changing meaning. Use when polishing docs before publication.
---

# Technical editing

## Rules
- Style authority, in order: the project's own style guide, then the published guide it adopts, then a dictionary. Google's developer documentation style guide uses the same reference hierarchy and calls its contents guidelines, not rules (developers.google.com/style, accessed 2026-11-28).
- Without a project guide, adopt one published guide — for example the Google developer documentation style guide or the Microsoft Writing Style Guide (learn.microsoft.com/style-guide, accessed 2026-11-28) — and record the choice with `decision-record`. Consistency within a document beats any single rule.
- Never change meaning. Where a fix could change meaning, query the author or the subject-matter reviewer.
- Terms come from the glossary and the controlled vocabulary (`content-taxonomy`); UI labels quoted in docs match the product exactly (`ux-writing`).
- Edit from large to small. Do not polish sentences in a section the structural pass may cut.
- Thresholds such as sentence length are guidance; label them as guidance.

## Passes
| Pass | Check | Basis |
|---|---|---|
| 1. Structure | One document type per page; title matches the content; the first paragraph says what the reader gets; headings outline the task; numbered lists for sequences; conditions before instructions | `documentation-structure`; Google style highlights |
| 2. Clarity and plain language | Readers get what they need, can find it, understand it, and use it; key point first; one idea per sentence; active voice and second person; jargon defined and acronyms expanded at first use; written for a global audience | ISO 24495-1:2023 principles; Google style highlights |
| 3. Consistency | Style guide rules for capitalisation, sentence-case headings, punctuation, lists, numbers, dates (`YYYY-MM-DD`), units; one glossary term per concept; code font for code, commands, file names, and values | Project style guide and glossary |
| 4. Inclusive language | No idioms or figurative language that blocks understanding or translation; no unnecessarily gendered, ableist, or violent wording; neutral technical terms (allowlist, denylist, primary, replica), with a legacy keyword kept only in code font where the system requires it; no "simple", "easy", or "quick" | Google inclusive documentation |
| 5. Accessibility | One top-level heading and no skipped levels (WCAG 2.2 SC 1.3.1, 2.4.6); alt text on every informative image, empty alt on decorative ones, a text equivalent for every diagram (1.1.1); link text that names its destination, never "click here" (2.4.4); tables with header rows and not used for layout; no meaning carried by colour alone (1.4.1); no text in images; code blocks tagged with their language | WCAG 2.2; `accessibility-review` for the rendered site |
| 6. Technical accuracy | Every command, value, option, default, version, and limit checked against the code, the contract, or real output; unverifiable items queried | Subject-matter reviewer; output run by the orchestrator |
| 7. Proofread | Spelling, typos, numbering, broken links and anchors, rendering | Docs build and link-check output |

Sources: Google style highlights (developers.google.com/style/highlights), Google inclusive documentation (developers.google.com/style/inclusive-documentation), ISO 24495-1:2023 *Plain language — Part 1: Governing principles and guidelines* (principles confirmed via plainnumbers.org.uk; iso.org/standard/78907.html), WCAG 2.2 (w3.org/WAI/WCAG22/quickref) — all accessed 2026-11-28.

## Procedure
1. **Brief.** Document, audience, purpose, style guide and glossary in force, depth (full edit, copy edit, or proofread), and whether to edit in place or return suggestions.
2. **Read once without editing.** Note the document type and the reader's task.
3. **Run the passes in order.** Record every finding with its location, pass, and severity.
4. **Apply or suggest.** Edit in place only the categories the brief allows; return the rest as suggestions. Meaning-changing edits are always queries.
5. **Glossary.** Propose new or conflicting terms as term | definition | avoid; vocabulary changes go through `knowledge-base-governance`.
6. **Accuracy queries** go to the subject-matter reviewer through the orchestrator, with the command output requested rather than guessed.
7. **Final check.** Request the docs build and link-check output; confirm every must-fix finding is resolved.

## Output
| # | Location | Pass | Severity | Issue | Suggested text | Status |
|---|---|---|---|---|---|---|

Severity: **must fix** — wrong, unsafe, inaccessible, or against a hard rule of the style guide; **should fix** — clarity or consistency; **suggestion** — polish. Add glossary proposals and open author queries below the table.

## Quality checklist
- [ ] The style guide and glossary in force are named; deviations are recorded.
- [ ] All seven passes ran, in order.
- [ ] No meaning changed without a query answered by the author or reviewer.
- [ ] Every image has fitting alt text, every link text names its destination, and no heading level is skipped.
- [ ] Every technical fact was checked against its source or flagged **[UNVERIFIED]**.
- [ ] Every must-fix finding is resolved or has an owner.

## Pitfalls
- Polishing sentences before fixing structure, then cutting the polished section.
- Enforcing personal preference as a rule; the style guide decides, and where it is silent, consistency does.
- Simplifying a technical statement until it is no longer true.
