---
name: iteration-planning
description: Plan and close a sprint or iteration — one goal, net capacity, a buffer for unplanned work, ready criteria, commitment versus forecast, carry-over causes. Use before sprint planning, when work keeps carrying over, or to prepare an iteration review.
---

# Iteration planning

## Rules
- One goal per iteration, stated as an outcome. Items serve the goal or are listed separately as other work.
- Capacity in person-days from `capacity-planning`. Story points and velocity are a team's own estimating aid, not comparable across teams and not capacity.
- Keep the commitment separate from the forecast. In Scrum the commitment is the Sprint Goal; the selected items are a forecast. Teams not running Scrum commit to a subset sized well inside capacity and forecast the rest.
- Commit at most 70–80% of plannable capacity (the planning load in `delivery-planning`); forecast items may fill the rest, labelled.
- Report what the tracker export and the team show. A partly done item is not done; there is no partial credit.
- When using Scrum terms, use them as the current Scrum Guide defines them and cite it. Verify live at https://scrumguides.org before quoting; label team practices (ready criteria, story points, velocity) as practices, not Scrum rules.

## Scrum Guide terms
Source: The 2020 Scrum Guide, November 2020 version, https://scrumguides.org/scrum-guide.html (accessed 2026-11-28). Re-verify before citing in a deliverable. The Scrum Guide Expansion Pack (scrumexpansion.org) is a separate optional supplement, not the Scrum Guide.

| Term | What the Scrum Guide says |
|---|---|
| Sprint | Fixed-length event of one month or less |
| Sprint Planning | Addresses why the Sprint is valuable, what can be Done, and how the chosen work gets done; timeboxed to a maximum of eight hours for a one-month Sprint |
| Sprint Goal | The single objective for the Sprint; created during Sprint Planning and finalised before it ends; the commitment of the Sprint Backlog |
| Sprint Backlog | Sprint Goal (why), selected Product Backlog items (what), and an actionable plan (how); a plan by and for the Developers |
| Ready for selection | Items that can be Done within one Sprint are deemed ready for selection; "Definition of Ready" does not appear in the guide |
| Forecast | Confidence in Sprint forecasts grows with knowledge of past performance, upcoming capacity, and the Definition of Done |
| Scope change | If work turns out different, the Developers negotiate the Sprint Backlog scope with the Product Owner without affecting the Sprint Goal |
| Definition of Done | The commitment of the Increment; an item that does not meet it cannot be released or presented at the Sprint Review and returns to the Product Backlog |
| Sprint Review | Inspects the outcome and determines future adaptations; a working session, not only a presentation; maximum four hours for a one-month Sprint |
| Cancellation | Only the Product Owner may cancel a Sprint, when the Sprint Goal becomes obsolete |

## Procedure
1. **Inputs.** Iteration dates; roster and calendar; the ordered backlog; the last three to six iterations' tracker export (planned, done, carried over, added mid-iteration); the dependency board (`cross-team-dependencies`); open RAID items (`raid-log`). Note the export date.
2. **Net capacity** per person and in total with `capacity-planning`. Do not subtract a duty twice: if support rotation is already a fixed duty, the buffer covers only what remains unplanned.
3. **Unplanned-work buffer** = median share of person-days (or items) spent on unplanned work over the last three to six iterations. Without history, state an assumption, label it, and replace it with the measured value after two iterations.
4. **Plannable capacity** = net capacity − buffer.
5. **Goal.** The product owner or product manager proposes the outcome; the team shapes it. One sentence, checkable at the review.
6. **Ready check** per candidate item (team practice):
   - Acceptance criteria written and testable (`acceptance-criteria`).
   - Small enough to finish within the iteration; split anything over about half the iteration's per-person capacity (guidance).
   - Dependencies committed with slack, or decoupled; none `requested` only.
   - Designs, contracts, data, and environments available or scheduled inside the iteration.
   - Estimated by the people who will do the work.
   Items that fail go to refinement, not into the plan.
7. **Select.** Goal items first, then other committed work (fixes, debt, mandatory), up to 70–80% of plannable capacity. Forecast items may fill the rest up to 100%, labelled; they are the first to drop.
8. **Risks and dependencies.** Record new risks in the RAID log; confirm each external need with its provider counterpart before the iteration starts.
9. **During the iteration.** Track daily against the goal, not against hours. Record every item added or removed with date and reason; negotiate scope with the product owner when the goal is at risk.
10. **Review and demo.** Show only work that meets the Definition of Done. Record stakeholder feedback and the backlog changes it causes. State whether the goal was met.
11. **Carry-over analysis** (see Output). Carried-over items are re-estimated and re-ordered in the backlog, never moved automatically into the next iteration.
12. **Feed forward.** Update the buffer and planning accuracy; take the top carry-over causes to the `retrospective`; update flow metrics with `engineering-metrics`.

## Carry-over causes
| Cause | Typical fix to discuss |
|---|---|
| Underestimated | Split smaller; spike first (`technical-spike`) |
| Blocked by a dependency | Earlier commitment or decoupling (`cross-team-dependencies`) |
| Unplanned work displaced it | Raise the buffer to the measured value; protect focus |
| Scope added mid-iteration | Change made through the product owner with an explicit trade |
| Not ready when selected | Tighten the ready check |
| Capacity lower than planned | Update leave and duties earlier (`capacity-planning`) |

## Output
1. **Iteration plan:** dates; goal; capacity table (person, working days, allocation, fixed duties, net); buffer with its source; plannable capacity; committed items (ID, title, estimate in person-days, owner, ready check result); forecast items labelled; dependencies with status; risks with RAID IDs.
2. **Iteration review record:**

   | Measure | Value | Source |
   |---|---|---|
   | Goal met | Yes / partly / no, with the evidence | Review |
   | Committed items done | n of N; person-days done of planned | Tracker export, date |
   | Items added / removed mid-iteration | n / n, with reasons | Tracker history |
   | Unplanned work | Person-days and share of net capacity | Tracker export |
   | Carry-over | Items and person-days, by cause | Analysis |

## Quality checklist
- [ ] One goal, stated as a checkable outcome.
- [ ] Capacity in person-days with the buffer and its source; committed load at or below 80% of plannable capacity.
- [ ] Every committed item passed the ready check; forecast items are labelled.
- [ ] External dependencies are committed or decoupled before the start.
- [ ] Scrum terms match the cited Scrum Guide; team practices are labelled as practices.
- [ ] Carry-over has a cause per item and feeds the retrospective.

## Pitfalls
- Planning to full capacity and calling the result a commitment, then carrying over every iteration.
- Velocity used as a target or compared between teams.
- A ready check used as a gate that stops conversation instead of a short list that prevents waste.
