---
name: backlog-prioritization
description: Prioritise a backlog with one explicit method (RICE, WSJF, MoSCoW, Kano, value vs effort), fitted to capacity, with ranked and not-now lists. Use when choosing what to build next, resolving competing requests, or cutting scope.
---

# Backlog prioritisation

## Methods
| Method | Calculation | Best for |
|---|---|---|
| RICE | (Reach × Impact × Confidence) ÷ Effort | Comparing many ideas with data |
| WSJF | Cost of delay ÷ job duration; cost of delay = business value + time criticality + risk reduction or opportunity enablement | Sequencing when timing matters |
| MoSCoW | Must / Should / Could / Won't this time | Fixing scope for a release with a fixed date |
| Kano | Basic / performance / delighter / indifferent | Understanding what drives satisfaction |
| Value vs effort | 2 × 2 quadrant | Quick triage of a short list |

RICE scales: Reach = users or events per period (sourced); Impact = 3 massive, 2 high, 1 medium, 0.5 low, 0.25 minimal; Confidence = 100% / 80% / 50%; Effort = person-weeks from engineering's range estimate.

## Rules
- Name the method and why it fits; use one method per decision.
- Inputs are sourced or labelled estimates, each with a confidence.
- Mandatory items (legal, security deadlines, contractual commitments) sit outside scoring, with their deadlines.
- Reserve capacity explicitly for technical debt and reliability (see `tech-debt-assessment`) instead of letting it compete invisibly.
- Scores inform; people decide. Record every override with its reason.

## Procedure
1. **Objective and constraints:** strategy or OKRs, capacity, dates.
2. **Candidates:** deduplicated, each with a one-line problem and outcome.
3. **Choose the method.**
4. **Score** with sources and confidence.
5. **Rank,** then place mandatory items and capacity reservations, and fit to capacity (`capacity-planning`).
6. **Review** with stakeholders; record overrides.
7. **Publish** the ranked list and the "not now" list, each with reasons.

## Output
| Rank | Item | Problem / outcome | Inputs (with sources) | Score | Confidence | Decision | Reason |
|---|---|---|---|---|---|---|---|

Then: mandatory items with deadlines, capacity reservations, overrides, and the "not now" list.

## Quality checklist
- [ ] One named method, with its rationale.
- [ ] Every input is sourced or labelled as an estimate.
- [ ] Mandatory work and debt reservations are explicit.
- [ ] Overrides and "not now" items have reasons.
- [ ] The result fits capacity.

## Pitfalls
- False precision from guessed numbers.
- The loudest stakeholder winning without a recorded override.
- Debt and reliability work never making the cut.
