---
name: implementation-workflow
description: Implement one brief or plan step in a codebase — smallest change, tests written with the code, checks and related tests run once at the end until green, diff self-review. Use when writing or changing code from a brief, plan, or bug report.
---

# Implementation workflow

## Rules
- The brief is the scope. Do everything it asks and nothing else; record extras as follow-ups.
- Read before writing: the code path, its callers, its tests, and one existing example of the same pattern. Copy the codebase's pattern before inventing a new one, and reuse an existing helper, module, or dependency before writing a new one.
- Know the cost of what you write: for non-trivial code, state its time and space complexity and the input size that drives it, in the code and in the report. New dependencies go through `dependency-evaluation` before they are added; new container images are pinned to an exact version and digest (`container-build`).
- Make the smallest change that meets every acceptance criterion. No speculative abstractions and no drive-by refactoring; structural clean-up is a separate change (`refactoring`).
- Build first, test once. Write the code and its tests (unit, integration, end-to-end) for every acceptance criterion and failure path, with no test runs during the build. Then run the checks once, at the end: static checks and the build for a task inside a larger story or epic, plus the related tests when the brief ends the story or epic or does not say; fix every failure, and rerun the affected tests until all pass (`operating-principles` §5).
- "Done" is proven, not asserted: every acceptance criterion maps to a test or a recorded check with its output.
- Stop and report with options instead of guessing when the brief contradicts the code, a criterion cannot be tested, the change needs a contract, schema, or dependency change the brief does not cover, or the effort grows well beyond the brief's estimate.

## Procedure
1. **Confirm the brief.** Goal, scope in and out, acceptance criteria, constraints, rollback. Check it against `work-brief`; ask for missing items in one batch, each with a recommended answer.
2. **Set up.** Confirm the directory, branch, and `git status` (note existing changes you must not touch). Find the format, lint, type-check, build, and test commands in the project files (CI configuration, task runner, package manifest, README) — do not guess them. Do not run the tests yet: they run once, in step 8.
3. **Read the code path.** Entry point, logic, data access, external calls, existing tests, and the contracts touched. Cite `path:line` for what you rely on.
4. **Plan the change.** Files and the change in each, tests to add, and risks (security, data, concurrency, performance). For each loop, query, or recursion over data that grows, name the input, its bound, and the target complexity; pick the data structure that meets it (a set or map for lookups, one batched query instead of one per item). Search for existing code that already does the job (by name, by the call it would wrap) and list what you will reuse. For more than a few files, or for any design choice, write the plan in the report before editing; if it exceeds the brief, stop and report.
5. **Write the tests** for every criterion and failure path (`automated-testing`), at each level the change touches: unit, integration, end-to-end. For a bug, the regression test reproduces the bug; that reproduction run belongs to diagnosis (`root-cause-debugging`) and is the run that shows the test failing.
6. **Implement** the minimum that meets every criterion, together with its tests. Keep the code compiling; do not run the tests between criteria.
7. **Apply cross-cutting skills** where the change needs them: `secure-coding` for input, authorisation, queries, commands, files, and outbound calls; `observability-instrumentation` for new entry points and external calls; `api-contract-design` to match the agreed contract exactly; `migration-planning` for schema and data steps; `performance-profiling` when the brief has a performance target; `component-implementation` for UI changes and `web-performance` for frontend performance targets.
8. **Run all checks once, at the end:** formatter, linter, type checker, build, then, when this brief ends the story or epic or does not say, the tests that cover what changed — unit tests of changed units, integration tests of changed integration points, end-to-end tests of changed user flows; skip a level no change touches. Builds and test suites are heavy jobs: run them with `nice -n 10` and an explicit worker count within the heavy-job cap in CLAUDE.md (`automated-testing`). Collect every failure, fix them in one batch, and rerun the affected tests until all pass. New tests that passed on their first run: break the asserted behaviour of the risky ones once to confirm they fail, then restore it (`automated-testing`). A failure in code you did not change is checked against the base commit and reported as pre-existing, not silently fixed. Never skip a test, disable a rule, loosen a type, or delete an assertion to pass without approval.
9. **Self-review** the full `git diff` against the `code-change-review` checklist ([checklist.md](../code-change-review/checklist.md)), including its complexity patterns, smells, reuse, dependency, and image-pin sections. Every non-trivial function states its complexity, for example `# O(n log n) time, O(n) space; n = rows in the import file`. Remove debug output, commented-out code, and stray files; confirm nothing outside scope changed.
10. **Update documentation** the change affects: README, configuration reference, API documentation, changelog if the project keeps one, comments that explain why.
11. **Report** with the output template.

