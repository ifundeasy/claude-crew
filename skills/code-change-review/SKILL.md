---
name: code-change-review
description: Review a diff or changed files against its brief for correctness, security, data integrity, performance, complexity, and tests, with severity-rated file:line findings, fixes, and a verdict. Use before a change merges or to audit existing code.
---

# Code review

## Rules
- Review the change against its brief or plan: it does what was asked, and nothing unasked.
- Every finding cites `path:line`, states the consequence (what breaks, for whom, when), and proposes a concrete fix.
- Verify before claiming: read the surrounding code, the callers, and the tests; run the related tests or type check when possible. Anything not verified is a question, not a defect.
- Do not restyle code that already follows the project's conventions; formatters and linters own formatting.

| Severity | Meaning | Blocks merge |
|---|---|---|
| Blocker | Wrong behaviour, security hole, data loss or corruption, broken contract, crash | Yes |
| Major | Likely bug under realistic conditions, changed behaviour without tests, significant maintainability or performance problem | Yes, unless accepted with a reason |
| Minor | Clarity, naming, small inefficiency, convention drift | No |
| Nit | Preference | No — label it as a nit |

Engineering-quality findings (`operating-principles` §6) take these severities; how to find them is in [checklist.md](checklist.md).

| Finding | Severity |
|---|---|
| Quadratic or worse work, an N+1 query, or an unbounded read into memory, on input with no enforced bound | Major; Blocker when untrusted input can trigger it (denial of service) |
| Non-trivial algorithm or query with no stated time and space complexity | Minor; Major on a hot path or unbounded input |
| New code that duplicates an existing helper or module, or creates a god object | Major |
| Other smells the change introduces: long function, deep nesting, magic number, flag argument, dead or commented-out code, leaky abstraction | Minor |
| New dependency without a `dependency-evaluation` decision | Major |
| Container image with no exact version: `latest`, a bare major tag, or no tag | Major |
| Container image without a digest, even with an exact version | Major |
| Committed script, hook, or developer test configuration that runs heavy work with unbounded parallelism by default | Major |

Smell thresholds come from the project's linter configuration first; the numbers in the checklist are guidance.

## Procedure
1. **Intent.** Read the brief, plan, or PR description and its acceptance criteria.
2. **Diff.** `git diff <base>...HEAD` (or the listed files). If it exceeds about 400 changed lines of logic, recommend splitting it.
3. **Read in order:** tests first (the behaviour being claimed), then the core logic, then call sites and contracts touched.
4. **Check each dimension** in [checklist.md](checklist.md).
5. **Run** the related tests, linters, and type checkers in check mode, read-only. Record commands and results.
6. **Write findings**, highest severity first.
7. **Verdict:** approve, approve with nits, or request changes, listing the blocking items.

## Output
**Verdict:** <approve | approve with nits | request changes> — <one-line reason>

| # | Severity | Location | Finding | Consequence | Suggested fix |
|---|---|---|---|---|---|

Then: checks run and their results; open questions; notable positives in one line, if any.

## Quality checklist
- [ ] The change was checked against its brief or plan.
- [ ] Every finding has `path:line`, a consequence, and a concrete fix.
- [ ] Unverified concerns are phrased as questions, not defects.
- [ ] Related tests and checks were run, or the reason they could not be is stated.
- [ ] The verdict lists every blocking item.
- [ ] Complexity, smells, reuse, new dependencies, image pins, and heavy scripts were checked, with severities from the quality table.

## Pitfalls
- Commenting on style while missing the bug.
- Claiming a defect without tracing the code path.
- Approving new behaviour that has no test.
- Approving a loop that is fast on the test fixture's ten rows and quadratic on production's million.
