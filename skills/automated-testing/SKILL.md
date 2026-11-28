---
name: automated-testing
description: Design and write automated unit, integration, and contract tests in any language — right test level, test doubles, fixtures, determinism, and behaviour-focused assertions. Use when adding or changing tests, or when tests are slow, brittle, or flaky.
---

# Automated testing

## Rules
- Test behaviour through the public interface, not implementation details. A refactoring that keeps behaviour must not break a test.
- Every test is deterministic, isolated, and order-independent: it passes alone, in any order, in parallel, and repeated.
- Write tests together with the code; run them once at the end of the story or epic, only those that cover what changed (`operating-principles` §5).
- A test never seen failing has not been shown to test anything. A regression test must fail on the unfixed code. When new tests pass on their first run, break the asserted behaviour of the risky ones once (money, permissions, validation, state) to confirm they fail, then restore it.
- Prefer fakes to mocks. Replace only boundaries you own; wrap third-party APIs in an adapter and cover the adapter with an integration test.
- Coverage shows what is untested; it is not a goal. Never add assertion-free tests to raise it.
- Use the project's test framework, layout, and naming. A new framework or test dependency needs approval (`dependency-evaluation`).
- A local test run is a heavy job: start it only when the load allows, run it with `nice -n 10`, and pass an explicit worker count within the heavy-job cap in CLAUDE.md (Parallel runs, below).

## What to test
Derive boundary, partition, and combination cases with `test-case-design`.
| Priority | Cases |
|---|---|
| Acceptance criteria | At least one test per criterion |
| Positive and negative | Every behaviour has a test that expects success and a test that expects rejection or failure |
| True and false positives and negatives | Logic that validates, matches, filters, classifies, detects, or authorises: true positive (valid input accepted), true negative (invalid input rejected), false-positive trap (looks valid, must be rejected), false-negative trap (looks invalid or unusual, must be accepted) |
| Failure paths | Invalid input, not found, unauthorised, forbidden, conflict, timeout, dependency error, partial failure |
| Boundaries | Empty, one, many, maximum; zero and negative; limit ± 1; null and missing; Unicode; time zones, daylight saving, leap days |
| Risky logic | Money, permissions, state transitions, concurrency, idempotency, retries |
| Regressions | Every fixed bug gets a test that failed before the fix; security findings via `exploit-to-test` |

Skip trivial accessors, framework behaviour, generated code, and private helpers already covered through the public interface.

## Test levels
| Level | Proves | Real | Replaced |
|---|---|---|---|
| Unit | Logic of one module or function | In-process code | I/O, clock, randomness |
| Integration | Code works with real infrastructure | Database, queue, cache, file system — same engine and major version as production, in ephemeral containers whose images are pinned to an exact version and digest | Third-party services |
| Contract | Consumer and provider agree on an interface | Each side, verified against a shared contract | The other side |
| End-to-end | A deployed flow works | Everything | Third parties at most; keep these few (`e2e-testing`) |

Choose the lowest level that proves the behaviour with confidence. Most tests belong at unit and integration level.

## Test doubles
| Double | What it is | Use when |
|---|---|---|
| Fake | Working lightweight implementation (in-memory repository, fake clock) | Default for owned boundaries; reusable and realistic |
| Stub | Returns canned answers | Driving a specific branch (error, edge value) |
| Spy | Records calls for later assertions | Verifying an outgoing side effect with no observable state |
| Mock | Pre-programmed expectations on calls | The interaction itself is the behaviour (sent exactly once); use sparingly |

Keep fakes honest: run one shared contract test suite against the fake and the real implementation.

## Determinism
| Source of flakiness | Control |
|---|---|
| Time | Inject a clock; freeze or advance it explicitly; never `sleep` to wait |
| Asynchrony and concurrency | Await completion, or poll a condition with a deadline; use deterministic schedulers where available |
| Randomness | Inject the random source with a fixed seed, and print the seed on failure |
| Shared state | Fresh fixture per test; roll back transactions or use a unique schema or namespace per test; no global mutable state |
| Ordering | No dependence on test order, hash-map iteration order, or query results without an explicit sort |
| Environment | No network calls to third parties; pin locale, time zone, and encoding; unique ports and temporary directories |

## Fixtures and test data
- Build data with builders or factories that set valid defaults; each test sets only the fields that matter to it.
- Keep fixtures small and next to the tests that use them; avoid one large shared fixture every test depends on.
- Synthetic data only: no production data, real personal data, or real secrets (use obvious placeholders).
- Each test cleans up what it creates, or is isolated so cleanup is unnecessary.

