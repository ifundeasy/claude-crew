---
name: acceptance-criteria
description: Write testable acceptance criteria for a user story or requirement as Given/When/Then scenarios plus a definition of done. Use when writing or refining stories, checking whether a requirement is testable, or settling whether work is done.
---

# Acceptance criteria

## Rules
- Every criterion has a clear pass or fail.
- Describe behaviour from the user's or system's point of view, never the implementation.
- Cover more than the happy path: alternatives, boundaries, errors, permissions, empty and loading states.
- Use concrete example values ("a cart with 0 items", "a 26-character name"), not vague words ("few", "fast").
- State applicable non-functional expectations with measures.

## Formats
Scenario style for behaviour:

```gherkin
Scenario: <name>
  Given <precondition>
  When <action or event>
  Then <observable outcome>
  And <further outcome>
```

Rule style for simple constraints: a checklist of verifiable statements ("The export contains one row per invoice in the selected period").

## Procedure
1. Restate the story and its outcome.
2. Main success scenario.
3. Alternative valid paths.
4. Boundaries: empty, minimum, maximum, exactly at the limit, just over it.
5. Errors: invalid input, dependency failure, timeout, conflict, duplicate submission.
6. Permissions: who may and may not act, and what others see.
7. States: loading, empty, partial, offline, concurrent edit — where relevant.
8. Non-functional: performance, accessibility, localisation, audit, privacy — where they apply to this story.
9. Out of scope for this story.
10. Definition of done, team-wide: code reviewed; criteria covered by automated tests where feasible, green in the end-of-unit run; documentation updated; accessibility checked; released as agreed (flag or production); monitoring in place; accepted by the product-manager. Verify finished work against the criteria with `acceptance-verification`.

## Quality checklist
- [ ] Every criterion has a pass or fail.
- [ ] Boundary, error, and permission cases are covered.
- [ ] Concrete values are used in examples.
- [ ] Nothing describes implementation.
- [ ] Out-of-scope items are listed.

## Pitfalls
- "The system should be user-friendly."
- Happy path only.
- Criteria that restate the story instead of testing it.
