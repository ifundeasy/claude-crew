---
name: postmortem
description: Write a blameless postmortem after a security or operational incident — timeline, quantified impact, contributing factors, owned and dated actions tracked to closure. Use after an incident that meets the agreed triggers, or a selected near miss.
---

# Postmortem

## Rules
- Blameless: a postmortem "must focus on identifying the contributing causes of the incident without indicting any individual or team" (sre.google, "Postmortem Culture: Learning from Failure", accessed 2026-11-28). People appear as roles; no evaluation of individuals, in the document or in memory.
- `retrospective` rules apply: facts before opinions, previous actions reviewed first (from earlier postmortems on the same system or technique), every action owned, dated, and measurable. One deviation: no cap of three actions — every contributing factor gets an action or an accepted risk, prioritised.
- Triggers are agreed before incidents. Google SRE lists user-visible downtime or degradation beyond a threshold, data loss of any kind, on-call intervention such as a rollback or rerouting, resolution time above a threshold, and a monitoring failure (same source). Policy adds the security triggers, for example every declared security incident at or above a severity, every notifiable incident, and every exposed credential.
- Several factors, not one root cause: ask "why" until each problem reaches a factor the organisation can change.
- Impact in numbers with sources: duration (start and end, each as local time with its UTC offset and the UTC value beside it, `operating-principles` §9), affected users, customers, and records as counts, data categories, services, error budget used, and response effort in person-days. Money only when rates are supplied and allowed.
- Share lessons as soon as they are identified, not only at the end (NIST SP 800-61 Rev. 3, section 2.1, csrc.nist.gov, accessed 2026-11-28).
- "An unreviewed postmortem might as well never have existed" (sre.google, same chapter): review before publication.
- Security records hold sensitive detail (NIST SP 800-61 Rev. 3, RS.AN-06). Keep a restricted full version and a sanitised one without indicators, still-open weaknesses, personal data, or secret values; legal reviews before wide distribution when notification or litigation is involved.

## Contributing factors
| Area | Question | Typical factors |
|---|---|---|
| Prevention | Why was the attack or failure possible? | Missing control, misconfiguration, unpatched vulnerability, excessive privilege, long-lived credential |
| Detection | Why was it not detected sooner (first signal to detection, `incident-timeline`)? | No rule, rule untested or suppressed, missing log source, alert misrouted or unacknowledged |
| Response | What slowed scoping, decisions, or containment? | Missing access or runbook, unclear roles, evidence lost, approvals slow |
| Recovery | What slowed restoration? | Unproven backups, no clean images, unknown dependencies |
| Context | What made the right action hard at the time? | Workload, handover, alert fatigue, tooling, ambiguous policy |

## Action routing
Service alert gaps (noisy or missing pages) go to `alerting-design`; reliability targets and error budget policy to `slo-definition`, which also defines how error budget used is computed.
| Action type | Goes to |
|---|---|
| Detection gap | `detection-rule-authoring` with the masked true-positive sample and ATT&CK IDs |
| Visibility gap | Telemetry table of `detection-coverage-mapping` |
| Alert delivery or ownership | `alert-routing` |
| Runbook or playbook | `runbook-writing` |
| Design or architecture weakness | `security-architecture-review` |
| Secrets hygiene | `secrets-management` |
| Hunt hypothesis for related activity | `threat-hunting` backlog |
| Accepted gap | `risk-assessment`, with acceptor and expiry |

## Procedure
1. **Frame:** incident ID, severity, scope, author role, reviewers, and the due date from policy.
2. **Previous actions:** status of actions from earlier postmortems on the same system or technique.
3. **Timeline summary:** key timestamps and 10–20 key events from the published `incident-timeline` version, linked.
4. **Impact,** quantified with sources.
5. **Contributing factors** per area, with evidence.
6. **What worked, what did not, where luck helped.**
7. **Actions:** per factor, options, then one chosen action with owner role, due date, success signal, priority, and tracker link; route with the table.
8. **Review** with the participants (`retrospective` facilitation), then the incident commander signs off.
9. **Publish** the restricted and sanitised versions to the locations the orchestrator names.
10. **Track** actions on a fixed cadence until each success signal is observed; escalate overdue actions; reopen the postmortem on recurrence.

## Output
A postmortem from [postmortem-template.md](postmortem-template.md); its core is the actions table:

| ID | Action | Factor | Owner role | Due | Success signal | Priority | Tracker | Status |
|---|---|---|---|---|---|---|---|---|

## Quality checklist
- [ ] Triggers met are named; previous actions were reviewed first.
- [ ] Timeline summary matches a published `incident-timeline` version.
- [ ] Impact is in counts, durations, and person-days with sources.
- [ ] Every contributing factor has an action or an accepted risk; every action has an owner, due date, and success signal.
- [ ] Blameless language throughout; people as roles.
- [ ] Reviewed and signed off; the sanitised version has no indicators, open weaknesses, personal data, or secrets.

## Pitfalls
- "Human error" as the conclusion, which ends the analysis where it should begin.
- Actions such as "be more careful" or "improve monitoring" with no owner, date, or signal.
- A postmortem nobody tracks, so the same factor causes the next incident.
