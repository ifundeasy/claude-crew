---
name: refactoring
description: Refactor code without changing behaviour — characterisation tests as safety net, small reversible steps, tests run once at the end, parallel change for public interfaces. Use before a hard change, to cut duplication or complexity, or for tech debt.
---

# Refactoring

## Rules
- Behaviour-preserving means same outputs, side effects, errors, and public contract for the same inputs, with performance within agreed bounds.
- Safety net first: never restructure code whose touched behaviour has no tests. Characterisation tests are part of the build: write them before the first structural change.
- Small, reversible steps: each step is one named refactoring, compiles, and is a safe place to stop, saved as its own change (a commit when the orchestrator allows commits, otherwise a patch in `.cache/<YYYYMMDD>_<topic>/`).
- Test once, at the end of the refactoring (`operating-principles` §5). If a test fails, find the step that caused it and revert that step instead of patching forward; rerun the affected tests until all pass.
- Never mix refactoring and behaviour change in one commit or change. Refactor to make the change easy, then make the change separately.
- Prefer the language tooling's automated refactorings (language-server rename, codemods) over manual edits for mechanical changes.
- Change public interfaces (APIs, events, schemas, exported functions) only by parallel change: add the new form, migrate callers, then remove the old (`migration-planning`, `api-contract-design`).
- Refactor only what the brief names or what the requested change needs. Record other smells as follow-ups for `tech-debt-assessment`.

## Characterisation tests for legacy code
1. **Find a seam:** the narrowest point where you can call the code and observe its result (function, endpoint, command, output file).
2. **Pin current behaviour:** write each test with the expected value taken from the current code's output, bugs included. Read it from the code and its existing tests while building; in the end-of-refactoring run, run the characterisation tests on the base commit first (a separate worktree) and correct any expectation that does not match the base output.
3. **Cover the branches you will touch:** list the branches of the target region from the code (and the last coverage report, if any) and add inputs for each; in the end-of-refactoring run, read coverage of the region and add inputs for any branch still uncovered.
4. **Break hard dependencies** (clock, database, network, globals) with the smallest seam: inject a parameter, extract an interface, wrap a static call.
5. **Record bugs found** as follow-ups; do not fix them during the refactoring, because that changes behaviour.

## Common refactorings
| Smell | Refactoring |
|---|---|
| Long function | Extract function; split phase |
| Duplicated logic | Extract once and reuse; consolidate onto an existing helper |
| Unclear name | Rename everywhere, including documentation, configuration, and string references |
| Long parameter list | Introduce a parameter object |
| Complex conditional | Decompose the conditional; guard clauses; lookup table or polymorphism |
| Logic in the wrong module | Move function to the module that owns the data |
| Primitive obsession | Introduce a value type (money, email address, identifier) |
| Hidden dependency (global, static, clock) | Inject the dependency |
| Dead code | Delete after confirming no callers, including reflection, configuration, templates, and other repositories |

## Procedure
1. **Goal.** The structural problem, the target shape, and the change it enables.
2. **Safety net.** Read the related tests and the last coverage report of the region; add characterisation tests where missing. Record a benchmark baseline when the code is performance-sensitive (`performance-profiling`).
3. **Plan the steps** as an ordered list of named refactorings.
4. **Execute step by step:** apply one refactoring, confirm it compiles, checkpoint. Commit per step only when the orchestrator allows commits; otherwise save each step's patch.
5. **Verify once, at the end.** Run the characterisation tests on the base commit, then the related tests on the refactored code. The same tests pass with their assertions unchanged; test edits are limited to mechanical renames and moves. Fix failures by reverting the step that caused them, then rerun the affected tests until all pass. Rerun the benchmark if one was recorded.
6. **Report** the steps, the checks, and follow-ups. If any behaviour difference appears, stop and report it.

## Output
| # | Refactoring | Files | Checkpoint (commit or patch) |
|---|---|---|---|

Then: the end-of-refactoring run, base commit versus after (tests, coverage of the region, benchmark if any), steps reverted, and follow-ups.

## Quality checklist
- [ ] Tests covering the touched behaviour existed or were added before the first structural change.
- [ ] Every step compiled and was saved as its own revertible change.
- [ ] The tests ran once at the end, on the base commit and on the refactored code, and pass.
- [ ] Test assertions are unchanged apart from mechanical renames.
- [ ] Refactoring and behaviour change are in separate changes.
- [ ] Public interfaces changed only by parallel change.

## Pitfalls
- A refactoring that quietly fixes a bug, so reviewers cannot tell which lines change behaviour.
- A big-bang rewrite instead of steps that can each be stopped and reverted.
- Steps not saved separately, so a failure in the end-of-refactoring run cannot be traced to one step.
- Deleting "dead" code that reflection, configuration, or another repository still calls.
