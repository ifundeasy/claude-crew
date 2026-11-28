---
name: toil-reduction
description: Find, measure, and reduce toil — manual, repetitive, automatable ops work — measured by task, never by person, with a toil budget, ranked options, safe automation. Use when ops load grows, a runbook is often run by hand, or choosing what to automate.
---

# Toil reduction

## Rules
- Toil is "the kind of work tied to running a production service" that is manual, repetitive, automatable, tactical, without enduring value, and scales "linearly with service size, traffic volume, or user count" (sre.google, "Eliminating Toil", accessed 2026-11-28). Overhead (meetings, planning, administration) is not toil, and "Grungy work can sometimes have long-term value, and in that case, it's not toil, either" (same chapter).
- Measure before automating, in a unit that is "objective, consistent, and well understood" (sre.google workbook, "Eliminating Toil", accessed 2026-11-28). Effort in hours or person-days; money only when rates are supplied and allowed.
- Measure by task and team, never by individual; toil data is not performance data.
- The toil budget is the team owner's decision. Google SRE's "advertised goal of keeping operational work (i.e., toil) below 50% of each SRE's time" ("Eliminating Toil") is guidance, not a standard.
- Eliminate before automating: "The optimal strategy for handling toil is to eliminate it at the source", and "rejecting a toil-intensive task should be the first option you consider" (workbook).
- Automation is a production change. It defaults to dry-run, "Every action should be assessed for its safety before execution", and "Automation should default to human operators if it runs into an unsafe condition" (workbook). First runs against shared or production systems are executed by the owner through the orchestrator.
- Automation references secrets by secret-store name only (`secrets-management`).

## Trait test
| Trait | Question | Yes example |
|---|---|---|
| Manual | Does a person run it, even if they only start a script? | Running a cleanup script by hand |
| Repetitive | Is it done over and over, not a novel problem? | Weekly certificate renewals |
| Automatable | Could a machine do it as well, or could design remove the need? | Copying values between two systems |
| Tactical | Is it interrupt-driven and reactive? | Restarting a stuck consumer after a page |
| No enduring value | Is the service in the same state afterwards? | Clearing a full temp directory |
| Grows with the service | Does it scale with hosts, customers, or traffic? | Per-customer onboarding steps |

Count an item as toil when it meets most traits; record which.

## Sources and measures
| Source | What to extract |
|---|---|
| Tickets and requests | Category, count per period, hands-on time, requester team |
| Pages and alerts | Pages that ended in a manual fix; noisy alerts go to `alerting-design` |
| Runbook executions | Runs per period, duration, failures, steps done by hand |
| Change and deploy records | Manual steps per change |
| Time sampling | A short, recurring team survey or interrupt log over at least one full on-call rotation (guidance) |

Per item: frequency per period, hands-on minutes per occurrence (median and p90), total hours per period, out-of-hours share, growth driver, manual error rate, and the risk of a manual mistake. Toil share = toil hours ÷ the team's available hours from `capacity-planning`.

## Options
| Option | Use when | Example |
|---|---|---|
| Eliminate at the source | A design or product change removes the need | Fix the cause of a recurring alert; make the operation unnecessary |
| Reject | Not doing it costs less than doing it | Skip work that "does not consume or exceed the service's error budget" (workbook) |
| Self-service | Other teams request it | A tool or form that "gracefully degrade[s] to a ticket for specialized requests or if a failure occurs" (workbook) |
| Human-backed interface | Full automation is not yet safe | A request interface with a person behind it, automated step by step |
| Automate | Stable, well-understood procedure with a runbook | Runbook steps turned into an idempotent job |
| Accept | Rare, cheap, or riskier to automate than to do | Keep the runbook; re-check next review |

## Prioritise
- Time saved per period = frequency × hands-on time, projected with the growth driver.
- Effort = build plus maintenance in person-days; payback = effort ÷ time saved per period. The time saved should "(at minimum) be proportional to the time invested in first developing and then maintaining an automated solution", though indirect benefits can justify more (workbook).
- Weigh risk both ways: manual error rate and out-of-hours load against the automation's blast radius.
- Start small: "Automate a few high-priority items first" (workbook).

## Safe automation
| Control | Requirement |
|---|---|
| Dry-run | Default mode prints the planned actions; applying needs an explicit flag |
| Input validation | Reject malformed or out-of-range input, including input from upstream systems |
| Preconditions | Check target state and health before each action; stop if unhealthy |
| Limits | Maximum targets per run, rate limit, timeouts; stop at the first unexpected error |
| Idempotence | A re-run converges without duplicate effects |
| Rollback | A tested reverse action or restore path, stated before the first run |
| Audit | Log what, when, target, and result; no secrets or personal data |
| Human fallback | Unsafe or unknown state opens a ticket or pages instead of proceeding |
| Tests | Unit tests with fakes (`automated-testing`), a dry-run on non-production, a staged rollout |
| Ownership | An owner, alerts on failure (`alerting-design`), and a runbook for when it breaks (`runbook-writing`) |

The workbook also recommends "establishing an error budget for antitoil automation".

## Procedure
1. **Scope:** team or service, period, sources, and the toil budget from the owner.
2. **Collect** evidence read-only from tickets, pages, runbooks, and change records the orchestrator provides.
3. **Classify** candidates with the trait test.
4. **Measure** each item and the toil share against the budget.
5. **Options and priority** per item, with one **Recommendation** each; the owner decides.
6. **Build** approved automation in the working tree with its tests written alongside and run once at the end (`implementation-workflow`) with every safe-automation control; capture dry-run output.
7. **Hand over** the first production run, rollout, verification, and rollback to the owner through the orchestrator.
8. **Track** hours per item and toil share against the baseline on a fixed cadence; report trends with `dashboard-design`.

## Output
| ID | Task | Traits met | Frequency / period | Hands-on time (median, p90) | Hours / period | Growth driver | Option | Effort (person-days) | Payback | Risk | Status | Hours after (date) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|

Then toil share against the budget, the prioritised plan, and open items with options and one **Recommendation**.

## Quality checklist
- [ ] Every item has measured frequency and hands-on time with its source and period.
- [ ] Data is by task and team; no individual's time or performance appears.
- [ ] Elimination and rejection were considered before automation.
- [ ] Priority shows time saved, effort, payback, and risk.
- [ ] Automation defaults to dry-run and has validation, limits, idempotence, audit, human fallback, and a tested rollback.
- [ ] Reduction is measured against the baseline, not estimated.

## Pitfalls
- Automating a broken process, so the same mistake now happens faster and at scale.
- Counting a script that a person still starts and watches as eliminated toil.
- Automation with no owner or failure alert, which becomes the next silent toil source.
