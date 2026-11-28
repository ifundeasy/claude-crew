---
name: roadmap-planning
description: Build and maintain an outcome-based product or programme roadmap — objectives, problem-framed initiatives, now/next/later horizons with confidence, a change log. Use when setting direction, in a planning cycle, aligning teams, or explaining changes.
---

# Roadmap planning

## Rules
- Outcomes over outputs: every item states the problem and the measure of success.
- Confidence falls with distance: now = committed, next = planned, later = exploratory. Show it.
- Dates only where engineering has committed them through `delivery-planning`; otherwise horizons.
- One source roadmap, several views (executive, team, external) generated from it.
- Log every change with its reason and decider.

## Procedure
1. **Strategy inputs:** vision, objectives or OKRs, constraints, the capacity envelope.
2. **Themes:** three to five, each tied to an objective.
3. **Initiatives per theme:** problem, target outcome and metric (`product-metrics`), evidence, rough size from engineering (T-shirt), dependencies.
4. **Prioritise** initiatives (`backlog-prioritization`).
5. **Place** them in horizons or quarters with confidence; check against the capacity envelope and cross-team dependencies (`cross-team-dependencies`).
6. **Link** "now" items to delivery milestones: the sponsor owns the date, the engineering manager the team forecast.
7. **Views:**

   | View | Shows | Hides |
   |---|---|---|
   | Executive | Themes, outcomes, top risks, decisions needed | Task detail |
   | Team | Initiatives, dependencies, sequencing | Commercial detail |
   | External | Problems being solved, broad timing | Uncommitted dates, internal names |

8. **Cadence:** review monthly or quarterly; record changes.

## Output
| Theme | Initiative | Problem | Outcome metric | Horizon | Confidence | Dependencies | Owner | Status |
|---|---|---|---|---|---|---|---|---|

Then the change log: date | change | reason | decided by.

## Quality checklist
- [ ] Every item has a problem and an outcome metric.
- [ ] Confidence is shown per horizon; dates only where committed.
- [ ] Cross-team dependencies have owners.
- [ ] Changes are logged.

## Pitfalls
- A feature list with dates, presented as a promise.
- Too many themes, so nothing is a priority.
- Never revisiting the roadmap when evidence changes.
