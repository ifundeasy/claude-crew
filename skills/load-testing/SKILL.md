---
name: load-testing
description: Plan, run, and analyse load tests safely in k6 or any tool — approval and stop conditions, realistic workload model, SLO-tied thresholds, and percentile analysis. Use to verify performance or capacity, before launch or peak, or after a risky change.
---

# Load testing

## Rules
- Run only against an environment the orchestrator explicitly approves for this test, with agreed limits (peak arrival rate or users, duration, data volume), a time window, stop conditions, and a named owner watching. Production and shared environments are out of scope unless their owner approves in writing.
- Stub or sandbox every third party and every call that costs money or reaches people (payments, email, SMS); confirm sandbox rate limits before the run.
- Encode the stop conditions in the tool (k6 thresholds with `abortOnFail`, Locust `--run-time`) and keep a manual stop ready. Typical stop conditions: error rate, latency percentile held above a limit for a set time, saturation of a shared component, an alert from a neighbouring system, or the owner's request.
- Targets come from SLOs (`slo-definition`), non-functional requirements (`nfr-specification`), or the brief. Never invent pass criteria; label proposed values.
- Synthetic data and accounts only; remove the data the test created.
- Report percentiles and distributions, never an average alone.

## Test types
| Type | Question | Profile |
|---|---|---|
| Smoke | Does the script work and the system respond under minimal load? | A few users or requests; always first |
| Average load | Does it meet targets at the expected normal peak? | Ramp up, plateau, ramp down |
| Stress | How does it behave above the expected average? | Plateau above the expected peak |
| Soak | Does it degrade over time (leaks, queue growth, disk, connection churn)? | Normal load for hours; cover at least one cycle of suspected periodic work |
| Spike | Does it survive a sudden, short, massive increase and recover? | Steep step up, short hold, drop |
| Breakpoint | Where is the capacity limit and how does it fail? | Slow continuous ramp until a stop condition |

Names and order follow Grafana k6's test types guide: start with a smoke test, then progress to higher loads and longer durations, and keep patterns simple (checked 2026-11-28).

## Workload model
- **Source:** production traffic for the peak window (access logs, APM, analytics) — arrival rate per endpoint or journey, mix, payload sizes, cache hit ratio, key distribution; without production, the `nfr-specification` scenarios.
- **Open or closed:** open (arrival rate) when users arrive independently, as on public APIs and websites; closed (fixed concurrent users) for fixed populations such as agents or worker pools. In a closed model a slowing system starts fewer new iterations and hides its own latency (coordinated omission); use an arrival-rate model when the target is a rate (k6 open and closed models, checked 2026-11-28).
- **Tool terms:** k6 `constant-arrival-rate` and `ramping-arrival-rate` are open, `constant-vus` and `ramping-vus` are closed; Gatling `injectOpen` and `injectClosed`, whose steps cannot be mixed in one chain; Locust users with `wait_time`, where `constant_throughput` caps a user's rate but cannot add users (docs.gatling.io, docs.locust.io, checked 2026-11-28).
- **Think time:** add realistic pauses for human workflows; for machine-to-machine traffic, let the arrival rate set the load.
- **Little's law:** concurrency = arrival rate × time in system; use it to convert between users and rate (`system-sizing`).
- **Data:** enough distinct users and keys to avoid artificial cache hits or lock hot spots, and production-shaped data volume in stores.

## Environment and isolation
- Production-like system under test: same instance types and counts, configuration, versions, and data volume; record every difference as a caveat.
- Nothing else runs against it during the window; neighbours and the owner are informed.
- Load generators run apart from the system under test. Monitor their CPU, memory, and network; k6 advises keeping generator CPU within 80% and memory within 90%, because a saturated generator inflates response times (checked 2026-11-28). Distribute generation when one machine is not enough.
- The user's workstation is not a load generator beyond a smoke run. A smoke run there is a heavy job: within the heavy-job cap in CLAUDE.md, with `nice -n 10`, its load and memory measured before and watched during the run (`e2e-testing`, Machine budget). Every heavier test runs from dedicated generator machines.
- Dashboards ready before the run: rate, errors, and duration per service, and utilisation and saturation per resource (`observability-instrumentation`).
- Autoscaling: decide whether the test measures fixed capacity (scaling pinned) or elasticity, and record scaling events.

## Ramp, warm-up, thresholds
- Warm up (runtime compilation, caches, connection pools) and exclude the warm-up window from analysis, or say that it is included.
- Thresholds mirror the targets, per endpoint group where targets differ — for example error rate below 1% and p95 below the agreed latency. k6 exits non-zero when a threshold fails; Gatling evaluates assertions after the run and fails the simulation if any fails; Locust `--exit-code-on-error` sets the exit code used when the run recorded any failure or error (checked 2026-11-28).
- Check response correctness under load (status and a content check); fast errors are not throughput.

## Analysis
- Plot latency percentiles (p50, p95, p99, maximum), throughput, and error rate over time, per endpoint. Never average percentiles across generators or time windows; merge raw samples or histograms.
- Compare offered with achieved load: k6 `dropped_iterations` counts iterations an arrival-rate executor could not start for lack of VUs.
- Find the first resource to saturate (CPU, memory, garbage collection, connection or thread pool, locks, queue depth, downstream limits) and the knee where latency rises faster than throughput.
- Repeat runs (guidance: at least three) before calling a difference a regression; compare under identical conditions.
- Hand a bottleneck in code to `performance-profiling` and capacity questions to `system-sizing`.

## Procedure
1. **Question and targets:** what decision the test informs and the measures that pass it.
2. **Approval:** environment, window, limits, stop conditions, owner, and third-party stubs, approved through the orchestrator and recorded with date and approver.
3. **Workload model** and test type.
4. **Script:** journeys, data, correctness checks, think time, executor or injection model, thresholds, and abort conditions.
5. **Smoke run;** fix script errors.
6. **Run** with dashboards and the owner watching; stop at any stop condition.
7. **Analyse;** clean up generated data; stop every generator.
8. **Report.**

## Output
**Question:** <…> · **Environment and build:** <…> · **Approval:** <approver, date, limits, stop conditions> · **Workload model:** <source, mix, model> · **Type and profile:** <…>

| Run | Type | Offered load | Achieved throughput | p50 | p95 | p99 | Error rate | First saturated resource | Thresholds |
|---|---|---|---|---|---|---|---|---|---|

Then: findings with evidence, the bottleneck, caveats (environment differences, data, warm-up, generator health), and options with one **Recommendation**.

## Quality checklist
- [ ] Approval, limits, stop conditions, and the watching owner were recorded before the first run.
- [ ] Third parties and paid calls were stubbed or sandboxed.
- [ ] The workload model cites its source and states open or closed.
- [ ] A smoke run preceded the test, and the warm-up treatment is stated.
- [ ] Generator CPU and memory stayed within limits, or the results are marked invalid; only smoke runs used the user's workstation.
- [ ] Percentiles, errors, and saturation are reported per endpoint against sourced thresholds.
- [ ] Caveats and environment differences sit next to the numbers they qualify.

## Pitfalls
- A closed model with a few virtual users and no think time, which measures the generator's loop rather than real traffic and hides latency through coordinated omission.
- A test against a small, cache-warm dataset that passes and then fails in production on cold data and real key distribution.
- Reporting average latency, or averaging percentiles from several generators.
