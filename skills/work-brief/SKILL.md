---
name: work-brief
description: Write a self-contained handoff brief for one unit of work — goal, scope, files, patterns, acceptance criteria, tests, rollback — so an engineer or subagent can execute it unaided. Use when delegating implementation or splitting a plan into tasks.
---

# Work brief

The brief is the only context the implementer gets. Write it for someone who has not seen the conversation.

## Rules
- One brief = one reviewable change, ideally one or two days of work.
- Acceptance criteria are observable and testable. "Works correctly" is not a criterion.
- State what is out of scope as explicitly as what is in scope.
- Point to files, documents, and example code to read; do not paste whole files.
- Never include secret values.
- The implementer stops and reports when blocked or when the work needs to go beyond scope; they do not improvise scope.

## Procedure
1. **Goal** — one sentence, an outcome, not an activity.
2. **Context** — why it matters; link to the plan or decision record; the current behaviour with file references.
3. **Scope** — in and out.
4. **Where** — files and modules likely touched; an existing example of the pattern to follow.
5. **Acceptance criteria** — Given / When / Then, or a checklist of observable results.
6. **Tests** — tests to add or update, including failure paths; the command to run the related tests.
7. **Constraints** — conventions, performance, security, compatibility; no new dependency without approval.
8. **Dependencies** — briefs or inputs that must land first.
9. **Rollback** — how to undo the change.
10. **Definition of done** — related tests pass, review approved, documentation updated, no new warnings.
11. **Questions** — where to ask, and the default assumption if no answer arrives.

## Template
```markdown
# Brief <ID> — <title>

**Goal:** <one sentence>

**Context:** <why; links; current behaviour with file:line references>

**Scope in:** <list>
**Scope out:** <list>

**Read first:** <files, docs, example of the pattern to follow>
**Likely touched:** <files or modules>

**Acceptance criteria**
- [ ] Given <state>, when <action>, then <observable result>

**Tests:** <tests to add or update; command to run related tests>

**Constraints:** <conventions, performance, security, compatibility, no new dependencies>

**Depends on:** <brief IDs or inputs>

**Rollback:** <how to undo>

**Done when:** related tests pass · review approved · docs updated · no new warnings

**If blocked:** stop and report to <orchestrator or owner>; default assumption if no answer: <…>
```

## Quality checklist
- [ ] A newcomer could execute it without asking a question.
- [ ] Every acceptance criterion is testable.
- [ ] Scope out is explicit.
- [ ] Rollback is stated.

## Pitfalls
- Over-specifying the solution so the implementer cannot adapt to what they find, or under-specifying so they guess.
- Hidden scope ("refactor this while you are there").
- Briefs that depend on context only the author has.
