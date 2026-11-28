---
name: performance-profiling
description: Diagnose and fix a performance problem by measurement — reproducible benchmark and baseline, profiling, fixing the top hot spot one change at a time, and verifying the gain. Use when something is slow or resource-hungry or before optimising code.
---

# Performance profiling

## Rules
- Host-level saturation (CPU run queue, swapping, I/O queues, steal time, cgroup throttling) goes to `performance-troubleshooting`.
- No optimisation without a target and a measurement. "Faster" is not a target; "p95 of `GET /orders` at or below 200 ms at 50 requests per second on the reference dataset" is. Take targets from the brief, the SLOs, or `nfr-specification`; never invent them.
- Measure under representative conditions: production-like data volume and shape, realistic concurrency, the same runtime flags, and cache state (warm or cold) stated.
- Profile before guessing. Fix the largest measured cost first, one change at a time.
- Report percentiles (p50, p95, p99) and run-to-run variance from repeated runs, never a single run or an average alone.
- Never profile or load-test a shared or production environment without approval. Production is observed read-only through existing metrics, traces, and continuous profilers.
- Accept extra complexity only for a measured gain that matters against the target.
- Benchmarks and profilers on the user's machine are heavy jobs: one at a time, within the heavy-job cap in CLAUDE.md, with `nice -n 10`. Each unit of nice difference changes the Linux scheduler's preference by a factor of 1.25 (sched(7)), so a niced benchmark on a busy machine measures contention, not the code: record the 1-minute load and available RAM before each run (`e2e-testing`, Machine budget) and wait for a quiet machine rather than competing with the user.

## Profile types
| Symptom | Profile | Typical findings |
|---|---|---|
| High CPU, slow computation | CPU sampling profile, flame graph | Hot loops, repeated work, poor algorithm or data structure, serialisation, regular expressions |
| High memory, collection pauses, out-of-memory | Heap and allocation profiles; heap snapshots over time | Leaks (growing retained set), large temporary allocations, unbounded caches |
| Slow while CPU is idle | Wall-clock or off-CPU profile; traces | Waiting on I/O or remote calls; sequential calls that could run concurrently |
| Slow data access | Query log, execution plans, queries per request | N+1 queries, missing indexes, over-fetching, unbounded result sets |
| Throughput collapses under concurrency | Lock contention profile, thread dumps, pool metrics | Lock contention, pool exhaustion, blocking calls in async code |

Use the language's standard profiler or the one the project already uses; record tool and version.

## Procedure
1. **Target and workload.** Metric, percentile, load, dataset, environment; the current value and the gap.
2. **Benchmark.** A reproducible script or test: a microbenchmark harness with warm-up for a function, a load script for an endpoint. Save it in the project's benchmark location or in `.cache/<YYYYMMDD>_<topic>/`.
3. **Baseline.** Repeat runs until the variance is known (guidance: at least five); record environment, versions, configuration, and raw results.
4. **Profile** the benchmark with the type that matches the symptom. For latency, start with a trace to see where wall time goes.
5. **Pick the top hot spot** by its measured share of the cost. Bound the gain: removing a part that takes 10% of the time saves at most 10%.
6. **Fix one thing:** better algorithm or data structure (state the time and space complexity before and after, with what n is), removing repeated work, bounded caching with invalidation, batching I/O, removing N+1 queries, concurrency for independent I/O, fewer allocations. Index and query changes go to the database owner.
7. **Verify** under identical conditions: compare distributions, confirm the gain exceeds run-to-run variance, and run the related tests to confirm behaviour is unchanged.
8. **Repeat steps 4–7** until the target is met or the next gain does not justify its complexity; then stop and report.
9. **Guard** the result: keep the benchmark, add a regression threshold or performance test where the project supports it, and propose a production metric or alert.

## Output
| Run | Change | p50 | p95 | p99 | Throughput | Memory | Change vs baseline | Runs |
|---|---|---|---|---|---|---|---|---|

Then: the target and whether it is met; profile evidence (top frames or spans with their share of time); complexity before and after for each algorithmic fix; load and available RAM at the start of each run; environment and how it differs from production; the guard added.

## Quality checklist
- [ ] Target, workload, and environment were stated before measuring.
- [ ] Baseline and later runs used identical conditions, repeated runs, and percentiles.
- [ ] Every fix is backed by a profile showing it addressed a top cost.
- [ ] The gain exceeds run-to-run variance, and the related tests still pass.
- [ ] A benchmark or performance test guards the result.
- [ ] Local runs were niced, within the heavy-job cap, and started on a quiet machine, with the load recorded.

## Pitfalls
- Microbenchmarks without warm-up, or whose work the compiler or JIT optimises away.
- A cache that hides a slow path without bounds or invalidation, trading latency for staleness or memory.
- Measuring on a small dataset where N+1 queries and missing indexes never show.
- Benchmarking while a build or test suite runs on the same machine: the numbers measure contention, and the user feels the lag.
