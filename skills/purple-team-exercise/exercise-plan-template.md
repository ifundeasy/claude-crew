# Purple-team exercise plan template

Replace every `<…>`. Keep the signed plan with the exercise evidence; a changed scope, procedure, target, or window is a new version with a new approval.

## 1. Objective
| Field | Content |
|---|---|
| Exercise ID | `PTE-<YYYYMMDD>-<n>` |
| Question answered | <one sentence> |
| Decision it informs | <for example detection go-live, investment, next exercise scope> |
| Sponsor | <role> |
| ATT&CK release | <for example v20.1> |

## 2. Threat intelligence
| Actor or campaign | Why relevant | Sources (URL, date, confidence) | Techniques taken |
|---|---|---|---|

## 3. Rules of engagement
| Field | Content |
|---|---|
| Environment and owner | <name; production only with the owner's written authorisation> |
| Targets | <test-inventory IDs: hosts, accounts, cloud resources> |
| Out of scope | <systems, data, and accounts never touched; always production customer data> |
| Procedures allowed | <step IDs with tool, procedure ID, and version> |
| Prohibited actions | Real malware, exploit code, real credential theft, exfiltration of real data, destructive or availability-affecting steps, disabling security tools or logging outside disposable hosts, run-time downloads on targets, internet-facing emulation servers |
| Window | <YYYY-MM-DD HH:MM ±hh:mm (YYYY-MM-DDTHH:MMZ)> to <YYYY-MM-DD HH:MM ±hh:mm (YYYY-MM-DDTHH:MMZ)> |
| Operators | <roles> |
| Blue-team mode | Open or blind |
| Deconfliction contact | <role, channel, and the phrase that confirms an action is part of the exercise> |
| Stop conditions | Unplanned impact on availability or data; action outside the targets; activity or alert not explained by the plan; loss of contact with the deconfliction contact; the owner's request; window end |
| Communication channel | <exercise channel> |
| Evidence location and handling | <path; no secrets, customer data, or personal data beyond test identities> |
| Cleanup and verification | <per step, and the owner's sign-off> |
| Approvals | Environment owner <role, YYYY-MM-DD>; orchestrator go <YYYY-MM-DD> |

## 4. Attack chain and table-top
| Step | Tactic (ID) | Technique (ID) | Procedure (tool, ID, version) | Target | Source (intelligence, abuse case) | Expected prevention | Expected rules and route | Hunt query ready | Response runbook | Cleanup |
|---|---|---|---|---|---|---|---|---|---|---|

Excluded techniques:

| Technique (ID) | Reason (unsafe, no benign procedure, out of scope) |
|---|---|

## 5. Scoring sheet
| Step | T0 (local, UTC) | Prevented | Detection outcome | PTEF level | Alert ID, T3 | Delivery, T4 | Acknowledged, response started | Gap category | Evidence (SHA-256) | Cleanup verified |
|---|---|---|---|---|---|---|---|---|---|---|

## 6. Findings
| ID | Step | Expected / observed | Category | Priority | Owner | Due | Re-test (date, result) |
|---|---|---|---|---|---|---|---|

## 7. Report outline
1. Result in three sentences and the counts per outcome.
2. Objective, actor, and intelligence sources.
3. Authorisation, scope, and any stop-condition events.
4. Results table and per-tactic summary; change since the last exercise.
5. Findings with owners, due dates, and re-test status.
6. Cleanup record and residuals.
7. Lessons learned and the proposed next exercise.
8. Open items with options and one Recommendation.