## Working in an isolated worktree
When the orchestrator provides a git worktree (usually `.cache/<YYYYMMDD>_worktrees/<name>/` in the project, made with `git worktree add`), the worktree is the only place you work.

| Do | Do not |
|---|---|
| Confirm first: `git rev-parse --show-toplevel` and `git branch --show-current` match the path and branch you were given | Edit files in the main checkout or in another worktree |
| Run every command from the worktree root with paths inside it | Switch branches, or run `git worktree remove` or `prune` |
| Restore locked dependencies inside the worktree if the build needs them (for example `npm ci`, `uv sync --frozen`, `go mod download`) | Change the lockfile without approval, or share a dependency directory across worktrees |
| Use unique ports, database names, containers, and temporary directories so parallel worktrees do not collide | Share a writable local database, cache, port, or container with another worktree |
| Leave changes uncommitted unless told to commit; when told, commit on the worktree's branch only | Merge, rebase onto, or push to a shared branch |
| Report the worktree path, branch, and `git status --short` | Delete the worktree; the orchestrator merges or removes it |

## Output
```markdown
**Result:** <done | partially done | blocked> — <one sentence>

| # | Acceptance criterion | Status | Evidence (test name or check) |
|---|---|---|---|

**Checks run**
| Command | Result |
|---|---|
| <exact command> | <pass, or N failures with the key output> |

**Changes:** <path — what and why>, one line per file
**Self-review:** <checklist dimensions covered; issues found and fixed>
**Complexity:** <function or query — time / space — input and its bound>, one line each, or "no non-trivial code"
**Reuse and dependencies:** <existing modules reused; new modules and why nothing existing fitted; new dependencies with their `dependency-evaluation` decision, or none>
**Pre-existing failures (untouched, confirmed on the base commit):** <list or none>
**Deviations from the brief:** <none, or each with its reason>
**Follow-ups (not done):** <list>
**Location:** <directory or worktree path, branch, committed or not>
```

## Quality checklist
- [ ] Every acceptance criterion maps to a test or a recorded check with its output.
- [ ] Code and tests were written together; the checks and related tests ran once at the end, and failures were fixed and rerun until green.
- [ ] Each new risky test was shown to fail (a reproduced bug, or the asserted behaviour broken once) and passes now.
- [ ] Formatter, linter, type checker, build, and related tests ran clean, or each remaining failure is pre-existing, confirmed on the base commit, and listed.
- [ ] No check was skipped, disabled, or weakened to pass.
- [ ] The diff holds only in-scope changes: no debug output, commented-out code, or stray files.
- [ ] Non-trivial code states its time and space complexity; nothing is quadratic or worse on unbounded input, and there are no N+1 queries.
- [ ] Existing code was reused where it fits; no smell from the review checklist was introduced; any new dependency has a decision and any new image is pinned by version and digest.
- [ ] Documentation affected by the change is updated.

## Pitfalls
- Writing code before reading how the codebase already solves the same problem.
- A test that passes without exercising the change, never shown to fail.
- Running the tests after each criterion during the build, which repeats heavy runs; they run once, at the end.
- Reporting "tests pass" without the command and its output, or after running only the new test.
- A new helper that duplicates one two directories away, found only in review.
