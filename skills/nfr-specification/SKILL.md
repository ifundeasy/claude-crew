---
name: nfr-specification
description: Elicit and quantify non-functional requirements (performance, availability, security, cost) as measurable quality-attribute scenarios with explicit trade-offs. Use when a design or plan lacks measurable quality targets, or before SLO setting.
---

# Non-functional requirements

## Rules
- Every requirement is measurable: a metric, a threshold, and the conditions under which it holds. "Fast", "secure", and "scalable" are not requirements.
- Never invent a target. Elicit it from stakeholders, contracts, regulations, or current measurements; label proposed values as **proposed** until agreed.
- Each requirement names how it will be verified.

## Quality-attribute scenario
Write each requirement as: **source** → **stimulus** → **environment** → **response** → **measure**.

Example: *1,000 concurrent users (source) submit orders (stimulus) during the daily peak (environment); the system confirms each order (response) with p95 latency ≤ 800 ms and error rate < 0.1% (measure).*

## Categories
| Category | Typical measures |
|---|---|
| Performance | p50 / p95 / p99 latency at a stated load; throughput |
| Scalability | Load or data growth handled without redesign; scaling time |
| Availability | SLO (e.g. 99.9% monthly), error budget, maintenance windows |
| Durability | RPO — maximum acceptable data loss |
| Recoverability | RTO — maximum time to restore service |
| Security | Authentication strength, encryption in transit and at rest, audit coverage, patch time; detailed requirements with `security-requirements` |
| Privacy | Data classes held, retention periods, minimisation, subject-rights response time |
| Compliance | Named regulations, standards, contractual clauses |
| Operability | Deploy frequency, time to diagnose, alert quality, runbook coverage |
| Maintainability | Time to onboard, change lead time, test coverage of critical paths |
| Cost | Monthly budget, cost per transaction or per user |
| Accessibility | Conformance level (e.g. WCAG 2.2 AA) |

## Availability reference
| SLO | Downtime per 30-day month | Downtime per year |
|---|---|---|
| 99% | 7.2 h | 3.65 days |
| 99.5% | 3.6 h | 1.83 days |
| 99.9% | 43.2 min | 8.76 h |
| 99.95% | 21.6 min | 4.38 h |
| 99.99% | 4.3 min | 52.6 min |

A chain of dependencies in series multiplies availabilities: two 99.9% dependencies give at most about 99.8%.

## Procedure
1. **Stakeholders and sources:** users, operators, security, compliance, finance; contracts and regulations; current measurements.
2. **Elicit** per category; skip categories that genuinely do not apply and say so.
3. **Quantify** as scenarios with measure and conditions.
4. **Prioritise:** must, should, could.
5. **Trade-offs:** name the conflicts (for example consistency vs latency, cost vs availability) and the choice made, with a decision record when significant.
6. **Verification:** load test, chaos or failover test (`resilience-testing`), security test, audit, monitoring SLO (`slo-definition`) — per requirement. Performance and scalability tests follow `load-testing`.

## Output
| ID | Category | Scenario (source → stimulus → environment → response) | Measure | Priority | Status (agreed / proposed) | Verification | Source |
|---|---|---|---|---|---|---|---|

Then the trade-offs and open questions with options and one Recommendation.

## Quality checklist
- [ ] Every requirement has a measure and conditions.
- [ ] Proposed values are labelled until agreed.
- [ ] Every requirement has a verification method.
- [ ] Conflicts between requirements are resolved explicitly.

## Pitfalls
- "Five nines" without the budget, dependencies, or on-call to support it.
- Latency targets without the load at which they hold.
- RPO and RTO stated but never tested.
