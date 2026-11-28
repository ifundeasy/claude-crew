---
name: ux-writing
description: Write and review interface copy — labels, errors, empty states, confirmations, glossary — clear, consistent, localisation-ready, in a string table. Use when writing UI text, reviewing copy, standardising error messages, or preparing for translation.
---

# UX writing

## Principles
- Clear before clever. Plain language, short sentences, the key word first.
- Consistent: one term per concept, from the glossary.
- Neutral by default; calm and specific in errors; no humour in failures.
- Inclusive: no idioms, slang, or culture-specific references; address the user directly.
- Sentence case for UI text unless the product's style guide says otherwise.

## Patterns
| Element | Do | Avoid |
|---|---|---|
| Button | Verb + object: "Save invoice" | "OK", "Submit", "Yes" |
| Link | Describes the destination: "View payment history" | "Click here" |
| Error | What happened + how to fix: "The file is larger than 10 MB. Choose a smaller file." | "Error 413", "Invalid input", blaming the user |
| Empty state | Why it is empty + next action: "No invoices yet. Create your first invoice." | A blank area |
| Destructive confirmation | Name the object and consequence: "Delete 3 invoices? This cannot be undone." Buttons: "Delete invoices" / "Cancel" | "Are you sure?" with "Yes" / "No" |
| Success | Confirm what happened; offer undo: "Invoice sent to finance@example.com. Undo" | "Success!" |
| Helper text | The constraint before the user hits it: "Use 8 or more characters" | Revealing rules only in the error |

## Localisation readiness
- No string concatenation; use whole sentences with named placeholders (`{count} invoices`).
- Plural and gender forms through ICU MessageFormat or the platform's equivalent.
- Allow for text expansion in other languages; never fixed-width labels for text.
- Dates, numbers, and currencies via locale-aware formatting, never hard-coded formats.
- No text inside images.

## Procedure
1. **Context:** user, task, state, available space, platform.
2. **Draft** every string with an ID; check terms against the glossary.
3. **Review** against the patterns; read it aloud; confirm accessible names match visible labels (WCAG 2.5.3).
4. **Deliver** the string table.

## Output
| String ID | Location | Text | Variables / plural forms | Max length | Context for translators |
|---|---|---|---|---|---|

Plus glossary additions: term | definition | avoid.

## Quality checklist
- [ ] Every action label is a specific verb.
- [ ] Every error says what happened and how to fix it.
- [ ] Destructive confirmations name the object and the consequence.
- [ ] Terms match the glossary.
- [ ] No concatenated strings; placeholders are named.

## Pitfalls
- Developer error messages shown to users.
- Different words for the same thing across screens.
- Copy written after layout, then cut to fit.
