---
name: risk-assessment
description: Identify, score, and treat risks — cause-event-impact statements, likelihood × impact scores, treatments, owners, triggers, a risk register. Use for any plan, change, vendor, or decision with risks to make explicit, or when asked what could go wrong.
---

# Risk assessment

## Procedure
1. **Context.** What is assessed, its objective, the time horizon, and the risk appetite if stated.
2. **Identify.** Per category, ask: what event would stop the objective being met? Write each risk as *Because of <cause>, <event> may happen, leading to <impact>.* Keep risks (may happen), issues (already happening), and assumptions (taken as true) in separate lists. For a programme, keep risks, assumptions, issues, and dependencies in one register with `raid-log`.
3. **Score inherent risk.** Likelihood 1–5 and impact 1–5 using [scales.md](scales.md); score = L × I. Give a one-line rationale for every 4 or 5.
4. **Treat.** For every High or Critical risk, and any risk with impact 5, list options — avoid, reduce, transfer, accept — each with action, cost or effort, and residual score. Mark one Recommendation.
5. **Own.** One owner per risk, a review date, and an early-warning trigger: an observable signal that the risk is materialising.
6. **Record accepted risks** with who accepted them and when. Never drop a risk silently.
7. **Review.** On each review: re-score, close risks that passed, convert materialised risks into issues with an action plan.

## Output
Risk register:

| ID | Risk (cause → event → impact) | Category | L | I | Score | Recommended treatment | Residual | Owner | Trigger | Review date |
|---|---|---|---|---|---|---|---|---|---|---|

Then a summary of the top five risks with their options and Recommendation, followed by the issues and assumptions lists.

## Quality checklist
- [ ] Every risk states cause, event, and impact.
- [ ] Scores use the shared scale; every 4 or 5 has a rationale.
- [ ] Every High or Critical risk has options and one Recommendation.
- [ ] Every risk has an owner, a trigger, and a review date.
- [ ] Accepted risks name the acceptor and the date.

## Pitfalls
- Generic risks without a cause ("schedule may slip").
- Scoring everything 3 × 3 to avoid a judgement.
- Treatments that are intentions ("monitor closely") instead of actions with an owner and a date.
- Counting a control as effective without evidence that it works.
