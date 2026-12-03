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

## Import from a reference product
When customers move to our product from the product it reaches parity with, the import is a first-class product feature, not a one-off script, and not a shared database or a strangler topology over the reference.

| Property | Rule |
|---|---|
| Repeatable | Re-running converges to the same result; a crash resumes from the last checkpoint; unchanged source items write nothing |
| Dry run | Reports counts per entity, conflicts, unmapped items, and warnings; writes nothing |
| Non-destructive | Reads the source only through its documented export or API, under the customer's own authority and the vendor's terms; never writes to the source; never overwrites target data it did not create |
| One ID map | One map from (source system, entity, source ID) to target ID, minted once; a checksum of each item's canonical form detects change; a change after finalise is a conflict for a person, not an overwrite |
| Original schema | Source data maps into our schema (`api-contract-design`); source data with no home goes to one generic archive store, never a typed copy of the source schema |
| Untrusted input | Source files and exports are parsed as hostile input in an isolated, time- and memory-capped process without secrets (`secure-coding`) |
| Final delta pass | Before cutover, re-read the source and apply what changed since the first pass; the rule for an item changed on both sides is decided per field and recorded; keep the first-pass export until the verify gate passes |
| Verify gate | Fails on any inconsistency: counts per entity, checksums, sampled field comparison, referential integrity, and every source item either imported, archived, or listed as skipped with a reason (`data-reconciliation`) |

Reading a non-public data format of the reference for the import needs a read exception (`clean-room-protocol`). Personal data in the import (processing role, data processing agreement, cross-border transfer) goes through `regulatory-mapping` and `contract-review` before the first customer import.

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
- [ ] An import from a reference product is repeatable, has a dry run, one ID map, a final delta pass, and a verify gate, and never writes to the source.

## Pitfalls
- Renaming in a single step.
- A backfill that locks tables or saturates production.
- Cleanup on the same day as cutover.
- An import written as a one-off script that cannot be re-run after a crash or a late change in the source.
