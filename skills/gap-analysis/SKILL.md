---
name: gap-analysis
description: Compare current and target state per capability across people, process, technology, data, and governance — evidenced levels, sized gaps, root causes, owners, and a sequenced plan. Use for readiness, maturity against a framework, or vendor fit.
---

# Gap analysis

## Rules
- For capability parity with one reference product, use `parity-matrix`.
- The target comes from a cited source: strategy, regulation, standard (exact version and clause), contract, or confirmed requirement. Without one, the target is a proposal for the decider to confirm.
- The current state comes from evidence: documents, system data, samples, observation, interviews. A self-assessment without evidence is labelled as such.
- Define one level scale before scoring and use it throughout. When assessing against a framework, use the framework's own scale.
- Describe what is missing, not only the score difference.
- Every gap ends with an action that has an owner and a due date, or is explicitly accepted by a named role on a date.

## Default scale
A generic five-level maturity scale; guidance only, replace it with the framework's scale where one applies.

| Level | Meaning |
|---|---|
| 0 Absent | Does not exist |
| 1 Initial | Ad hoc; depends on individuals |
| 2 Repeatable | Done consistently by some; not documented |
| 3 Defined | Documented, owned, and followed |
| 4 Measured | Controlled with metrics and targets |
| 5 Optimising | Improved continuously from the measurements |

## Dimensions
| Dimension | Examples of what to assess |
|---|---|
| People | Roles, skills, capacity, ownership |
| Process | Documented steps, controls, hand-offs, performance (`process-mapping`) |
| Technology | Systems, integrations, environments, tooling |
| Data | Availability, quality, ownership, retention |
| Governance | Policies, decision rights, compliance, reporting |

## Procedure
1. **Frame.** Scope, target and its source, the decision the analysis informs, assessors, and the assessment date.
2. **Capabilities.** Decompose the scope into capabilities or requirements (capability map, requirement set, or framework clauses); one row each.
3. **Current state** per capability and dimension, with evidence and its date. For framework control status, use the `control-mapping` register as current-state evidence.
4. **Target state** per capability, with its source.
5. **Gap.** What is missing, its size, and its root cause, so the action fixes the cause rather than the symptom.
6. **Prioritise.** Mandatory gaps (legal, regulatory, contractual) first with their deadlines; then impact (1–5) × urgency (1–5), each score 4 or 5 with a one-line rationale.
7. **Options** for each high-priority gap: build, buy, partner, train or hire, change process or policy, or accept. Each with effort in person-days, cost where sourced, and residual gap; one Recommendation.
8. **Action plan.** Sequence by dependency and priority; owner, due date, success measure. Feed delivery into `delivery-planning` or `roadmap-planning`, funding into `business-case`, and accepted gaps into `risk-assessment`.
9. **Re-assess** on a set date with the same scale and evidence rules.

## Output
1. Gap register:

   | ID | Capability | Dimension | Current (level, evidence, date) | Target (level, source) | Gap and root cause | Impact | Urgency | Priority | Recommended action | Effort (person-days) | Owner | Due |
   |---|---|---|---|---|---|---|---|---|---|---|---|---|

2. Summary: gap count by priority and dimension; the five most important gaps with their options and one Recommendation.
3. Accepted gaps: gap, accepted by (role), date, review date.
4. Sequenced action plan.

## Quality checklist
- [ ] Every target cites its source, or is marked as a proposal to confirm.
- [ ] Every current-state rating cites dated evidence, or is labelled a self-assessment.
- [ ] One scale is defined and used throughout.
- [ ] Mandatory gaps are separated and carry deadlines.
- [ ] Every gap has an owned, dated action or a recorded acceptance.

## Pitfalls
- Gold-plated targets that no source requires.
- Scores without evidence, which turn the analysis into opinion.
- Actions that treat symptoms because root causes were skipped.
