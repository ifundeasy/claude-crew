---
name: access-review
description: Prepare and close a user access review — extract reconciled to HR, reviewer decisions with reasons, orphan, leaver, and segregation-of-duties findings, and an evidence pack; never changes access. Use for recertification, audits, or leaver checks.
---

# Access review

## Rules
- Read-only. Reviewers decide, system owners execute, and this review verifies. Never run a grant, revoke, disable, or role change, not even "obvious" ones.
- The extract is the population. It is complete, dated, taken from the system of record by its owner, with method, record count, and checksum (`source-provenance`). A sample or a screenshot is not a review population.
- No self-review. A person never certifies their own access; privileged access is certified by the system owner or security, not only by the administrators who hold it.
- Every decision has a reviewer, a date, and a reason; "keep" means a current business need. A batch of all-keep decisions completed in minutes is a rubber-stamp signal to report.
- Minimise personal data. Work with account IDs, employee IDs, and roles; keep extracts in the access-controlled location the owner names; reports carry counts and pseudonymous rows, never the full extract.
- Thresholds come from policy or obligation, never invented. Examples, verified 2026-11-28 in the PCI SSC SAQ D for v4.0 (v4.0.1 is a limited revision): Req. 7.2.4 user accounts, including third-party and vendor accounts, reviewed at least once every six months with management acknowledgement; Req. 7.2.5.1 application and system accounts at the frequency set by a targeted risk analysis; Req. 8.2.5 terminated users revoked immediately; Req. 8.2.6 inactive accounts removed or disabled within 90 days. These bind only where PCI DSS applies.
- Control references: ISO/IEC 27001:2022 A.5.18 Access rights, A.8.2 Privileged access rights, A.5.3 Segregation of duties; TSC CC6.2 and CC6.3; NIST CSF 2.0 PR.AA-05 (permissions defined, managed, enforced, and reviewed with least privilege and separation of duties).

## Account classes
| Class | Check |
|---|---|
| Standard user | Matches an active identity; role fits the job; no access left from a previous role |
| Privileged (admin, root, DBA, production write) | Named individual; still needed; time-bound where possible; MFA status as reported by the owner |
| Service and non-human | Named owner role and purpose; no interactive login unless justified; credential age as reported, never the value |
| Shared or generic | Owner, justification, who can use it, how use is attributed; remove where avoidable |
| Third-party and vendor | Contract still active; sponsor role; expiry date set |
| Emergency (break-glass) | Sealed or monitored; every use since the last review explained |

## Finding types
| Finding | Definition | Default proposal |
|---|---|---|
| Orphan | No matching identity in the HR or identity source | Revoke after owner confirmation |
| Terminated | Identity has left, account still enabled | Revoke at once; report the delay |
| Mover | Access from a previous role remains | Modify to the current role |
| Dormant | No login for longer than the policy threshold | Disable, or keep with a reason |
| Excess privilege | Entitlements beyond the role baseline | Modify |
| SoD conflict | One identity holds a combination the rule set forbids | Remove one side, or record a mitigating control and an exception |
| Unowned service or shared account | No accountable owner role | Assign an owner or disable |

## Procedure
1. **Scope and rules.** Systems, account classes, review period, deadline, reviewers per system, the SoD rule matrix (for example: create vendor and approve payment; merge code and approve the same production change), the dormancy threshold, and the obligation that sets the cadence. Ask for any rule that is missing.
2. **Extract** per system: account ID, identity link, account class, roles and entitlements, status, created date, last login, owner. Request it from the system owner through the orchestrator; record method, timestamp (UTC), row count, and SHA-256.
3. **Reconcile** with the HR or identity source as of the same date: active, leaver, mover. Classify orphan, terminated, mover, and dormant accounts; match service accounts to the owner list.
4. **Check SoD** on each identity's combined entitlements across systems against the rule matrix.
5. **Assign reviewers.** The manager confirms the need; the system owner confirms that the entitlement fits the role; name a backup reviewer for each.
6. **Collect decisions** with reviewer role, date, and reason. Chase overdue items; flag rubber-stamp signals.
7. **Change list.** Every revoke and modify, with system, account ID, change, reason, owner role, ticket, and due date (terminated accounts immediately, per policy). Owners execute.
8. **Verify** with a re-extract after the due date; mark each change done or open. Items still open become exceptions with `decision-record` and risks with `risk-assessment`.
9. **Close** with the evidence pack and management sign-off.

## Output
Summary (counts only):

| System | Accounts in scope | Reviewed | Keep | Revoke | Modify | Orphan | Terminated | Dormant | SoD conflicts | Changes verified | Open |
|---|---|---|---|---|---|---|---|---|---|---|---|

Change list:

| # | System | Account ID | Class | Finding | Change | Reason | Reviewer (role, date) | Owner role | Ticket | Due | Verified (date, re-extract) |
|---|---|---|---|---|---|---|---|---|---|---|---|

Evidence pack: scope and rules with sources; extracts with timestamp, row count, and SHA-256; reconciliation result; decisions; SoD results; change tickets; verification re-extract; exceptions; sign-off by role and date.

## Quality checklist
- [ ] Every system in scope has a complete extract with timestamp, row count, and checksum, reconciled to the identity source.
- [ ] Privileged, service, shared, third-party, and emergency accounts are reviewed, not only standard users.
- [ ] No reviewer certified their own access; every decision has a reason, reviewer role, and date.
- [ ] Every revoke and modify was verified by re-extract, or is an open exception with an owner and expiry.
- [ ] The report holds counts and pseudonymous rows, not the full extract or names.
- [ ] No access was changed by this review.

## Pitfalls
- Reviewing only the identity provider while local application accounts and database users go unreviewed.
- Closing the review when decisions are in, before any revocation is verified.
- Letting the administrators who hold privileged access certify it for themselves.
