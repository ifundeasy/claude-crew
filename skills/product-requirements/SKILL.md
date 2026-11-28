---
name: product-requirements
description: Write or update a product requirements document (PRD) — problem, users, goals, metrics, stories, scope, risks — ready for design, engineering, and QA. Use when starting a product or feature, when a request lacks clear scope, or when scope changes.
---

# Product requirements document

## Rules
- Problem before solution. Without evidence, the problem is a hypothesis — label it so.
- Goals are outcomes with measures. Non-goals are explicit.
- Requirements say what and why, not how. Design and implementation choices belong to design and engineering.
- Every requirement has a priority (must, should, could) and traces to a goal.
- The PRD is the single source of truth: update it when scope changes and log the change.

## Procedure
1. **Problem.** Who has it, what happens today, what it costs them or the business. Evidence with sources (research, tickets, analytics) and a confidence level.
2. **Users.** Primary and secondary users, their jobs to be done, and their context of use.
3. **Goals and non-goals.** Two to four goals, each with a measure (`product-metrics`). Explicit non-goals.
4. **Solution outline.** The user-facing capability at story level; alternatives considered and why they were rejected, linking discovery results (`product-discovery`).
5. **User stories.** "As a <user>, I want <capability>, so that <outcome>", each with acceptance criteria (`acceptance-criteria`) and a priority.
6. **Non-functional requirements.** Agree them with engineering (`nfr-specification`): performance, availability, security, privacy, accessibility, localisation.
7. **Constraints and dependencies.** Legal, compliance, contracts, platforms, other teams, data.
8. **Release scope.** First release versus later releases, from the story map (`story-mapping`); deferred items listed explicitly.
9. **Risks and open questions.** Options and one Recommendation each; owner and due date.
10. **Review and sign-off** with design, engineering, QA, and stakeholders; record sign-off and keep the change log.

## Output
Use [prd-template.md](prd-template.md).

## Quality checklist
- [ ] The problem cites evidence or is labelled a hypothesis.
- [ ] Goals are measurable and non-goals exist.
- [ ] Every story has acceptance criteria and a priority, and traces to a goal.
- [ ] Release scope and deferrals are explicit.
- [ ] Open questions have owners and dates.

## Pitfalls
- A solution specification disguised as requirements.
- "Users want X" without a source.
- A PRD left stale after scope changes.
