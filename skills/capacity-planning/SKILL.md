---
name: capacity-planning
description: Calculate a team's net capacity in person-days (allocation, holidays, leave, duties, focus factor) and compare it with planned demand. Use to check whether a plan fits, plan a sprint or quarter, or spot double allocation.
---

# Capacity planning

## Inputs
- Roster: person, allocation % to this work, start and end dates.
- Calendar: working days; public holidays per person's location; planned leave.
- Fixed duties: on-call, support rotation, interviewing, mentoring, onboarding.
- Demand in person-days per period (from `delivery-planning`).

Cite the source of every input (file path, calendar, export).

## Procedure
1. **Working days** per person = calendar working days in the period − public holidays − planned leave, bounded by the person's start and end dates.
2. **Gross capacity** = working days × allocation %.
3. **Fixed duties.** Subtract explicitly: on-call weeks, support rotation, interview load. A mentor of a new joiner gives about 50% for the first two weeks unless the team has measured otherwise.
4. **Ramp-up.** New joiners count at 25% / 50% / 75% in months one to three unless the team has data.
5. **Net capacity** = (gross − fixed duties) × focus factor. Default focus factor 0.7 for meetings, reviews, and context switching. Prefer the team's measured value and state which one you used.
6. **Load** per period = demand / net capacity.

   | Load | RAG |
   |---|---|
   | ≤ 85% | GREEN |
   | 86–100% | AMBER |
   | > 100% | RED |

7. **Double allocation.** Check whether anyone's allocations across plans exceed 100%.
8. For AMBER or RED: options (reduce scope, move date, add people, resequence) with one Recommendation.
9. Sprint or iteration plans continue with `iteration-planning`.

## Output
1. Per-person table: working days, allocation, gross, fixed duties, focus factor, net.
2. Per-period table: demand, net capacity, load, RAG.
3. Assumptions: focus factor, ramp-up curve, holiday and leave sources.

## Quality checklist
- [ ] Holidays and leave are sourced per location.
- [ ] Focus factor is stated as measured or default.
- [ ] Load is computed per period, not only in total.
- [ ] Double allocation is checked.
- [ ] No comparison of individual productivity.

## Pitfalls
- Counting people as 100% available.
- Ignoring that one person sits in several plans.
- Using story points as capacity across teams — points are not comparable between teams.
