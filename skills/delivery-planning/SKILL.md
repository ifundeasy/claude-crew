---
name: delivery-planning
description: Plan delivery of an initiative — milestones, work packages, range estimates, dependencies, and critical path, sequenced against capacity and risk into a date-range forecast. Use when roadmapping work, estimating a delivery date, or re-planning.
---

# Delivery planning

## Inputs
- Goal, success criteria, and fixed constraints (date, budget, people, compliance).
- Scope list or backlog; known dependencies (teams, vendors, approvals).
- Capacity (`capacity-planning`) and known risks (`risk-assessment`).

Every missing input becomes an explicit assumption in the plan.

## Procedure
1. **Frame the outcome.** One-sentence goal, measurable success criteria, explicit out-of-scope list.
2. **Decompose.** Milestones are demonstrable outcomes ("users can sign a document"), not activities ("backend work"). Split milestones into work packages along the work-item tree in `orchestration` (a program when two or more teams share the milestone, then user stories or epics), each at most 10 person-days for one owner. Stop when a package can be estimated with confidence.
3. **Estimate in ranges.** Optimistic / likely / pessimistic effort in person-days. Expected = (O + 4L + P) / 6. Flag every package with P / O > 3 as an uncertainty to reduce first (`technical-spike`, prototype, expert review).
4. **Include the hidden work.** Integration, testing, code review, documentation, security review, release, and hand-off to operations.
5. **Map dependencies.** Per package: what it needs, from whom, by when. List external dependencies (other teams, vendors, approvals) separately with a named counterpart; they carry the most schedule risk. Track cross-team dependencies on a board with `cross-team-dependencies`.
6. **Find the critical path.** The longest dependency chain by expected duration. Every package on it gets a named owner.
7. **Sequence.** Order by (a) dependency, (b) risk reduction — resolve the riskiest unknowns first, (c) value — ship usable increments early, (d) capacity fit.
8. **Fit to capacity.** Compare demand with net capacity per period. Plan to 70–80% load, not 100%. If demand exceeds capacity, give options — cut scope, move the date, add people (state the ramp-up cost), resequence — and mark one Recommendation.
9. **Add one buffer.** A project buffer at the end of the critical path, typically 15–25% of its expected duration, larger with more external dependencies. Never pad individual tasks silently.
10. **Set checkpoints.** A decision point at each milestone: the sponsor accepts the demo, then continue, re-plan, or stop, with the decider named.
11. **Forecast honestly.** A date range with confidence ("80% confidence by 2026-03-20"), never a single date presented as a commitment.

## Re-planning
When scope, capacity, or a dependency changes: update estimates and the critical path, record the change and its reason in the plan's change log, and restate the forecast. Never overwrite the previous forecast without recording it.

## Output
Use [plan-template.md](plan-template.md).

## Quality checklist
- [ ] Every package has one owner, a range estimate, and its dependencies.
- [ ] The critical path is identified and owned.
- [ ] The forecast is a range with a confidence level; assumptions are listed.
- [ ] External dependencies have a counterpart and a needed-by date.
- [ ] Over-capacity is resolved with options, not hidden.

## Pitfalls
- Planning to 100% utilisation: queues grow and dates slip.
- Single-point estimates treated as commitments.
- Activity milestones that cannot be demonstrated.
- Leaving integration, review, and release out of the estimate.
