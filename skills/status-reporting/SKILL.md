---
name: status-reporting
description: Write a concise status report or stakeholder update — RAG with reason, progress against plan, key numbers, risks, decisions needed, and next steps, readable in 30 seconds. Use for weekly or milestone updates, executive summaries, or steering notes.
---

# Status reporting

## Rules
- Incident updates follow `incident-communication`.
- **Lead with the answer:** the overall status and the one thing the reader must know or decide.
- **RAG has fixed meanings:**

  | Status | Meaning |
  |---|---|
  | GREEN | On track to the agreed plan |
  | AMBER | At risk; recovery is within the team's control |
  | RED | Will miss without a decision or help from outside the team |

  Every change of status states its reason.
- Numbers over adjectives. Absolute dates. Planned vs actual vs forecast.
- Bad news early and plainly, with options and one Recommendation.
- A decision request states what, who decides, by when, and the consequence of no decision.
- One page or one screen. Link the detail instead of pasting it.
- Fit the audience: executives get outcome, risk, and decisions; teams get detail.

## Procedure
1. Gather evidence: the plan, tracker state, metrics (`engineering-metrics`), the risk register (`risk-assessment`) or the programme RAID log (`raid-log`).
2. Compute progress per milestone against plan; update the forecast.
3. Set the RAG from the definitions, not from mood.
4. Write with [report-template.md](report-template.md).
5. Self-check with the checklist; cut anything that does not serve the reader.

## Quality checklist
- [ ] Overall status and key message are in the first two lines.
- [ ] RAG matches its definition and any change has a reason.
- [ ] Every number cites its source; every date is absolute.
- [ ] Every risk or issue has options and one Recommendation.
- [ ] Decision requests have a decider and a deadline.

## Pitfalls
- Watermelon status: green outside, red inside.
- Activity lists ("we worked on X") instead of outcomes against plan.
- Burying the decision request at the end.
