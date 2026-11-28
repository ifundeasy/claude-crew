---
name: process-mapping
description: Map a business process as-is and to-be — SIPOC scope, swimlane Mermaid flowcharts, a measured step table, pain points by root cause, a before-and-after comparison. Use when a process is slow, error-prone, manual, or disputed, or before automating it.
---

# Process mapping

## Rules
- Map the process as people actually perform it, from walkthroughs, observation, and system data — not as the procedure document says. Record where the two differ.
- One level of detail per diagram: level 1 end to end in 5–15 steps; drill into a sub-process in a separate diagram.
- Name steps verb + object ("Match invoice to purchase order"); one role per step; name the system used.
- Measure from data where it exists (timestamps, tickets, logs). Otherwise use timed samples or estimates labelled as such, with the sample size.
- Simplify before automating; never automate a step that should be removed.
- Keep controls (approvals, segregation of duties, audit trail) unless their owner approves removing them.
- This skill maps work across roles and systems; one user's journey through a product belongs to `user-flow-design`.

## BPMN-lite in Mermaid
| BPMN element | Mermaid | Example |
|---|---|---|
| Start or end event | `([…])` | `s([Invoice received])` |
| Task | `[…]` | `t1[Match invoice to PO]` |
| Exclusive gateway | `{…?}` with labelled edges | `g1{Matches PO?}` |
| Sub-process | `[[…]]` | `sp[[Resolve mismatch]]` |
| System or data store | `[(…)]` | `erp[(ERP)]` |
| Lane (role) | `subgraph` per role | `subgraph Procurement` |
| Wait or timer | Task labelled `Wait: …` | `w1[Wait: supplier quote]` |

Plain Mermaid only: no `style`, `classDef`, colours, or HTML in labels. Declare each node inside its lane; draw cross-lane edges after the lanes. Use a BPMN 2.0 tool only when the user explicitly asks for full notation (BPMN is maintained by OMG and published as ISO/IEC 19510:2013); otherwise the map stays in Mermaid.

```mermaid
flowchart LR
  subgraph Requester
    s([Need identified]) --> r1[Submit purchase request]
    r2[Revise request]
  end
  subgraph Manager
    m1{Within budget?}
  end
  subgraph Procurement
    p1[Request quotes] --> p2[Raise purchase order]
    p2 --> e([PO sent to supplier])
  end
  r1 --> m1
  m1 -->|yes| p1
  m1 -->|no| r2
  r2 --> r1
```

## Measures
| Measure | Definition |
|---|---|
| Volume | Cases per period, from data |
| Processing time | Hands-on time per case per step |
| Wait time | Elapsed time a case waits before the step starts |
| Lead time | End-to-end elapsed time per case; report median and 90th percentile |
| Process cycle efficiency | Value-adding time ÷ lead time |
| Rework or error rate | Share of cases returned or corrected at a step |
| First-pass yield | Share of cases completed with no rework |
| Effort | Volume × processing time, in person-days or FTE (hours ÷ the organisation's productive hours per FTE per period) |

## Procedure
1. **Scope with SIPOC:** suppliers, inputs, 5–7 high-level process steps, outputs, customers; trigger and end; process owner; in and out of scope.
2. **Evidence.** Procedure documents, system data, walkthroughs with the people who do the work, observation.
3. **As-is diagram** at level 1; drill down where the pain sits.
4. **Step table** with measures and their sources.
5. **Pain points.** Classify each step as value-adding, business-required (regulation, control), or non-value-adding; tag waste (defects, overproduction, waiting, unused skills, transport, inventory, motion, extra processing); find the root cause (five whys); quantify the cost in effort, delay, errors, or risk.
6. **Validate** the as-is with the performers and the process owner.
7. **To-be.** Per step: eliminate, simplify, combine, reorder, automate, or add a control; record the requirement each change creates (`requirements-elicitation`) and the transition needed.
8. **Compare** as-is and to-be; benefits feed `business-case`, capability shortfalls feed `gap-analysis`.

## Output
1. SIPOC table.
2. As-is and to-be diagrams.
3. Step table:

   | # | Step | Role | System | Volume / period | Processing time | Wait time | Rework % | Value class | Pain point | Source |
   |---|---|---|---|---|---|---|---|---|---|---|

4. Pain points: # | step | waste | root cause | quantified impact | proposed change.
5. Before and after: steps, hand-offs, decisions, median and 90th-percentile lead time, effort (person-days or FTE per period), rework rate.

## Quality checklist
- [ ] The as-is reflects observed practice and was validated by performers and the owner.
- [ ] Every step has one role and a system; every decision shows all its branches, including exceptions.
- [ ] Every measure cites its source or is labelled an estimate with its sample size.
- [ ] Pain points are quantified and have root causes.
- [ ] Controls removed in the to-be have the control owner's approval.
- [ ] The before and after comparison uses the same measures.

## Pitfalls
- Mapping the documented process instead of the real one.
- Drawing only the happy path; exceptions are where the time goes.
- Automating waste instead of removing it.
