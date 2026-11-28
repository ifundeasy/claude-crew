---
name: migration-planning
description: Plan a schema, data, or system migration that stays reversible until the last step — backfill, parity checks, gated cutover, per-step rollback. Use for live schema changes, moving data or services, major upgrades, or platform replacement.
---

# Migration planning

## Rules
- Every step is independently deployable and reversible, except a final cleanup step that is explicitly marked irreversible and gated by approval.
- Take a backup or snapshot before any destructive or bulk data step, and confirm it restores.
- Never ship a schema change and the code that depends on it in one deploy while old and new code run side by side.
- Measure the current state first: data volume, write rate, consumers.

## Patterns
| Pattern | Use when | Shape |
|---|---|---|
| Expand → migrate → contract | Schema change on a live database | Add new (nullable or defaulted) → write both → backfill → read new → stop writing old → remove old |
| Dual write and compare | Moving data to a new store | Write both; reads stay on old until parity is proven |
| Run alongside (strangler) | Replacing a service or resource, renaming | New runs next to old → route gradually → retire old |
| Big bang with downtime | Small data and an accepted maintenance window | Stop writes → migrate → verify → start; rollback = restore |

## Procedure
1. **Current and target state.** Inventory every reader and writer; record volumes and rates.
2. **Choose the pattern** and justify it; write a `decision-record` if significant.
3. **Step table** (see output).
4. **Backfill design.** Batches, throttling, idempotent re-runs, checkpoints, production load impact, progress metric.
5. **Verification.** Row counts, checksums, sampled comparisons, application-level checks; parity thresholds that define go / no-go.
6. **Cutover.** Window, notifications (who is told before), go / no-go criteria, owner on call. Raise the cutover as a change with `change-management`; readiness evidence with `release-readiness`.
7. **Soak.** A defined period after cutover before cleanup — at least 24 hours or one full business cycle, whichever is longer.
8. **Cleanup.** Irreversible; explicit approval; final backup first.
9. **Data-loss caveats.** Per step: what is lost if rolled back after it (for example writes made only to the new system).
10. **Runbook.** Exact commands or actions per step, with verification and rollback.

## Output
| # | Step | Change | Deploy unit | Verification | Rollback | Reversible | Duration | Owner |
|---|---|---|---|---|---|---|---|---|

Followed by: backfill design, verification thresholds, cutover plan, soak period, cleanup gate, data-loss caveats, runbook.

## Quality checklist
- [ ] Every reader and writer is inventoried.
- [ ] Every step has verification and rollback; only cleanup is irreversible.
- [ ] Backups exist and are restore-tested before destructive steps.
- [ ] Parity thresholds define go / no-go.
- [ ] The soak period precedes cleanup.

## Pitfalls
- Renaming in a single step.
- A backfill that locks tables or saturates production.
- Cleanup on the same day as cutover.
