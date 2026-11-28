---
name: slo-definition
description: Define SLIs and SLOs from user journeys — good-over-valid event SLIs, targets from user needs and history, windows, and an error budget policy. Use when a service lacks reliability targets, before alerts rely on them, or when an SLO is disputed.
---

# SLO definition

## Rules
- Measure what users of a journey experience, not host internals. CPU, memory, and "instance up" are causes for dashboards, never SLIs.
- SLI = good events ÷ valid events, as a percentage over a window: "the number of good events divided by the total number of events" (sre.google, "Implementing SLOs", accessed 2026-11-28). Write down which events are valid, which are good, where they are measured, and the exact query.
- Targets belong to the service owner. Propose them from users' needs, contracts, and measured history (`nfr-specification`), labelled **proposed** until the owner agrees; never invent one. SLA terms and penalties belong to the business and legal owners (`contract-review`).
- Avoid absolutes: "100% is probably never the right reliability target" (sre.google, "Embracing Risk", accessed 2026-11-28). "Don't pick a target based on current performance", "Have as few SLOs as possible", and start loose: "It's better to start with a loose target that you tighten" (sre.google, "Service Level Objectives", accessed 2026-11-28).
- Latency SLIs are threshold ratios ("the proportion of requests that were faster than some threshold") or percentiles, never averages.
- A published SLO has a tighter internal target behind it, to leave "room to respond to chronic problems before they become visible externally" (same chapter).
- Error budget = (1 − SLO) × valid events in the window. The policy is agreed and signed before it is needed; the SRE drafts, the owner and approvers sign.
- Every SLO has an owner, approvers, a source for its target, and a next review date.

## SLI types
| Service type | SLI | Good event (definition from the SRE Workbook, "Implementing SLOs", Table 2-1) |
|---|---|---|
| Request-driven | Availability | "The proportion of requests that resulted in a successful response" |
| Request-driven | Latency | "The proportion of requests that were faster than some threshold" |
| Request-driven | Quality | "the proportion of responses that were served in an undegraded state" |
| Pipeline | Freshness | "The proportion of the data that was updated more recently than some time threshold" |
| Pipeline | Correctness | "The proportion of records coming into the pipeline that resulted in the correct value coming out" |
| Pipeline | Coverage | "For batch processing, the proportion of jobs that processed above some target amount of data" |
| Storage | Durability | "The proportion of records written that can be successfully read" |

Pick one to three SLIs per critical journey. Decide explicitly: which status codes are bad (guidance: 5xx yes; 4xx no, except throttling responses your service caused), whether health checks, synthetic traffic, and load or penetration tests are excluded from valid events, and how retries count.

## Measurement point
| Source | Catches | Misses |
|---|---|---|
| Application server metrics or logs | Per-endpoint detail, cheap | "requests that fail to reach the backend" |
| Load balancer or edge | Backend crashes, routing errors | Client-side and network failures before the edge |
| Synthetic probes (black-box) | Unreachable service, DNS, certificates | "issues that affect only a subset of users"; low volume |
| Client-side instrumentation | Closest to the user experience | Needs client code; noisy from client networks |

Quotes from sre.google, "Implementing SLOs" (accessed 2026-11-28), which advises moving measurement "closer to the user to improve the quality of the metric". Missing signals are added with `observability-instrumentation`.

## Windows and budget arithmetic
- Rolling windows match user experience; calendar windows match business planning. "We have found a four-week rolling window to be a good general-purpose interval" (same source).
- Request-based budget: 10,000,000 valid requests in 28 days at 99.9% allow 10,000 bad requests.
- Time-based budget: 99.9% over 28 days allows 40.32 minutes of total outage; the 30-day table is in `nfr-specification`.
- Serial hard dependencies cap the achievable target: two 99.9% dependencies give at most about 99.8%.
- Low traffic makes each failure a large share of the budget; see the low-traffic options in `alerting-design` before choosing the window.

## Error budget policy
The thresholds below are the SRE Workbook's example policy (sre.google, "Example Error Budget Policy", accessed 2026-11-28) — guidance only; the owner sets the real ones.

| Trigger | Example action | Decider |
|---|---|---|
| Budget exhausted over the preceding four weeks | Halt changes and releases "other than P0 issues or security fixes until the service is back within its SLO" | Service owner |
| One incident uses more than 20% of the four-week budget | Postmortem with at least one P0 action (`postmortem`) | Incident owner |
| One class of outage uses more than 20% of a quarter's budget | A P0 item on the next quarter's plan | Engineering manager |
| Disagreement about the calculation | Escalation to a named role | That role |
| Exceptions | Company-wide network outage; another team's outage while they freeze; consumption by out-of-scope users such as load or penetration tests; miscategorised errors | Service owner, recorded |

State how a freeze interacts with change management (`change-management`) and deploy gates (`deployment-strategy`).

## Procedure
1. **Scope.** Service, user groups, critical journeys from the product owner, hard dependencies, existing telemetry, contracts with SLAs.
2. **Choose SLIs** per journey from the type table.
3. **Specify** each SLI: valid events, good events, exclusions, measurement point, source, and query; confirm the data exists and is correct with a read-only query.
4. **History.** Compute the SLI over the last several windows from data the orchestrator provides; report minimum, median, and the worst window with its cause.
5. **Targets.** Two to four options per SLI with budget in events and minutes and the effort to hold each, one **Recommendation**; the owner decides and the decision is dated.
6. **Window and budget**, computed for each SLO.
7. **Policy.** Draft triggers, actions, deciders, and exceptions; collect sign-off.
8. **Document** with [slo-document-template.md](slo-document-template.md); write recording rules or queries in the working tree and validate them locally (for Prometheus, `promtool check rules` and `promtool test rules`, prometheus.io, accessed 2026-11-28).
9. **Hand off:** burn-rate alerts (`alerting-design`), SLO and budget dashboards (`dashboard-design`), deploy gates (`deployment-strategy`), load-test thresholds (`load-testing`).
10. **Review** monthly at first, then quarterly ("When starting out, you should probably review the SLO frequently—perhaps every month", "Implementing SLOs"), and after a major incident, a product change, or a budget that is always untouched or always spent.

## Output
| Journey | SLI type | Specification (good ÷ valid, exclusions, measurement point, source) | Target (internal / published) | Window | Budget (events, minutes) | History (windows, min, median) | Owner | Status (proposed / agreed, date) | Next review |
|---|---|---|---|---|---|---|---|---|---|

Then the SLO document, the signed policy, and open items with options and one **Recommendation**.

## Quality checklist
- [ ] Every SLI measures a user journey as good ÷ valid with exclusions, measurement point, and query.
- [ ] Every target has a source, an owner decision with date, and is below 100%.
- [ ] History was computed from real data, and its source and window are stated.
- [ ] Budget is stated in events and minutes; the window is named.
- [ ] The error budget policy is signed, with triggers, actions, deciders, and exceptions.
- [ ] Alerts, dashboards, and gates that consume the SLO are linked; a review date is set.

## Pitfalls
- An SLI on a cause (CPU, pod restarts) that stays green while users fail.
- A target copied from last quarter's performance, so users come to rely on reliability nobody committed to.
- A policy written after the budget is spent, turning every freeze into a negotiation.
