---
name: purple-team-exercise
description: Plan, run, score, and report a purple-team exercise — adversary emulation mapped to MITRE ATT&CK, rules of engagement, per-procedure scoring, and re-test. Use to prove detection and response against a named threat or after detection changes.
---

# Purple-team exercise

## Rules
- A purple-team exercise is "a full knowledge information security assessment where attendees collaborate to attack, detect, and respond" (Purple Team Exercise Framework PTEFv4, github.com/scythe-io/purple-team-exercise-framework, MIT licence, accessed 2026-11-28). This skill follows its planning, intelligence, execution, and lessons-learned phases.
- Authorisation before anything runs: rules of engagement signed by the environment owner and given a go by the orchestrator ([exercise-plan-template.md](exercise-plan-template.md)). A changed scope, procedure, target, or window needs a new approval.
- Benign procedures only: no real malware, exploit code, real credential theft, exfiltration of real data, or destructive or availability-affecting steps. Impact (TA0040) and Defense Impairment (TA0112) techniques are emulated only by benign proxies on disposable hosts (a dummy file encrypted in a test directory, never Data Destruction T1485, Inhibit System Recovery T1490, or Service Stop T1489 on a shared system). Production customer data is never read, copied, or touched.
- Every procedure is read line by line, with its cleanup, before the exercise; prerequisites are staged from approved, hashed copies; nothing is downloaded at run time on a target.
- Expected outcomes are recorded in the table-top before execution; scores compare observed with expected.
- Activity outside the plan is treated as real: stop, preserve evidence (`forensic-evidence-handling`), and hand it to the incident responder (`incident-response`) through the orchestrator.
- Owners fix; this role re-tests. Never change a rule, route, suppression, or response playbook during or after the exercise.

## Tools and procedure sources
| Source | Use | Safety settings (accessed 2026-11-28) |
|---|---|---|
| MITRE ATT&CK v20.1, current since 2026-10-13 (attack.mitre.org/resources/versions) | Technique IDs; Groups, Software, and Campaign pages as intelligence | Validate every ID in the recorded release |
| Atomic Red Team (MIT) | Small benign tests per technique | As in `detection-testing`: owner permission, one GUID at a time, `-ShowDetails` first, `-Cleanup` after |
| Apache Caldera (incubating; repository moved from mitre/caldera to apache/caldera; Apache-2.0; latest release 5.3.0, 2025-04-24) | Chained emulation with agents, abilities, and adversary profiles | Server on an isolated network, never internet-facing, default credentials changed, release 5.1.0 or later for CVE-2025-27364 (README); operations in manual mode — "Manual mode will ask the operator to approve or discard each command"; cleanup never skipped — "Cleanup commands run after an operation, in the reverse order they were created" (caldera.readthedocs.io, Basic Usage) |
| CTID Adversary Emulation Library (Apache-2.0) | Full plans for named actors as technique and sequence input; micro emulation plans for compound behaviours | "only to be used with appropriate prior, explicit authorization"; full plans are "input to an offensive assessment/red team", so use their technique lists, not their payloads; micro plans produce "signals similar to real adversary techniques (but without the harmful effects)" — build from the published source after review or verify the archive hash |

Adopt each tool through `dependency-evaluation` before first use.

## Procedure
1. **Objective and sponsor.** The question the exercise answers (for example "do we detect and respond to the initial-access-to-credential-access chain of actor X on our Windows estate"), the sponsor, and the decision it informs.
2. **Threat intelligence.** Actors relevant to the sector, technology, and incident history; for each, the sources (ATT&CK group or campaign page, CTID plan, ISAC or vendor report) with date and confidence. Label inference as **Assumption**.
3. **Threat model.** Take the Critical and High abuse cases (`threat-modeling`) and the current coverage map (`detection-coverage-mapping`).
4. **Select techniques** into an attack chain: priority from the gap priority table in `detection-coverage-mapping`, the current rating (Tested ratings to confirm, Partial and None to measure), and whether a benign procedure exists. Record exclusions with the reason (unsafe, no benign procedure, out of scope).
5. **Table-top.** Per procedure, the expected control and outcome from each team: prevention, the rule IDs and route expected to alert, hunt queries ready for procedures without a rule (`threat-hunting`), and the response runbook.
6. **Rules of engagement** with the template: environment and owner, targets from the test inventory, procedures with IDs and versions, prohibited actions, window (local and UTC, `operating-principles` §9), operators, blue-team mode, deconfliction contact, stop conditions, evidence location, cleanup. Approval through the orchestrator. Where active testing overlaps, align with `pentest-scoping`.
7. **Pre-flight.** Sources flowing from each target, heartbeat route delivering, clocks synchronised, suppressions touching test entities listed, communication channel live, rollback for every staged change.
8. **Execute** per procedure, following the PTEFv4 exercise flow: present the procedure; record T0, target, and operator; the blue team follows its normal process within a stated time box; record each observation with time; run and verify the cleanup; move to the next. Stop at the first stop condition.
9. **Score** each procedure with the tables below.
10. **Findings** to owners with evidence, priority, and due date; accepted gaps go to `risk-assessment`.
11. **Re-test** each fixed finding with the same procedure ID and version; keep both results.
12. **Report** and run the lessons-learned session (`retrospective`); feed validated tests into `detection-coverage-mapping`.

