---
name: raid-log
description: Keep one register of a programme's risks, assumptions, issues, and dependencies — owner and review date per item, scoring, review cadence, escalation thresholds, closing rules. Use when running a project or programme, or preparing a steering pack.
---

# RAID log

## Rules
- One register per programme. Teams may keep their own logs; programme-level items are promoted into this one with a link back, never copied twice.
- Separate the types: a **risk** may happen, an **issue** is happening now, an **assumption** is taken as true without proof, a **dependency** is something this work needs from outside the team (or another team needs from it).
- Every item has exactly one accountable owner (a role or a named person the orchestrator supplies), a status, and a next-review date. "The team" is not an owner.
- Score risks with `risk-assessment` and its shared scales; never invent a second scale.
- Record decisions taken on an item with `decision-record` and link the ID; the log holds the link, not the argument.
- Never delete an item. Close it with a date, a reason, and the evidence.
- The log reports facts from owners, plans, and tracker exports. An item without an update since its review date is shown as stale, not assumed unchanged.

## Fields
| Field | Applies to | Rule |
|---|---|---|
| ID | All | Type prefix and sequence: `R-001`, `A-001`, `I-001`, `D-001`; never reused |
| Title and statement | All | Risk: *Because of <cause>, <event> may happen, leading to <impact>*. Issue: what is happening and its effect. Assumption: the belief stated as fact. Dependency: the needed item |
| Workstream and milestone | All | Where it lands; flag when on the critical path (`delivery-planning`) |
| Owner | All | One per item |
| Raised by, raised on | All | Role and `YYYY-MM-DD` |
| Status | All | Risk: open, treating, accepted, closed. Issue: open, in progress, resolved, closed. Assumption: unvalidated, validated, invalid. Dependency: per `cross-team-dependencies` |
| L, I, score, rating | Risk | From `risk-assessment` scales; residual score after treatment |
| Trigger | Risk | Observable signal that it is materialising |
| Treatment and due date | Risk | Action with owner and date, not an intention |
| Severity and impact | Issue | Effect on milestone dates, scope, cost, or quality, in numbers |
| Action plan and target date | Issue | Next action, owner, date |
| Impact if wrong; validate by | Assumption | What changes if false; the date and method to validate |
| Provider, consumer, needed-by, committed date | Dependency | Recorded and tracked with `cross-team-dependencies`; the log holds the board ID |
| Links | All | Decision record, related items, tracker keys |
| Last update; next review | All | Absolute dates |
| Closed on, reason, evidence | All | Required to close |

## Procedure
1. **Seed.** Gather candidate items from the plan, the risk register, the dependency board, previous status reports, steering minutes, and tracker blockers. Record each with its source.
2. **Classify and deduplicate.** One item per cause or need. Merge duplicates and keep the oldest ID; record the merge.
3. **Score risks** with `risk-assessment`: L × I, rating, rationale for every 4 or 5, treatment options with one Recommendation for High and Critical.
4. **Assign owners and review dates** from the cadence table. Confirm owners through the orchestrator; until confirmed, mark them `proposed`.
5. **Review** at the cadence below. Per item: update status and score, check the trigger, and apply the conversion rules.
6. **Escalate** items that meet a threshold: state the item, impact in dates or scope, two to four options, one Recommendation, the decider, and the decision deadline. Route it through the programme forum that holds the decision right (`program-governance`).
7. **Close** items under the closing rules and keep them in the log.
8. **Report.** Top items and changes since the last review go into the status pack (`status-reporting`); counts by type and rating as a trend.

## Review cadence
Starting points; the programme's governance may set its own (guidance).

| Item | Review |
|---|---|
| Critical risk (20–25), issue blocking a critical-path milestone | Daily or at each stand-up until it falls below the threshold |
| High risk (10–16), open issue, dependency due within two iterations | Weekly team or programme sync |
| Medium risk (5–9), unvalidated assumption | Each programme review; at least monthly |
| Low risk (1–4) | Monthly |

## Escalation thresholds
Escalate to the next forum when any of these holds:
- A risk is rated Critical, or High with a trigger fired.
- An issue or dependency moves a critical-path milestone, or moves any milestone beyond the tolerance the governance sets.
- Resolution needs a decision, money, or people outside the owner's authority (the RED meaning in `status-reporting`).
- An item misses its target or validate-by date twice, or has had no update for two review cycles.

## Conversion rules
| From | When | Becomes |
|---|---|---|
| Risk | The event happens | Issue; the risk closes with "materialised as I-NNN" |
| Assumption | Validation shows it is false | Risk or issue; the assumption closes as invalid with the link |
| Assumption | Not validated by its date | Risk with the assumption as cause |
| Dependency | Committed date passes the needed-by date | Issue on the consumer side, linked to the board item |

## Closing rules
| Type | Close when | Evidence |
|---|---|---|
| Risk | Exposure window passed; or residual rating Low and accepted; or materialised and converted | Date passed, acceptor and date, or the issue ID |
| Issue | Resolved and the effect is verified | Result, verification, decision record if any |
| Assumption | Validated true or converted | Source of validation, date |
| Dependency | Delivered and accepted by the consumer | Acceptance by the consumer counterpart, date |

## Output
1. Register with the fields above, one sheet or table per type, IDs stable across versions.
2. Summary: counts by type, rating, and status versus the last review; items opened, closed, and converted.
3. Escalations: item, impact, options, Recommendation, decider, deadline.

## Quality checklist
- [ ] Every item has one owner, a status, a last-update date, and a next-review date.
- [ ] Every risk has cause, event, impact, a score on the shared scale, a trigger, and a treatment with a date.
- [ ] Every assumption has an impact-if-wrong and a validate-by date.
- [ ] Dependencies reference their board ID; no second copy of their status.
- [ ] Escalations carry options, one Recommendation, a decider, and a deadline.
- [ ] Closed items keep their date, reason, and evidence; nothing was deleted.

## Pitfalls
- A log that is written once and never reviewed; every item looks current until the milestone slips.
- Issues kept as risks ("may be late") after the date has already moved.
- Assumptions nobody validates, discovered false at integration or release.
