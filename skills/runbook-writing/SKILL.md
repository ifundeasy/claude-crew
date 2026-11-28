---
name: runbook-writing
description: Write runbooks an on-call engineer can follow under pressure — exact commands with expected output, a check per step, decision points, rollback, and escalation. Use when creating or revising a runbook or SOP, or after an incident exposed a gap.
---

# Runbook writing

## Rules
- One runbook, one task or one alert. Title it with a verb ("Fail over the orders database") or with the exact alert name.
- Every command is exact and copy-pasteable. Placeholders use one visible form (`<CLUSTER_NAME>`) and are defined before first use. No "adjust as needed".
- Mark each step read-only or state-changing. Every state-changing step has a verification and a rollback; prefer a read-only check or a dry-run flag before it.
- Expected output is real output captured from a test run, trimmed, with secrets and personal data removed — never written from memory. Steps not yet run are marked **[UNVERIFIED]** and the runbook is not called tested.
- Never include secret values. Name where the secret lives and the access needed to read it.
- Write for the reader at 03:00: one action per step, short sentences, conditions before instructions, no background beyond the purpose line; link explanations instead.
- Every runbook shows its last-tested date and environment. Re-test after each change to the system and after each incident that used it (operational class in `knowledge-base-governance`).

## Sections
| Section | Contains |
|---|---|
| Purpose | What the runbook achieves, in one sentence; when to use it and when not to |
| Trigger | Alert name and link, symptom, request, or schedule that starts it |
| Impact and risk | User impact while it runs; risk class; expected duration |
| Preconditions | Access and roles, tools and versions, approval or change ticket (`change-management`), maintenance window, backup taken, who to inform before starting |
| Steps | Numbered; each has action, command, expected output, verification, and what to do if verification fails |
| Decision points | Explicit branches: "If <observation>, go to step N; otherwise continue" |
| Rollback | Reverse of each state-changing step with its own verification; the point of no return and what must be true before passing it |
| Final verification | Checks, dashboards, and queries proving the system is in the intended state |
| Escalation | When (time box, failed verification, risk of data loss), to which role or rota, through which channel, with what information |
| Metadata | Owner team, last tested (date, environment, tester role), last reviewed, related runbooks and postmortems |

For an alert runbook, add after Purpose: what the alert means, its likely causes in order of frequency, and the first three read-only checks. For detection rules, take the meaning and false-positive notes from the rule specification (`detection-rule-authoring`); for service alerts, take the meaning and SLO from `alerting-design`.

## Procedure
1. **Collect evidence.** The existing runbook, the system's code and configuration, the alert definition and dashboards, postmortems and tickets where the task was done, and notes from the people who do it (through the orchestrator).
2. **Draft the steps** from evidence in the order an operator works, with [runbook-template.md](runbook-template.md). Mark each command read-only or state-changing.
3. **Add a verification** after every step: the command or check and the exact result that means success.
4. **Add a rollback** for every state-changing step; name the point of no return.
5. **Add escalation** with roles, channel names (never personal phone numbers), and thresholds.
6. **Test.** Ask the orchestrator to run the runbook end to end in a non-production environment — or, where none exists, a read-only pass of the checks in production — and return the transcript. Replace drafted output with captured output; fix every step that failed or needed a question.
7. **Peer run.** Someone other than the author follows it as written; record each point where they had to ask.
8. **Record and place.** Set last-tested date, environment, and owner; place it with `knowledge-base-governance`; link it from its alert or trigger.

## Quality checklist
- [ ] Every command is exact, copy-pasteable, and has expected output from a real run.
- [ ] Every step has a verification; every state-changing step has a rollback.
- [ ] The point of no return and the escalation thresholds are explicit.
- [ ] No secret values; every placeholder is defined before use.
- [ ] Last-tested date, environment, and owner are filled; untested steps are marked.
- [ ] The alert or trigger links to the runbook.

## Pitfalls
- "Restart the service if needed": a step with no command, no check, and no condition.
- Expected output written from memory that no longer matches what the operator sees.
- A rollback never tested, found broken during the incident.
