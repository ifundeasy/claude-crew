---
name: cross-team-dependencies
description: Track and escalate dependencies between teams, vendors, and approvers — needed items, owners, committed dates, a weekly board, and critical-path escalation. Use when work spans teams, a team is blocked, or a milestone depends on unowned work.
---

# Cross-team dependencies

## Rules
- A dependency names a concrete deliverable with an acceptance condition ("orders API v2 in staging with contract tests passing"), not a team or an activity.
- Every dependency has two named counterparts, one on the provider side and one on the consumer side, and the provider's accountable owner (`raci-matrix`).
- A date is committed only when the provider has placed the work in its own plan or backlog and its counterpart confirms. Anything else is `requested`.
- Status comes from the counterparts and tracker exports, with the date of the last confirmation. Never infer delivery from silence.
- The board is the single source for dependency status; the RAID log (`raid-log`) and the plan reference its IDs.
- Prefer removing a dependency (contract-first, stub, reuse, moving the work) over managing it.

## Types
| Type | Examples | Typical lead time driver |
|---|---|---|
| Deliverable | API, library, data feed, schema change | Provider's backlog and iteration cadence |
| Environment or platform | Test environment, cluster, network route, account | Platform team queue, approvals |
| Approval | Security review, legal sign-off, architecture board, change approval | Forum cadence and evidence required |
| Data or access | Data extract, credentials issued, test data | Data owner, access process |
| Skill or people | Specialist review, shared expert | Their allocation across plans (`capacity-planning`) |
| Vendor | Licence, delivery, contract, support case | Contract and procurement terms |

## Procedure
1. **Identify.** Per work package in the plan (`delivery-planning`) ask two questions: what do we need from outside this team, and what does another team need from us. Add needs from architecture and integration designs, tracker links marked "blocked by", and previous blockers. Hold one short session per team pair when the programme starts.
2. **Record** each on the board with the fields in Output. Mark `requested` and send the request through the orchestrator to the provider counterpart.
3. **Set the needed-by date** from the consumer's plan: the latest date that does not move the consumer's milestone. State the reason.
4. **Negotiate.** The provider answers with a committed date from its own plan and capacity, or with a counter-proposal (reduced first slice, interim stub, later date). When the provider's date is later than needed-by, list the options below before anyone escalates. Record who agreed and when.
5. **Compute slack** = needed-by − committed or forecast date, in working days. Negative slack is a slip now, not a risk.
6. **Find the critical-path dependencies.** Mark a dependency `critical path` when its consumer package is on the plan's critical path or its slack is below the programme's buffer for that milestone. Draw the chain when it helps:

   ```mermaid
   flowchart LR
     D1[D-004 Auth token service] --> P3[Checkout API]
     D2[D-007 Staging cluster] --> P3
     P3 --> M2[M2 Checkout in staging]
   ```

7. **Track** weekly in the programme sync: update status, slack, and last confirmation; mark items without confirmation in the last cycle as `stale`. Confirm each delivered item with the consumer before marking it `accepted`.
8. **Escalate** when slack turns negative, when a request has no commitment by its response date, when a critical-path item goes AMBER or RED, or when a provider signals a slip. Bring options, one Recommendation, the decider, and the decision deadline to the forum that holds the decision right (`program-governance`).
9. **Close** on consumer acceptance; record lessons for repeated slips in the `retrospective`.

## Status and health
| Status | Meaning |
|---|---|
| Identified | Need known, not yet requested |
| Requested | Sent to the provider; no commitment yet |
| Committed | In the provider's plan with a confirmed date |
| In progress | Provider work started |
| Delivered | Provider says done |
| Accepted | Consumer confirms it meets the acceptance condition |
| Blocked | Provider cannot proceed; reason stated |
| Cancelled | Need removed; reason and decider stated |

| Health | Condition (thresholds are guidance; set them in governance) |
|---|---|
| GREEN | Committed, slack at least the agreed buffer, confirmed this cycle |
| AMBER | Slack below the buffer, no commitment by the response date, or stale |
| RED | Negative slack, blocked, or a critical-path item without commitment |

## Escalation options
| Option | Trade-off |
|---|---|
| Decouple: contract-first stub, mock, feature flag, interim workaround | Extra work for the consumer; integration risk moves later |
| Resequence the consumer's work | Other packages move earlier; may expose new dependencies |
| Reduce the needed slice | Less value in the milestone; needs the product manager's scope decision |
| Provider reprioritises | Provider's other commitments slip; their owner must name what moves |
| Alternative provider or do it in-house | Cost, skills, ownership after delivery |
| Move the milestone | Date change under change control |

## Output
Dependency board:

| ID | Needed item and acceptance | Type | Consumer (team, counterpart) | Provider (team, counterpart) | Needed by | Committed / forecast | Slack (working days) | Critical path | Status | Health | Last confirmed | Links |
|---|---|---|---|---|---|---|---|---|---|---|---|---|

Views from the same board: by provider team (their load from others), by needed-by date (next 30 days), critical path only, and a team-by-team count matrix for the steering pack.

## Quality checklist
- [ ] Every item names a deliverable with an acceptance condition and both counterparts.
- [ ] Committed dates are confirmed by the provider; unconfirmed ones show `requested`.
- [ ] Slack is computed in working days and critical-path items are marked.
- [ ] Every item shows its last confirmation date; stale items are flagged.
- [ ] Every escalation has options, one Recommendation, a decider, and a deadline.

## Pitfalls
- Recording "depends on the platform team" with no deliverable, date, or counterpart.
- Treating the consumer's needed-by date as the provider's commitment.
- Discovering the dependency at integration, when slack is already negative.
