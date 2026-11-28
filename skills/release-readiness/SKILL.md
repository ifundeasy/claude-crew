---
name: release-readiness
description: Check whether a specific release is ready to ship, on evidence — a readiness checklist tied to the shipping artifact, owner-marked items, an overall verdict, and a sign-off record. Use before a go/no-go, a production deploy, or a change approval.
---

# Release readiness

## Rules
- No evidence, not ready. A claim ("tested", "rehearsed", "briefed") without a link, output, or record another person can open is NOT READY.
- Evidence belongs to one artifact. Record the version, commit, and digest; evidence from an earlier candidate counts only for items that do not depend on the artifact (for example the support briefing), and says so.
- Only the item's owner may waive it, with reason, risk, and expiry; waivers of must items are confirmed at go/no-go and recorded as accepted risks (`risk-assessment`). The release manager never waives or signs for another role.
- The checklist is evidence, not the decision. The decision is the go/no-go (`release-planning`) or the change approval (`change-management`).
- A sign-off is void when the digest, scope, or window changes.
- Record signers by role; add a name only where the change policy requires a named approver and the orchestrator confirms it. Timestamps in ISO 8601 with offset.

## Checklist
| # | Item | Ready when | Evidence | Owner (role) | Must |
|---|---|---|---|---|---|
| 1 | Tests green | Required suites pass on the release commit and digest; no quarantined test hides a blocker; acceptance verdict PASS (`acceptance-verification`) | CI run link with commit and digest; verdict report | QA lead | Yes |
| 2 | Defects | 0 open blocker or critical on the candidate; known issues listed in the release notes | Tracker query with date | QA lead | Yes |
| 3 | Security sign-off | Scans below the threshold security owns, or exceptions with expiry; security review done for trust-boundary changes | Scan reports, sign-off entry | Security owner | Yes |
| 4 | Migrations | Reviewed; rehearsed on production-like volume with measured duration and locking; old and new versions compatible (`migration-planning`); restore point verified (`backup-restore`) | Review link, rehearsal log with duration | Database owner | Yes, if any |
| 5 | Runbook and rollback | Deploy runbook tested with a last-tested date (`runbook-writing`); rollback to the previous digest executed in pre-production with measured duration; rollback floor stated | Test transcript, duration | Platform owner | Yes |
| 6 | Monitoring and alerts | Health gates and rollback triggers defined with sourced thresholds (`deployment-strategy`); dashboards show the new version; alerts route to on-call | Dashboard and alert links | Service owner | Yes |
| 7 | Capacity | Expected peak load fits measured headroom, quotas, and scaling limits (`system-sizing`; `load-testing` where criteria require it) | Sizing or test result | Service owner | If load changes |
| 8 | Release notes and support | Release notes reviewed (`release-notes`); support briefed on changes, known issues, workarounds, and escalation path | Notes link; briefing date and attendee roles | Support lead | Yes |
| 9 | Stakeholders informed | Announcement sent with the lead time of the change's class | Message link and send time | Release manager (drafts), orchestrator (sends) | Yes |
| 10 | Change approved | Change request approved for this digest and window | Change record | Change authority | Yes |
| 11 | People and window | Owner on call for the window and soak; escalation roles reachable; no freeze or conflicting change | Rota link, change schedule | Release manager | Yes |
| 12 | Dependencies and configuration | Dependent teams and vendors ready; configuration, feature flags, and secrets in place (names only) | Confirmations, configuration diff | Service owner | If any |

Add rows the organisation requires (legal, compliance, licensing, accessibility); never remove a must row without a recorded N/A reason.

## Status values
| Status | Meaning | Must state |
|---|---|---|
| READY | Criterion met on this artifact | Evidence link and date |
| NOT READY | Not met or no evidence | What is missing, who closes it, by when |
| WAIVED | Owner accepts going without it | Owner role, reason, risk, expiry |
| N/A | Does not apply to this release | Reason |

**Overall:** READY when every must item is READY, WAIVED with a confirmed risk acceptance, or N/A with a reason; otherwise NOT READY, with the blocking items listed first.

## Procedure
1. **Identify** the release: version, commit, digest, environments, window, change request ID.
2. **Tailor** the checklist: mark N/A rows with reasons; add required rows.
3. **Collect evidence** read-only: `git log`, `git tag --list`, CI run status for the commit, reports and records; request what you cannot reach from the orchestrator.
4. **Verify** that each piece of evidence matches the digest and environment and is current.
5. **Chase gaps** through the orchestrator: each NOT READY item gets an owner role and a date.
6. **Collect sign-offs** from each owner role once their items are READY.
7. **Summarise** for the go/no-go: overall status, blockers, waivers, and open risks with options and one Recommendation.

## Output
Readiness record: header (version, commit, digest, window, change ID, checked at), the checklist with status and evidence per row, the overall status, then the sign-off record:

| Role | Name (only where required) | Scope signed | Decision (sign or withhold) | Conditions | Timestamp | Evidence |
|---|---|---|---|---|---|---|

## Quality checklist
- [ ] Every row has a status; every READY has evidence another person can open.
- [ ] All evidence names the same digest, or states why it does not depend on it.
- [ ] Rollback was executed, not only written; its duration is measured.
- [ ] Every waiver names its owner, reason, risk, and expiry.
- [ ] Sign-offs carry role, decision, and timestamp, and are newer than the evidence they rely on.

## Pitfalls
- Test evidence from the previous candidate carried over to a rebuilt artifact.
- "Rollback plan: redeploy previous version", never tried.
- Sign-offs collected before the evidence existed.
