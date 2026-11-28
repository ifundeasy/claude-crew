---
name: feasibility-study
description: Assess whether a proposal can be done and under what conditions — options and criteria set upfront, technical, economic, legal, operational, and schedule feasibility, and a verdict and Recommendation. Use before a business case or build commitment.
---

# Feasibility study

## Rules
- Feasibility answers "can it be done, and on what conditions"; worth doing is a `business-case` question. Keep economic feasibility to cost range, affordability, and funding fit.
- Set must-pass criteria (any failure stops the option) and scored criteria before assessing. Never move a criterion after seeing the results.
- Assess every option the decision allows, including do nothing.
- Every rating cites evidence from `desk-research` or a named confirming owner; an unsupported rating is **unknown**, never optimistic.
- Labour in person-days or FTE; money only from sourced prices or rates supplied and allowed.
- Legal and regulatory findings identify obligations and questions with sources; they are not legal advice and go to legal counsel for confirmation.

## Dimensions (TELOS)
| Dimension | Key questions | Typical evidence | Related skills |
|---|---|---|---|
| Technical | Can it be built and run with available technology, integrations, skills, and data? Does it meet the required performance, security, and scale? | Official docs, reference implementations, the existing code, benchmarks, spike results | `technical-spike`, `dependency-evaluation`, `system-sizing`, `nfr-specification` |
| Economic | What does it cost to build and run, as a range? Does it fit the budget envelope and funding cycle? | Price pages with dates, quotes, cost models, effort estimates | `solution-cost-model`, `business-case` |
| Legal and regulatory | Which laws, regulations, contracts, licences, and policies apply? Data protection, data residency, sector rules, export control, accessibility, intellectual property? | Governing texts with version, licences, contracts, internal policies | `regulatory-mapping`, `license-compliance`, `contract-review` (confirm with legal counsel) |
| Operational | Will the organisation run and support it? Processes, roles, support load, skills, adoption, change impact? | Process maps, support volumes, team capacity, stakeholder positions | `process-mapping`, `stakeholder-analysis`, `capacity-planning` |
| Schedule | Can it be delivered by the required date given capacity, dependencies, and lead times (procurement, hiring, security review, approvals)? | Delivery estimates in ranges, dependency dates, lead-time evidence | `delivery-planning`, `capacity-planning` |

Add resource or organisational feasibility as a separate dimension only when the decision hinges on it.

## Ratings
| Rating | Meaning |
|---|---|
| Feasible | Evidence shows the criteria are met |
| Feasible with conditions | Met only if named conditions hold; each condition has an owner and a date |
| Not feasible | Evidence shows a must-pass criterion fails and no affordable change fixes it |
| Unknown | Evidence is missing or contradictory; state the cheapest check that resolves it |

Verdict rule per option: any must-pass **not feasible** → no-go; any must-pass **unknown** → not yet determinable, with the checks to run; otherwise go or go with conditions, ranked by scored criteria.

## Procedure
1. **Frame.** The proposal, the decision and decider, the deadline, constraints (budget envelope, dates, policies), and the options including do nothing.
2. **Criteria.** Must-pass and scored criteria per dimension, with weights for scored ones; confirm with the decider before assessing.
3. **Gather evidence** per dimension with `desk-research`; register sources with `source-provenance`.
4. **Assess** each option against each dimension: evidence, rating, conditions, confidence (`research-synthesis`).
5. **Resolve unknowns** cheaply: per unknown, the check (spike, quote, legal question, capacity check), its owner role, effort in person-days, and the date it is needed.
6. **Risks.** The top risks per option as cause → event → impact; a full register with `risk-assessment` when the option proceeds.
7. **Verdict.** Apply the verdict rule; give options and exactly one Recommendation, with the conditions it depends on and what would change it.
8. **Hand over.** Go options feed `business-case` and `decision-record`; unknowns become owned actions.

## Output
Use [feasibility-template.md](feasibility-template.md).

## Quality checklist
- [ ] Do nothing is assessed, and criteria were set before the assessment.
- [ ] All five dimensions are rated for every option, each with cited evidence or marked unknown.
- [ ] Every condition and every unknown has an owner, an effort, and a date.
- [ ] Legal and regulatory findings cite the governing text and version and are flagged for legal confirmation.
- [ ] Costs are ranges with sources; labour is in person-days or FTE.
- [ ] The verdict follows the verdict rule; exactly one Recommendation with its conditions.

## Pitfalls
- Assessing only technical feasibility and discovering a licence, regulation, or support gap after commitment.
- Rating an unknown as feasible because nobody found a blocker.
- A schedule that ignores lead times outside the team: procurement, hiring, security review, approvals.
