---
name: user-flow-design
description: Map user and task flows for a goal — entry points, steps, decisions, error and recovery paths, exits — as Mermaid flowcharts with a step table and required screens. Use when designing or simplifying a feature or journey, or aligning teams on it.
---

# User flow design

## Procedure
1. **Goal and user.** Who, what they want to achieve, the success condition, and their starting context (where they come from, what they already know).
2. **Entry points.** Every way into the flow: navigation, deep link, notification, e-mail, another product, an API-triggered event.
3. **Happy path.** The minimum steps to success; each step is a user action and the system's response.
4. **Decisions.** Branch conditions: permissions, data state, plan or tier, feature flags, device.
5. **Unhappy paths.** Validation errors, system failures, timeouts, empty data, cancellation, back and refresh, session expiry, duplicate submission — each with its recovery.
6. **Exits.** Success, abandonment, and hand-offs (support, e-mail, another channel).
7. **Simplify.** Remove steps, merge decisions, add sensible defaults, use progressive disclosure. Count steps and decisions before and after.
8. **Derive screens and states** for `screen-specification` and `interaction-states`.

## Diagram rules
Plain Mermaid flowchart: no styling, no HTML in labels. Decisions as `{question?}`; conditions on edge labels; start and end as rounded nodes.

```mermaid
flowchart TD
  start([Open invoice]) --> perm{Has edit permission?}
  perm -->|no| ro[Read-only view with request-access action]
  perm -->|yes| edit[Edit invoice]
  edit --> valid{All fields valid?}
  valid -->|no| err[Show field errors and keep input]
  err --> edit
  valid -->|yes| done([Invoice saved and confirmed])
```

## Output
1. The flow diagram.
2. Step table:

   | # | User action | System response | Screen / state | Notes |
   |---|---|---|---|---|

3. Unhappy paths with their recovery.
4. Steps and decisions before vs after simplification.

## Quality checklist
- [ ] Every entry point is listed.
- [ ] Every decision has all its branches.
- [ ] Every error path has a recovery; there are no dead ends.
- [ ] The screens and states needed are listed.

## Pitfalls
- Drawing only the happy path.
- Flows organised around system components instead of user steps.
- Forgetting re-entry: what happens when the user comes back halfway.
