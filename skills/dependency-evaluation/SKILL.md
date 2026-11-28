---
name: dependency-evaluation
description: Evaluate whether to adopt a library, framework, tool, image, or service — fit to the use case, maintenance signals, security, licence, lock-in, cost — across compared candidates, with a recorded decision. Use before adding or replacing a dependency.
---

# Dependency evaluation

## Rules
- Prefer the standard library or an existing dependency over a new one. Check that no current dependency already covers the need; two libraries for one job (two HTTP clients, two date libraries) is a smell.
- Never pick at random, by the first search result, or by popularity alone. Write the requirements first, then compare at least two real candidates, plus "do without" or the standard library where realistic.
- Verify every fact live (registry pages, release pages, advisory databases, licence files) and cite URL and date. Never rely on recall for versions, licences, maintenance state, or vulnerabilities.
- Thresholds in this skill are guidance, not standards. A candidate that misses one can still win, with the reason recorded.
- Pin exact versions. Prefer a release that is at least two weeks old unless a security fix requires a newer one. Container images: exact version plus digest (`container-build`).
- Every evaluation ends in a recorded decision (Output); significant choices (frameworks, datastore clients, anything costly to replace) also get a `decision-record`.

## Procedure
1. **Need and requirements.** The problem to solve and why existing code or the standard library is not enough. List must-have and should-have requirements before looking at candidates: features, performance at the expected data size, platforms and runtime versions, licence constraints, footprint budget.
2. **Candidates.** Two to four, including "build it" or "do without" when realistic.
3. **Evidence per candidate:**

   | Dimension | What to check |
   |---|---|
   | Fit | Each requirement mapped to evidence: documentation section, API example, or a time-boxed `technical-spike`. Compatibility with the stack's versions. For performance-critical use, the documented complexity of the operations used and a measurement at the expected size (`performance-profiling`) |
   | Maintenance | The signals table below |
   | Security | Known vulnerabilities in the version to adopt, security policy, time to fix past advisories, signed releases or provenance; triage findings with `dependency-vulnerability-triage` |
   | Licence | SPDX identifier from the package files at that version; compatibility with the project's licence and distribution; copyleft obligations. Unclear cases go to `license-compliance` and legal review |
   | Footprint | Transitive dependency count, install or bundle size, native components, supported platforms and runtime versions |
   | Lock-in | Replacement cost, proprietary formats, need for an abstraction layer |
   | Container images | Official or verified publisher, patch cadence of the tag line, size, scan result, digest available (`container-build`) |
   | Services only | SLA, pricing model and projected cost, data residency and privacy terms, authentication, rate limits, export and exit; model providers: `model-selection` for data terms and pinning |

4. **Gate.** Reject a candidate that is deprecated or archived, misses a must-have requirement, has an incompatible licence, or has a known critical or high vulnerability with no fixed release in the line you would adopt. Record each rejection with its evidence.
5. **Score** the remaining candidates against weighted criteria and recommend exactly one.
6. **Conditions** for adoption: exact version pin, wrapper interface where lock-in is high, owner, review date.
7. **If adopted:** add it with the lockfile updated, record the decision, and add it to the dependency inventory if the project keeps one.

## Maintenance signals
| Signal | How to check | Guidance (not a standard) |
|---|---|---|
| Release recency | The registry, or deps.dev: `https://api.deps.dev/v3/systems/<system>/packages/<name>` lists every version with `publishedAt` and `isDeprecated` (observed 2026-11-28) | A release within the last 12 months, or a stated reason a stable library needs none; deprecated: reject |
| Commit activity | OpenSSF Scorecard `Maintained`: the top score needs at least one commit per week over the previous 90 days, with partial credit for issue activity by collaborators; repositories younger than 90 days are not scored | Activity within the last 90 days; archived repository: reject |
| Issue responsiveness | The last 20 issues and pull requests: time to first maintainer response, share closed, open security reports | Median first response within 30 days |
| Maintainers and bus factor | Active maintainers with release rights; CHAOSS Contributor Absence Factor, formerly bus factor: the smallest number of contributors making 50% of contributions; Scorecard `Contributors`: the top score needs contributors from at least 3 organisations in the last 30 commits | At least 2 active maintainers or a backing organisation; a factor of 1 is a recorded risk |
| Adoption | Dependents and downloads (deps.dev, registry statistics); use by projects similar to ours | Compared between candidates; never decisive alone |
| Known vulnerabilities | OSV: `POST https://api.osv.dev/v1/query` with `{"package":{"name":"<name>","ecosystem":"<ecosystem>"},"version":"<version>"}`; Scorecard `Vulnerabilities` (uses OSV) | None critical or high in the adopted version |
| Security practice | Scorecard `Security-Policy`, `Signed-Releases`, `Code-Review`, `Pinned-Dependencies`, `Dependency-Update-Tool` | A security policy exists and releases are reviewed |
| Licence | The licence file at the adopted version; Scorecard `License` only detects that a licence file exists | Compatible, or escalated to `license-compliance` |

Scorecard results are precomputed for many repositories at `https://api.scorecard.dev/projects/github.com/<org>/<repo>`; otherwise run `scorecard --repo=github.com/<org>/<repo>` with a GitHub token taken from the environment, never printed. Each check scores 0 to 10; read the checks that matter here, not only the aggregate (github.com/ossf/scorecard, README and docs/checks.md, accessed 2026-11-28). Contributor Absence Factor: chaoss.community/kb/metric-contributor-absence-factor, accessed 2026-11-28.

## Output
| Criterion (weight) | Candidate A | Candidate B | Candidate C |
|---|---|---|---|

Maintenance signals per candidate, with the value, the source URL, and the date. Then the decision:

```markdown
**Decision (<YYYY-MM-DD>, <decider>):** <candidate>@<exact version> — <one-sentence reason>
**Requirements met:** <must-haves, each with its evidence>
**Rejected:** <candidate — reason>, one line each
**Conditions:** <pin, wrapper, owner, review date>
**Evidence:** <URL — access date>, one line each
```

## Quality checklist
- [ ] Requirements were written before the candidates were compared; "do without" or the standard library was considered.
- [ ] At least two real candidates were compared; none was chosen by popularity alone.
- [ ] Every maintenance signal has a value, a live source, and a date; thresholds are labelled as guidance.
- [ ] Deprecated, archived, and critically vulnerable candidates were rejected, or the exception is recorded with its reason.
- [ ] Licence compatibility is confirmed or escalated.
- [ ] The recommended version is pinned exactly, and the decision is recorded with the rejected candidates and their reasons.

## Pitfalls
- Choosing by popularity alone, or adopting a large framework for one function that the standard library or a few lines of owned code would cover.
- Reading only the Scorecard aggregate: a high total can hide a `Maintained` score of 0.
- Ignoring transitive dependencies and their licences.
- Floating versions or `latest` tags.
