# Code review checklist

## Correctness
- Logic matches the acceptance criteria.
- Edge cases: empty, null, zero, negative, maximum, duplicates, Unicode, time zones and daylight saving, leap years, locale.
- Off-by-one errors, integer overflow, floating point used for money.

## Error handling
- Errors are propagated or handled, never silently swallowed.
- Retries are bounded, with backoff; only idempotent operations are retried.
- Resources are released on every path (files, connections, locks, temporary data).
- User-facing errors are helpful and leak no internals.

## Security
- Every entry point validates input (type, size, format, range).
- Authorisation is checked on every path to the resource, not only in the UI.
- No injection: SQL, shell, template, path traversal, deserialisation, SSRF via user-supplied URLs.
- No secrets in code, logs, error messages, or test fixtures.
- Detailed controls and their OWASP mapping: `secure-coding`.
- Security-sensitive changes also get `secure-code-review`.

## Data integrity
- Multi-step writes are transactional or explicitly compensated.
- Operations that may be retried or redelivered are idempotent.
- Migrations are reversible or explicitly gated; old and new code can run side by side.

## Concurrency
- No races on shared mutable state; locks are scoped and ordered.
- Async errors are awaited and handled; no fire-and-forget without supervision.

## Complexity and performance
- For every loop, query, and recursive call the diff adds, name the input that drives it, its realistic maximum, and whether a limit is enforced. Then derive the time and space complexity.
- Non-trivial code states its complexity where the next reader looks: a comment or docstring, for example `// O(n log n) time, O(n) space; n = invoice lines, capped at 10,000 by validation`.
- No N+1 queries; queries use indexes; collections are paginated or bounded.
- No unbounded memory growth, loops, or payloads.
- Hot paths avoid unnecessary allocation, I/O, or blocking calls.

| Pattern in the diff | Cost | Fix |
|---|---|---|
| Membership test on a list inside a loop (`in list`, `includes`, `indexOf`, `contains`) | O(n·m) | Build a set or map once: O(n + m) |
| Nested loops matching two collections on a key | O(n·m) | Index one side in a hash map |
| Query, HTTP call, or file read inside a loop | N+1 round trips | One batched query (`IN`, join) or a bulk endpoint (`query-optimization`) |
| Sort or full copy inside a loop | O(n² log n) or O(n²) | Sort once outside; a heap for top-k: O(n log k) |
| String concatenation in a loop where strings are immutable | Can be O(n²) copying | A builder or join |
| `SELECT` without a limit, whole file or response read into memory, load-all calls | Memory grows with the data | Paginate, stream, or bound |
| Regular expression with nested quantifiers on untrusted input, such as `(a+)+` | Exponential backtracking (ReDoS) | Rewrite the pattern, bound the input length, or use a linear-time engine |
| Recursion over user-controlled depth | Stack overflow | An explicit stack, or a depth limit |

## Contracts
- Public APIs, events, and schemas stay backward compatible, or the break is versioned and announced.
- Contract documentation and examples are updated.

## Observability
- Logs are meaningful, structured where the project uses structure, and free of personal data and secrets.
- Metrics or traces cover new critical paths; alerts exist where failure matters.

## Tests
- New and changed behaviour is covered, including failure paths.
- Tests are deterministic: no sleeps, no order dependence, no reliance on the network or the clock without control.
- Assertions check behaviour, not implementation details.

## Smells, modularity, and reuse
- Names say what things are; functions do one thing; comments explain why, not what.
- Reuse: before accepting a new helper, search the codebase for one with the same behaviour (by name, by the key call it wraps, by its constants). New shared code sits where the next caller will find it.
- No smells introduced (guidance thresholds; the project's linter settings win):

  | Smell | Signal |
  |---|---|
  | Duplication | Repeated logic, or a copy of an existing helper |
  | Long function | More than about 50 lines of logic |
  | Deep nesting | More than 3 levels; use guard clauses or extraction |
  | Long parameter list | More than 4 parameters; use a parameter object |
  | God object | One class or module owning unrelated responsibilities |
  | Magic number | An unnamed literal that carries meaning |
  | Flag argument | A boolean that switches behaviour; split into two functions |
  | Dead or commented-out code | Unreachable branches, unused exports, disabled blocks |
  | Leaky abstraction | Callers depend on internals, such as SQL outside the repository layer or transport status codes from domain logic |

- Modular: one responsibility per module; dependencies point one way (no new import cycles); I/O at the edges; narrow interfaces; configuration injected, not hard-coded. Refactoring moves for each smell: `refactoring`.

## Dependencies
- Each new dependency has a `dependency-evaluation` decision: at least two candidates compared, maintenance signals, licence, known vulnerabilities, and fit to the use case.
- No second library for a job an existing dependency already does.
- Pinned exactly, with the lockfile updated in the same change.

## Containers and images
- Every image reference has an exact version and a digest (`<name>:<x.y.z>@sha256:<digest>`); both are mandatory: each Dockerfile `FROM` stage, `COPY --from=<image>`, the `# syntax=` directive, compose `image:`, CI job containers and services, Kubernetes and Helm values, IaC, test containers, and `docker run` in scripts and documentation.
- Find them in the diff: `git diff <base>...HEAD | grep -nE '^\+.*(FROM |image:|docker run|COPY --from=|syntax=|Container\()'`, then check each match. `latest`, a bare major tag (`node:22`), no tag, or a tag without a digest is a finding.
- Pins change through reviewed pull requests, raised by a bot (Renovate or Dependabot) where one supports the file; never by switching to a floating tag (`container-build`).

## Scripts and local resource use
- Committed scripts, hooks, Makefiles, task-runner targets, and test configurations that run on developer machines cap parallelism with a number. `make -j` with no number runs unlimited jobs (make(1)); `xargs -P 0` runs as many processes as possible (xargs(1)); `-n auto` and `--maxWorkers=100%` take every core.
- Long local jobs run with `nice`; containers started by scripts get CPU and memory limits.
- Polling loops sleep with backoff and a deadline; no busy-waiting.
- File watchers rebuild only what changed.

## Conventions and configuration
- Follows the project's structure, patterns, typing, and error style.
- New configuration has safe defaults and is documented; feature flags have an owner and removal plan.
- Infrastructure code, saved plans, Dockerfiles, manifests, and pipeline files: also apply `infra-review`.
