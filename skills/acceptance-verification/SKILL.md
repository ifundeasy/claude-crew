---
name: acceptance-verification
description: Give an independent, evidence-backed acceptance verdict on a story, feature, fix, or release — each criterion verified on the shipping build, plus adversarial checks. Use when a change claims done, before release, or to check an implementer's report.
---

# Acceptance verification

## Rules
- Independence: derive checks from the acceptance criteria, specification, and contract first. Read the implementer's tests and code afterwards; re-running them alone is not a verification.
- No PASS without evidence another person could repeat: command or steps, environment, build or commit, and the observed output.
- Verify the build that will ship. Record the commit or build ID; a verdict on a different build does not carry over.
- An ambiguous criterion is never passed by interpretation. Record the interpretation as an **Assumption** and ask the product owner through the orchestrator.
- BLOCKED and NOT TESTED are never folded into PASS.
- Synthetic accounts and data only; redact tokens, cookies, and personal data from evidence.

## Verdicts
| Verdict | Meaning | Must state |
|---|---|---|
| PASS | The check ran on the target build and the outcome matches the criterion | Evidence |
| FAIL | The outcome differs from the criterion | Defect ID with reproduction |
| BLOCKED | The check could not run: environment, data, dependency, or build missing | What unblocks it and who owns that |
| NOT TESTED | Deliberately not run | Reason and who accepted the gap |

**Overall:** PASS when every criterion is PASS (or NOT TESTED with the product owner's recorded acceptance) and no blocker or major defect is open; FAIL when any criterion fails or a blocker or major defect is open; INCOMPLETE otherwise. The product owner accepts the work; this verdict is the evidence for that decision.

## Adversarial checks
| Area | Check | Relevant when |
|---|---|---|
| Boundaries | At, just below, and just above each limit; empty; maximum size; Unicode; time zone and daylight-saving edges (`test-case-design`) | Inputs or rules with limits |
| Error paths | Dependency down, timeout, invalid input, partial failure; the user sees a recoverable state and no data is lost | Always |
| Concurrency | Two users edit the same record; parallel requests for the last unit of stock or quota | Shared mutable state |
| Replay and idempotency | Same request or idempotency key sent twice; retry after a timeout; webhook delivered twice; double click; back button after submit | Payments, orders, messages, webhooks, jobs |
| Authorisation | Each role allowed and denied; another user's object ID in the path, query, or body; role revoked mid-session | Any protected resource |
| Cross-tenant access | Tenant A reads, updates, lists, searches, or exports tenant B data by ID, filter, cache, or file link (`multi-tenant-data-isolation`) | Multi-tenant systems |
| State | Invalid transitions; expired session; stale data after another user's change | Workflows and long-lived screens |
| Data and audit | Persisted values, audit records, no secrets or personal data in logs or responses | Writes and sensitive data |
| Non-functional | Stated performance target (`load-testing`), accessibility (`accessibility-review`) | When the criteria state it |

Pick the rows the change touches; record skipped rows with a reason.

## Parity walk
For parity work (a story or release whose criteria come from a `parity-matrix`), the side-by-side walk is a named acceptance step, not an optional review:

| Item | Rule |
|---|---|
| Scope | Every F2 area the change touches, and every UI area before a parity claim |
| Walker | Independent of the implementation team; in a clean-room project, on the specification side, so reference captures never reach implementers |
| Method | Same tasks, fixtures, viewports, themes, and pixel ratios on the reference (authorised instance) and on the target build |
| Record | [walk-record.md](../parity-matrix/walk-record.md): findings with severity, contract row, owner, and fix; matches and approved deviations; not captured; verdict; re-walk |
| Verdict | A walk FAIL or INCOMPLETE makes the criterion FAIL or BLOCKED; re-walk on the shipping build after fixes until PASS, or until the remaining findings become approved deviations |

## Evidence
| Kind | Must include |
|---|---|
| Automated test | Test name and path, command, result line, build; whether it was seen failing first |
| API check | Method, path, synthetic body (no tokens), status and response excerpt, environment |
| UI check | Steps, browser and viewport, screenshot or trace path under `.cache/` |
| Data check | Read-only query or count and its result |
| Logs or metrics | Query, excerpt, and time window with time zone |

## Procedure
1. **Basis.** Gather criteria, specification, contract, non-functional requirements, and the target build and environment.
2. **Testability.** Check the criteria with `acceptance-criteria`; send ambiguities to the product owner as questions with recommended answers.
3. **Design checks** per criterion with `test-case-design`, plus the adversarial rows the change touches.
4. **Read the implementer's tests.** Map which criteria they cover and confirm each asserts the criterion's outcome before reusing it as evidence.
5. **Execute** on the target build and capture evidence as you go.
6. **Record defects:** title, failing test or steps, expected result with its source, actual result, severity, evidence, build, environment. Root-causing belongs to the implementer (`root-cause-debugging`).
7. **Parity walk** for parity work: walk, record, and re-walk to a verdict (Parity walk).
8. **Verdicts** per criterion, the overall verdict, and residual risks.

## Output
**Overall verdict:** PASS | FAIL | INCOMPLETE — <one-line reason> · Build: <commit or build ID> · Environment: <name> · Date: <YYYY-MM-DD>

| # | Criterion | Check performed | Evidence | Verdict | Defect |
|---|---|---|---|---|---|

| Adversarial check | Result | Evidence |
|---|---|---|

| Defect | Severity | Summary | Reproduction | Expected (source) | Actual |
|---|---|---|---|---|---|

Then: assumptions, items BLOCKED or NOT TESTED, and residual risks, each with options and one **Recommendation**.

## Quality checklist
- [ ] Checks were derived from the criteria before the implementation was read.
- [ ] Every criterion has a verdict; every PASS has repeatable evidence on the target build.
- [ ] BLOCKED and NOT TESTED items state the reason and owner.
- [ ] Relevant adversarial rows were run or skipped with a reason.
- [ ] Every FAIL has a defect with reproduction and the expected result's source.
- [ ] Evidence contains no secrets, tokens, or real personal data.
- [ ] Parity work: every F2 area touched has a side-by-side walk with a PASS verdict on the target build, or the criterion is not PASS.

## Pitfalls
- Re-running the implementer's tests and calling it verification, inheriting their blind spots.
- Passing a criterion on a local build that is not the one being released.
- Testing only the happy path and missing double submission, stale state, and another user's ID.
- Accepting parity work from passing tests alone while the screens look and behave unlike the reference; a visible difference outside the row's fidelity class counts as a finding, the same as a failing test.