## Blue-team mode
| Mode | What it measures | Requires |
|---|---|---|
| Open (PTEF full knowledge) | Visibility, alerting, and routing, with defenders watching each step | Everyone in the exercise channel |
| Blind | Response as it would happen: triage, escalation, time to respond | A deconfliction contact on the owning team who knows the plan and can stop escalation; the incident responder pre-briefed |

## Scoring
Record prevention and the highest detection outcome separately for each procedure.

| Outcome | Meaning | PTEFv4 graded level |
|---|---|---|
| Prevented | A control blocked the procedure; record whether the block was logged and alerted | Not graded (separate) |
| Responded | The alert was triaged as a true positive and escalated per the runbook within target (4), or containment or remediation started (5) | 4–5 (Alert Triaged, Full Response) |
| Alerted | The expected rule, or another, fired and reached the owning route within the latency target | 3 (Alert Generated) |
| Detected | The blue team found it in telemetry or a hunt; no automated alert | 2 (Hunt Capable) |
| Missed | Not found within the time box | 0–1 (No Visibility, Telemetry Available) |

Below the expected outcome, record a gap category: Visibility, Detection Logic, Alert Suppression, Process, or Timeliness (PTEFv4), plus Delivery — the alert fired but reached no or the wrong channel — added here so routing owners get their own findings. Measure time to alert (T3−T0), to delivery (T4−T0), and to response (acknowledgement and first response action minus T0) as in `detection-testing`.

## Findings
| Gap category | Owner |
|---|---|
| Visibility | SIEM or log-source owner (`log-source-onboarding`) |
| Detection Logic, Alert Suppression, Delivery | Detection engineer |
| Process, Timeliness of response | Security operations owner; incident responder for playbooks |
| Prevention expected but absent | Control owner |

Each finding: ID `PT-<exercise>-<n>`, procedure, expected and observed outcome, category, evidence with SHA-256, priority (gap priority table in `detection-coverage-mapping`), owner, and due date set by the owner. A finding closes only on a passing re-test.

## Output
| Step | Tactic (ID) | Technique (ID) | Procedure (tool, ID, version) | Target | Expected | Prevented | Detection outcome | PTEF level | Gap category | T3−T0 / T4−T0 | Finding | Re-test |
|---|---|---|---|---|---|---|---|---|---|---|---|---|

Then: objective, actor and intelligence sources, authorisation, counts per outcome and per tactic, the change since the last exercise, findings with owners and due dates, re-test status, stop-condition events, the cleanup record, a Navigator layer (format as in `detection-coverage-mapping`, score = PTEF level, comment = procedure and finding IDs), lessons learned, and open items with options and one **Recommendation**.

## Quality checklist
- [ ] Rules of engagement were approved before execution and every procedure ran inside the window and target list.
- [ ] Every procedure is benign, reviewed with its cleanup, pinned to a version, and mapped to a valid ID in the recorded ATT&CK release.
- [ ] Expected outcomes were recorded before execution; every score cites evidence with UTC times.
- [ ] Every gap has a category, owner, priority, and due date; fixed findings have a re-test result.
- [ ] Cleanup was verified on every target and signed off by the environment owner.
- [ ] The report contains no secrets, customer data, or personal data beyond test identities.

## Pitfalls
- Emulating the actor's tools instead of its behaviours, so the score measures one hash or file name.
- Scoring "Alerted" from the platform console while the alert never reached the on-call channel.
- Letting defenders tune rules mid-exercise and recording only the second run, which hides the original gap.
