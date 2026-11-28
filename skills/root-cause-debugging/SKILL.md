---
name: root-cause-debugging
description: Find and fix the root cause of a bug, failing test, crash, hang, or wrong output — reproduce, minimise, test ranked hypotheses, bisect, fix with a regression test that failed first. Use for any defect or unexpected behaviour before proposing a fix.
---

# Root-cause debugging

## Rules
- No fix without a reproduction. If reproduction is impossible, say so and state the evidence the fix relies on instead.
- Read the error, stack trace, and logs in full before changing anything; observe what the code does, not what it should do.
- Change one variable at a time and record each experiment with its prediction and result.
- The root cause explains every observed symptom. If a symptom is unexplained, keep going.
- Fix the cause, not the symptom: no swallowed exceptions, extra retries, longer timeouts, or skipped tests to make a failure disappear unless the analysis shows that is the cause.
- Debug on local or ephemeral environments. Production is observed read-only through its logs, metrics, and traces.
- If three hypotheses in a row are falsified, step back: re-read the evidence, widen observation, or report what is known with options.
- Remove temporary debugging code (print statements, flags, breakpoints) before handing back the change.

## Procedure
1. **Describe the failure.** Expected and actual behaviour, the exact error and stack trace, environment, version or commit, input, frequency, when it first appeared, and when it last worked.
2. **Reproduce.** The smallest reliable reproduction, ideally an automated failing test. For an intermittent failure, run it many times and record the rate (N failures in M runs) so the fix can be verified against it. For test-only flakiness, use `flaky-test-triage`.
3. **Minimise.** Shrink input, configuration, and code path until removing anything more makes the failure disappear.
4. **Observe.** Add targeted logging or breakpoints at boundaries. Compare a working and a failing run side by side: input, configuration, dependency versions, environment, data.
5. **Hypothesise.** List candidate causes with evidence for and against each; rank by likelihood and cost to test.
6. **Test one hypothesis at a time** with an experiment whose outcome distinguishes it from the others. Record hypothesis, experiment, prediction, result, verdict.
7. **Bisect when it used to work.** `git bisect` across commits, with `git bisect run <test command>` when the check is automated; bisect dependency versions, configuration, and input data the same way. Bisect only in a clean tree or a separate worktree, and finish with `git bisect reset`.
8. **Confirm the root cause.** Ask why until you reach a cause that can be fixed and explains every symptom. Separate the trigger (what exposed it) from the cause (why it was possible) and the symptom (what was seen).
9. **Fix with a regression test** that fails before the fix and passes after it; the reproduction run in step 2 is its failing run, so no extra test run is needed before the fix. Run it with the related tests once, after the fix (`operating-principles` §5). For intermittent failures, that run repeats the test at least as many times as it took to measure the original rate.
10. **Prevent recurrence.** Search the codebase for the same pattern and list each instance with `path:line`; fix them only if in scope. Propose a guard: validation, a type, an assertion, a lint rule, monitoring, or documentation.

## Common cause classes
| Symptom | Causes to check first |
|---|---|
| Intermittent or flaky | Race condition, shared state, test order, time and time zone, unseeded randomness, resource exhaustion, timeouts |
| Works locally, fails in CI or production | Configuration or environment differences, dependency version drift, data shape or volume, permissions, locale, file system case sensitivity |
| Wrong value | Off-by-one, overflow, floating point for money, implicit type conversion, stale cache, time zone conversion |
| Crash or exception | Missing or null data, unhandled error path, unexpected input format, resource limits |
| Slow or hung | Lock contention, deadlock, N+1 queries, unbounded loop, blocking call in async code, pool exhaustion — see `performance-profiling`; host-level resources — see `performance-troubleshooting` |
| Corrupted or duplicated data | Non-idempotent retry, missing transaction, concurrent update without a lock or version check |

## Output
```markdown
**Symptom:** expected <…> / actual <…> / frequency <N of M runs>
**Reproduction:** <command or test name>
**Root cause:** <cause> — evidence: <path:line, log excerpt, experiment #>
**Trigger:** <what exposed it>

| # | Hypothesis | Experiment | Prediction | Result | Verdict |
|---|---|---|---|---|---|

**Fix:** <change> · **Regression test:** <name> — failed before, passes after (<runs>)
**Same pattern elsewhere:** <path:line list, or none found with the search used>
**Prevention:** <guards proposed>
```

## Quality checklist
- [ ] The failure was reproduced, or the impossibility and the evidence used instead are stated.
- [ ] Every hypothesis tested is recorded with its result.
- [ ] The root cause explains every symptom, and trigger and cause are distinguished.
- [ ] A regression test failed before the fix and passes after it.
- [ ] Intermittent failures were rerun enough times to show the rate changed.
- [ ] Temporary debugging code is removed.

## Pitfalls
- Changing several things at once, so the fix is unexplained and may only hide the cause.
- Stopping at the line that threw instead of the place where the bad state was created.
- Declaring an intermittent failure fixed after one green run.
