---
name: raci-matrix
description: Assign clear ownership of work items, decisions, or processes with a RACI matrix — one Accountable per item, gaps and overload flagged, escalation paths. Use when ownership is unclear, a plan needs owners, a process spans teams, or for a handover.
---

# RACI matrix

## Definitions
| Letter | Meaning | Rule |
|---|---|---|
| R — Responsible | Does the work | At least one per item |
| A — Accountable | Owns the outcome; signs off; one throat to choke | Exactly one person per item, never a team |
| C — Consulted | Input required before completion (two-way) | Only where the input changes the result |
| I — Informed | Told after the fact (one-way) | Only those who need to act on it |

## Procedure
1. **List items** — deliverables, decisions, recurring activities — at a granularity where one person can be accountable.
2. **List people or roles** involved.
3. **Assign** per item: exactly one A; at least one R (A may also be R); C and I only where the rule above holds.
4. **Validate.**
   - No item without an A; no item with two As.
   - Overload: a person who is A on more items than they can review — flag with a count.
   - Slow decisions: items with more than three Cs — flag them.
   - Orphans: recurring activities (renewals, certificate expiries, monthly reports) with no R.
5. **Escalation.** Per item: who decides when R and C disagree, and the time limit before escalating.
6. **Confirm.** Assignments are `proposed` until each named person confirms (the orchestrator obtains confirmation). Record the confirmation date.

## Output
1. Matrix — rows are items, columns are people or roles, cells are R, A, C, I.
2. Findings — gaps, overload, slow decisions, orphans — each with options and one Recommendation.
3. Escalation table: item | escalate to | after.

## Quality checklist
- [ ] Exactly one A per item, and it is a person.
- [ ] Every recurring activity has an R.
- [ ] Overload and gaps are listed with counts.
- [ ] Status shows proposed or confirmed per assignment.

## Pitfalls
- A team or committee as A.
- C on everything, which turns every decision into a meeting.
- A matrix nobody confirmed.