## Names and assertions
- The name states behaviour and condition: `rejects_order_when_stock_is_insufficient`, not `test_order_2`.
- Arrange–act–assert, one behaviour per test; several assertions are fine when they describe one outcome.
- Assert specific values and error types, not only "no exception" or truthiness; failure messages show expected and actual.
- Read every snapshot or golden-file diff before accepting it.

## Contract tests
- Use when consumer and provider deploy independently: services, events, third-party APIs.
- Either consumer-driven (the consumer publishes expectations; the provider verifies them in its pipeline) or schema-based (both sides validate against the OpenAPI, AsyncAPI, protobuf, or JSON Schema from `api-contract-design`).
- Verify both sides. A contract checked only by the consumer proves nothing about the provider.

## Parallel runs
Runner defaults size the pool to the whole machine and ignore the current load and other agents' jobs, so always pass the number.

| Runner | Explicit worker count | Default when unset |
|---|---|---|
| Jest | `--maxWorkers=<N>` (`-w`); `--runInBand` (`-i`) runs in one process | Cores − 1 in single-run mode; half the cores in watch mode |
| Vitest | `--maxWorkers=<N>`, or `maxWorkers` in the config | Available parallelism − 1 without watch; half in watch mode |
| pytest-xdist | `-n <N>`; `--maxprocesses=<N>` caps the worker count | Serial without `-n`; `-n auto` uses every physical core, `-n logical` every logical core |
| Go | `go test -p <N> -parallel <N>`: `-p` limits test binaries run at once, `-parallel` the `t.Parallel` tests inside one binary | Both default to `GOMAXPROCS`, normally the CPU count |
| Playwright | `--workers=<N>` | 50% of logical cores (`e2e-testing`) |

Sources, accessed 2026-11-28: jestjs.io/docs/cli, vitest.dev/config/maxworkers, pytest-xdist.readthedocs.io/en/stable/distribution.html, `go help build` and `go help testflag` (go1.26.5).

- Size N with the measurement and formula in `e2e-testing` (Machine budget): the heavy-job cap minus jobs already running, CPU headroom, and memory headroom. A percentage such as `--maxWorkers=50%` is still a fixed share of the cores; convert it to a number after measuring.
- Run as `nice -n 10 <runner> <worker flag>`; report the worker count with the results.
- Integration containers count as heavy jobs. Start shared ones once per run, not per test; give them CPU and memory limits (`container-build`); stop them at the end.
- Repeat runs that hunt flakiness (`flaky-test-triage`) multiply the load; large repeat counts (guidance: more than about 50) run in CI, not on the user's machine.
- Pin test-container images in code the same way as in a Dockerfile: Testcontainers parses `<name>:<version>@sha256:<digest>` and keeps both parts (github.com/testcontainers/testcontainers-java, `DockerImageName.java`, accessed 2026-11-28).

## Procedure
1. List the behaviours to prove from the brief, the risk table above, and the code's branches.
2. Pick the lowest level and the doubles for each behaviour.
3. Write the tests together with the code, for every behaviour, without running them during the build.
4. At the end of the story or epic, run the tests that cover what changed once, with `nice` and an explicit worker count: new tests in random order and repeated where the runner supports it. Fix every failure and rerun the affected tests until all pass. For new risky tests that passed on their first run, break the asserted behaviour once to confirm they fail, then restore it.
5. Read coverage of the changed lines from that run and add tests where an uncovered branch carries risk; rerun only those.
6. Report slow tests and any flakiness found, with its cause.

## Output
| Behaviour | Level | Test name | Doubles | Seen failing | Status |
|---|---|---|---|---|---|

Then: the command that runs these tests, and coverage of the changed lines if the project measures it.

## Quality checklist
- [ ] Every acceptance criterion and failure path has a test.
- [ ] Every new regression test failed on the unfixed code, and every new risky test was seen failing once (behaviour broken and restored) in the end-of-unit run.
- [ ] No sleeps, real clock, unseeded randomness, shared mutable state, or third-party network calls.
- [ ] Doubles replace only boundaries; owned fakes pass the same contract tests as the real implementation.
- [ ] Test data is synthetic, with no secrets or personal data.
- [ ] Tests pass alone, in random order, and repeated.
- [ ] Local runs used `nice` and an explicit worker count within the heavy-job cap; container images are pinned to an exact version and digest.

## Pitfalls
- Mocking so much that the test verifies the mock setup instead of the code.
- Integration tests on a different database engine than production, missing engine-specific behaviour.
- Assertions on internal calls that break on every refactoring while missing wrong results.
- `-n auto`, `--maxWorkers=100%`, or the runner default on a machine already running builds, containers, or another agent's tests, so the user feels lag.
- One database container per test instead of per run, multiplying start-up time and memory.
