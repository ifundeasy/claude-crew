---
name: resilience-testing
description: Plan, run, and report resilience experiments and game days — ranked failure modes, SLI steady-state hypotheses, authorised faults with small blast radius and abort conditions. Use to prove failure tolerance, after an incident, or for DR drills.
---

# Resilience testing

## Rules
- Authorised runs only. Before the first injection the orchestrator approves in writing: environment, window (stored in UTC; shown to approvers as local time with its UTC offset and the UTC value beside it, `operating-principles` §9), targets, fault type and magnitude, blast-radius limit, abort conditions, rollback, observers, and announcements ([experiment-template.md](experiment-template.md)). Production needs the owner's written authorisation and a pass of the same experiment in non-production: "faults should be simulated first on a non-production environment before being run in production" (AWS Well-Architected REL12-BP04, accessed 2026-11-28).
- Never run an experiment you expect to fail: "If you know that the workload will fail, do not run the experiment" (same source). Fix the known weakness first.
- Steady state is the system's measurable output — SLIs, throughput, latency percentiles — "rather than internal attributes of the system" (principlesofchaos.org, accessed 2026-11-28).
- Minimise blast radius: one instance, pod, or small traffic share first, then widen only after a pass. It is "the responsibility and obligation of the Chaos Engineer to ensure the fallout from experiments are minimized and contained" (same source).
- Abort conditions are encoded where the tool allows (for example AWS Fault Injection Service stop conditions tied to alarms, up to five per experiment template, REL12-BP04) and a manual stop is ready. Do not start during an incident, a change freeze, or a peak, or when the remaining error budget is below the owner's floor (`slo-definition`).
- Never silence or mute alerts for an experiment; list the alerts expected to fire and tell the on-call, so detection is part of the test.
- Never destroy or corrupt real data. Restore and failover of real data stores run as drills on disposable copies (`backup-restore`); real failovers are runbooks for the owner.
- Restore the known-good state at the end and verify it with the steady-state SLIs. Unexplained impact means abort, roll back, and report at once as a possible incident (`incident-response`, human incident commander).

## Failure modes
| Fault class | Mitigation to verify | Typical injection | Watch for |
|---|---|---|---|
| Dependency errors or unavailability, DNS failure | Timeouts, bounded retries with backoff and jitter, circuit breaker, fallback, graceful degradation (`integration-design`) | Blocked egress, fault-injecting proxy, error responses | Retry storms, thread or pool exhaustion |
| Dependency latency, packet loss | Deadlines, bulkheads, load shedding | Network delay or loss injection | Queue growth, cascading timeouts |
| Resource exhaustion | Limits, autoscaling, backpressure | CPU, memory, disk, file-descriptor, or connection-pool stressors | Out-of-memory kills spreading to neighbours |
| Instance or pod loss | Redundancy, health checks, disruption budgets (`kubernetes-manifests`) | Terminate a share of instances | Slow rescheduling, uneven load |
| Zone loss | Spread across zones, N+1 capacity (`system-sizing`) | Combined faults across one zone | Capacity shortfall in the remaining zones |
| Region loss, disaster recovery | Failover runbook within RTO and RPO | Exercise in an authorised window, often a game day | Hidden single-region dependencies |
| Data-store failover | Replica promotion, client reconnect | Forced failover on a non-production copy | Write loss, stale reads, connection storms |
| Restore | Backups restore within RTO with verified data | Restore drill on a disposable environment (`backup-restore`) | Missing roles, configuration, or secret references |
| Load spike | Autoscaling, rate limits | Spike test (`load-testing`) | Scaling lag past the SLO |
| Bad deploy or configuration | Automated rollback works | Faulty canary (`deployment-strategy`) | Rollback slower than the gate assumes |

Draw failure modes per component from the architecture and dependency map (`resource-dependency-mapping`), postmortems (`postmortem`), and the largest error-budget consumers. Rank coarsely (high, medium, low) by frequency and impact; "Post-incident analyses are a good source of data to understand both frequency and impact of failure modes" (REL12-BP04).

## Hypothesis
"If `<fault>` occurs in `<scope>`, `<service>` will `<mitigation>` so that `<SLI>` stays within `<bound>`; alert `<name>` fires within `<N>` minutes and the service recovers within `<M>` minutes." The REL12-BP04 template reads: "If {{specific fault}} occurs, the {{workload name}} workload will {{describe mitigating controls}} to maintain {{business or technical metric impact}}." Record the steady-state baseline from a reference window before the run.

## Game days
- A game day exercises people and process, not only the system: the real on-call follows the real runbooks and alerts, with a human incident commander practising the role.
- Roles: facilitator, incident commander, responders, scribe, and a safety owner who may abort at any time.
- Inform every stakeholder in advance of date, time, and scenarios, and involve business decision makers. AWS lists as anti-patterns documenting procedures without exercising them, not informing stakeholders, leaving out business stakeholders, not feeding lessons back into recovery processes, and blaming teams (REL12-BP05, accessed 2026-11-28).
- Close with a blameless review (`retrospective`); every finding gets an owner and a date.

## Failure injection versus detection proof
`resilience-testing` proves that the service tolerates and recovers from faults and that its service alerts fire. `detection-testing` proves that security detections fire on attacker procedures. When an experiment touches security telemetry (logging disabled, an agent killed), coordinate through the orchestrator and use that skill's cases and authorisation; never count a resilience run as detection evidence.

## Procedure
1. **Scope and objective:** service, question, decision the result informs.
2. **Failure modes** listed and ranked; pick the experiments.
3. **Steady state:** SLIs and dashboards ready (`slo-definition`, `dashboard-design`); expected alerts and runbooks exist (`alerting-design`, `runbook-writing`).
4. **Specify** each experiment with the template; choose the tool with `dependency-evaluation` (for example AWS Fault Injection Service, Chaos Mesh, LitmusChaos, or Chaos Toolkit, all named in REL12-BP04).
5. **Authorise** through the orchestrator.
6. **Rehearse** locally or in non-production; confirm each abort condition trips.
7. **Pre-flight:** no incident or freeze, budget above the floor, observers present, announcements sent, rollback ready.
8. **Inject** at the smallest scope; observe; abort at the first condition; widen per plan.
9. **Restore** the known-good state; verify steady state; record detection and recovery times.
10. **Report** findings to owners; turn passed experiments into scheduled or pipeline regressions; re-run after fixes.

## Output
| ID | Failure mode | Hypothesis | Authorisation (approver, date, environment, window) | Scope and magnitude | Abort conditions (tripped?) | SLI during / after | Alerts fired, detection time | Recovery time | Verdict | Finding, owner, due |
|---|---|---|---|---|---|---|---|---|---|---|

Verdicts: **Held**, **Not held**, **Aborted** (with the condition), **Not run** (with reason).

## Quality checklist
- [ ] Written authorisation, window, blast-radius limit, abort conditions, rollback, and observers existed before the first injection.
- [ ] The hypothesis names the fault, mitigation, SLI bound, expected alerts, and recovery time.
- [ ] The smallest scope ran first; production ran only after a non-production pass.
- [ ] No alert was silenced; no real data was destroyed; the known-good state was verified.
- [ ] Every finding has an owner and date; passed experiments are scheduled as regressions.

## Pitfalls
- Injecting a fault the team already knows will break the service, which causes an outage and teaches nothing.
- A stop condition on a host metric while the user-facing SLI is what degrades.
- A game day where the authors of the runbook run it, so gaps a stranger would hit stay hidden.
