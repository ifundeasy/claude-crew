---
name: flaky-test-triage
description: Detect, classify, contain, and fix flaky tests — rerun statistics, cause classes, owned and expiring quarantine, root-cause fixes. Use when a test passes and fails without a code change, CI shows retried passes, or suite failures are not trusted.
---

# Flaky test triage

## Rules
- A test that both passes and fails on the same code is flaky until proven otherwise. A retried pass is a flaky result, not a pass; report it. Playwright labels a test that "failed on the first run, but passed when retried" as flaky; Maven Surefire counts them as `Flakes` and fails the build above `failOnFlakeCount` (both checked 2026-11-28).
- Rule out the product first. Asynchronous waits and concurrency were the most common causes in the classic study of flaky-test fixes (Luo et al., FSE 2014), and some of those races live in production code. A real race is a defect for the implementer, not a test fix.
- Never raise retries or timeouts, or add sleeps, to make a flaky test pass.
- Quarantine is short and tracked: owner, ticket, reason, and expiry date, and, where the pipeline supports it, the test keeps running without blocking so evidence keeps arriving; otherwise it is skipped with the reason and expiry in the skip message. Limit the quarantine by count or time (Fowler suggests, for example, at most 8 tests or no longer than a week; guidance).
- Delete a flaky test only with its owner's approval and a replacement or an accepted coverage gap.
- Change one thing at a time and verify against the measured rate.

## Detect and measure
| Signal | How to confirm |
|---|---|
| Retried passes in CI | The runner's flaky report: Playwright `flaky`, Surefire `Flakes` and `flakyFailure` entries |
| Different outcomes on one commit | CI history per test across reruns of the same commit |
| Intermittent locally | Repeat the test: Playwright `--repeat-each=<N>` with an explicit `--workers` sized by the `e2e-testing` machine budget, under `nice -n 10`; any runner's repeat option. Hundreds of repeats run in CI, not on the user's machine |
| Order dependence | Run alone, then in suite order, then shuffled with a fixed printed seed (Jest `--randomize --seed <n>`); bisect the tests that ran before it |
| Environment dependence | Same commit on another runner image, CPU allocation, or time zone |

Record the rate as N failures in M runs with conditions. Rare failures need many runs: at failure rate p, about 3/p runs show at least one failure with 95% probability (300 runs at 1%). After a fix, zero failures in n runs bounds the rate below about 3/n at 95% (rule of three).

## Classify
| Cause | Typical evidence | Fix direction |
|---|---|---|
| Asynchronous wait or timing | Fails under load or slow runners; fixed sleeps; asserts before work completes | Wait for a condition or event; auto-retrying assertions; fake clock |
| Order dependence | Passes alone, fails after a specific test, or the reverse | Each test creates its own state; fix or isolate the polluting test |
| Shared state | Shared rows, globals, caches, environment variables, files, ports | Fresh fixture per test; transaction rollback; unique names per worker |
| Resource leak | Fails late in long runs; open handles, connections, or memory grow | Close and clean up; check pool limits |
| Time and randomness | Fails at midnight, month end, a daylight-saving change, or with some seeds | Inject the clock; fixed and printed seeds |
| Unordered results or floating point | Compares unordered collections or exact floats | Sort explicitly; compare with a tolerance |
| Environment or infrastructure | One runner image, starved CPU, DNS, disk, test-tool defects | Pin versions and resources; infrastructure ticket to the owner |
| External service | Third-party sandbox down, rate limits, network errors | Stub at the boundary; a contract test; a separate monitored check for the real service |
| Real race in product code | Interleaving visible in logs; reproduces under parallel load outside the test | Defect report with reproduction for the implementer |

Distributions differ by ecosystem: a study of Python projects found order dependence behind 59% of flaky tests and test infrastructure behind 28% (Gruber et al., ICST 2021). Use the evidence, not the base rate.

## Contain
| Option | When | Cost |
|---|---|---|
| A. Fix now, keep blocking | Cause found, fix small, or the test guards a critical journey | Blocks merges until fixed |
| B. Quarantine: non-blocking (or skipped), owner and expiry | Cause unknown and the test blocks other work | Coverage weakens until the expiry |
| C. Delete | Test is redundant with lower-level coverage | Coverage gap unless replaced |

**Recommendation:** A when the fix fits the current task or the test guards a critical journey; otherwise B with an expiry, never silent retries.

## Procedure
1. **Confirm** on an unchanged commit and record the rate, conditions, seed, and environment.
2. **Collect** artifacts from failing and passing runs (logs, traces, screenshots, timings) and compare them side by side.
3. **Classify** with the table; test one hypothesis at a time with `root-cause-debugging`.
4. **Contain** with option A, B, or C and update the register.
5. **Fix** the root cause in the test or its tooling; for a product race, report a defect with the reproduction.
6. **Verify** with at least as many runs as the original measurement, or the rule-of-three sample for the target rate, in parallel and shuffled; local runs stay within the `e2e-testing` machine budget, and large samples run in CI.
7. **Close:** lift the quarantine, update the register, and search for the same pattern in other tests.

## Output
Flaky-test register:

| Test | First seen | Rate (N/M, conditions) | Cause class | Evidence | Owner | Ticket | Quarantined until | Status | Verification (runs) |
|---|---|---|---|---|---|---|---|---|---|

## Quality checklist
- [ ] Flakiness is confirmed on an unchanged commit with a recorded rate and conditions.
- [ ] A product race was ruled out or reported as a defect.
- [ ] Every quarantined test has an owner, ticket, reason, and expiry.
- [ ] No retry, timeout, or sleep was raised to hide the failure.
- [ ] The fix is verified with a sample large enough for the original rate.
- [ ] The register is updated and the same pattern was searched for elsewhere.

## Pitfalls
- Raising the retry count until the build is green, hiding a real race in the application.
- Declaring a 2% flake fixed after ten green runs.
- Quarantine without an expiry, which becomes a permanent, unowned coverage gap.
