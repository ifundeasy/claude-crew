# SLO document template

Keep one document per service next to its code or in the location the orchestrator names (for example `docs/slo/<service>.md`), with the rules and queries it cites in the same repository. Replace every `<…>`. Any open specification format (for example OpenSLO, an open YAML specification at github.com/OpenSLO/OpenSLO, accessed 2026-11-28; confirm its current `apiVersion` before use) or the project's own format may hold the machine-readable part.

## Header
| Field | Value |
|---|---|
| Service | `<name>` |
| Owner (role) | `<service owner>` |
| Authors (roles) | `<…>` |
| Reviewers (roles) | `<checked technical accuracy>` |
| Approvers (roles) | `<service owner, product owner, on-call lead>` |
| Status | Draft / agreed `<YYYY-MM-DD>` |
| Next review | `<YYYY-MM-DD>` |

## Users and critical journeys
| Journey | Users | Why it matters | Hard dependencies |
|---|---|---|---|
| `<checkout>` | `<…>` | `<…>` | `<payments API, orders DB>` |

## SLIs
```yaml
- id: SLI-<service>-<nn>
  journey: <name>
  type: availability | latency | quality | freshness | correctness | coverage | durability
  valid_events: <which events count; exclusions such as health checks, synthetic and test traffic>
  good_events: <condition, e.g. status not 5xx; or duration <= 0.3 s>
  measurement_point: <application | load balancer | synthetic probe | client>
  source: <metric, log, or table name>
  query_good: <exact query or recording rule name>
  query_valid: <exact query or recording rule name>
  known_gaps: <what this measurement point misses>
```

## SLOs
| SLI | Internal target | Published target (if any) | Window | Budget (events, minutes) | Rationale | Source of target |
|---|---|---|---|---|---|---|
| `SLI-<service>-01` | `<99.95%>` | `<99.9%>` | 28-day rolling | `<…>` | `<user need, history, dependency cap>` | `<experimental or observational data; decision date>` |

## History at agreement
| SLI | Windows measured | Minimum | Median | Worst window and cause |
|---|---|---|---|---|

## Error budget policy
| Trigger | Action | Decider |
|---|---|---|
| Budget exhausted over the window | `<…>` | `<role>` |
| One incident uses more than `<N>%` of the budget | `<…>` | `<role>` |
| Recurring class of outage uses more than `<N>%` per quarter | `<…>` | `<role>` |
| Disagreement about the calculation | Escalate to `<role>` | `<role>` |

Exceptions: `<…>`. Signed: `<roles, YYYY-MM-DD>`.

## Consumers
| Consumer | Link |
|---|---|
| Burn-rate alerts | `<rule file and alert names>` |
| Dashboard | `<link>` |
| Deploy health gates | `<deploy plan or pipeline>` |
| Load-test thresholds | `<test plan>` |

## Review log
| Date | Reviewers (roles) | Change | Reason |
|---|---|---|---|
