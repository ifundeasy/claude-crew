---
name: system-sizing
description: Size compute, storage, network, and database capacity from stated workload assumptions with back-of-envelope calculations, headroom, and sensitivity. Use when choosing instance count or type, planning storage growth, or checking a design's capacity.
---

# System sizing

## Rules
- Every number comes from a stated assumption with its source (measurement, product forecast, or proposed). Measured beats estimated.
- Show the arithmetic so anyone can re-run it with different inputs.
- Size for the peak, keep headroom, and plan for the loss of one unit (N+1).
- A sizing is a hypothesis until a load test or production measurement confirms it.

## Workload profile
| Input | Example |
|---|---|
| Active users per day | 50,000 |
| Requests per user per day | 40 |
| Peak-to-average factor | 4 (measure; typical range 2–10) |
| Read / write ratio | 9 : 1 |
| Average payload in / out | 2 KB / 10 KB |
| New records per day and record size | 200,000 × 1.5 KB |
| Retention and replication | 365 days, replication factor 3 |

## Core formulas
| Quantity | Formula |
|---|---|
| Average request rate | daily requests ÷ 86,400 s |
| Peak request rate | average × peak factor |
| Concurrency (Little's law) | requests in system = arrival rate × average time in system |
| Bandwidth | rate × payload size |
| Storage | records per day × size × retention days × replication × (1 + index and overhead factor) |
| Instances | peak rate ÷ measured capacity per instance ÷ target utilisation, then + 1 for N+1 |

Target utilisation at peak is typically 60–70%, leaving headroom for spikes, deploys, and failover.

## Procedure
1. **Workload profile** with sources; label proposed values.
2. **Per component** (web, service, database, cache, queue, storage, network): apply the formulas; show the working.
3. **Per-instance capacity** from load tests, production metrics, or vendor benchmarks for the exact type and configuration — cite which.
4. **Growth.** Project at 3, 12, and 24 months with the stated growth rate; note when each component crosses a limit (connections, IOPS, partition size, disk).
5. **Sensitivity.** Re-run with the two or three most uncertain assumptions at low and high values; report which assumption dominates.
6. **Validation plan.** The load test or measurement that confirms the sizing and the threshold that would trigger re-sizing. Design the load test with `load-testing`; prove N+1 and zone-loss headroom with `resilience-testing`.

## Output
1. Assumptions table with sources.
2. Sizing per component:

   | Component | Driver | Calculation | Result (now / 12 months) | Chosen size | Headroom |
   |---|---|---|---|---|---|

3. Sensitivity, limits crossed over time, and the validation plan.

## Quality checklist
- [ ] Every input has a source or is labelled proposed.
- [ ] Peak, headroom, and N+1 are included.
- [ ] Per-instance capacity is measured or cited, not guessed.
- [ ] Sensitivity identifies the dominant assumption.

## Pitfalls
- Sizing for the average instead of the peak.
- Forgetting replication, indexes, backups, and logs in storage.
- Vendor benchmark numbers used for a different instance type or configuration.
