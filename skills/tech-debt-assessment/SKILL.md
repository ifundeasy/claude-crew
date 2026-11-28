---
name: tech-debt-assessment
description: Inventory, classify, and prioritise technical and design debt from repository evidence, with a repo-health scorecard and a pay-down policy. Use for repo-health audits, before quarterly planning, when delivery slows, or when asked what to fix first.
---

# Technical debt assessment

## Procedure
1. **Scope.** Repositories or services, time box, and the question to answer ("what slows us down most?", "what blocks the upgrade?").
2. **Collect signals** — read-only, record each command with its output:

   | Signal | How |
   |---|---|
   | Change hotspots | `git log --since='90 days ago' --name-only --format='' \| sort \| uniq -c \| sort -rn \| head -20` |
   | Size and complexity of hotspots | line counts; the language's complexity tool if already installed |
   | Dependency age and vulnerabilities | lockfiles; the ecosystem's audit tool if already installed; end-of-life runtimes and frameworks |
   | Test health | coverage report if present, flaky or skipped tests, test-to-code ratio in hotspots |
   | CI health | pipeline duration and failure rate from recent runs |
   | Debt markers | density of `TODO`, `FIXME`, `HACK`, `XXX` |
   | Documentation | missing README, runbooks, decision records, onboarding guide |
   | Incidents | postmortems or issues that cite the component |
   | Drift | conventions that differ between sibling repositories |

   Do not install tools to collect signals; list missing tools as a gap instead.
3. **Classify** each item: type (code, architecture, test, dependency, infrastructure, documentation, process) and origin (deliberate or inadvertent).
4. **Score.**
   - Impact 1–5: effect on delivery speed, reliability, security, or cost.
   - Interest 1–5: how fast it gets worse or how often it is touched.
   - Effort: S (≤ 2 person-days), M (≤ 5), L (≤ 15), XL (> 15).
   - Priority = impact × interest ÷ effort weight (S = 1, M = 2, L = 4, XL = 8).
5. **Prioritise.** Quick wins first. Security fixes and end-of-life deadlines go to the top regardless of score. XL items get a `decision-record`.
6. **Pay-down policy.** Options such as a fixed 15–20% of capacity per iteration, a dedicated hardening iteration, or fix-on-touch for hotspots; mark one Recommendation. Engineers carry out the pay-down with `refactoring`.

## Output
1. Debt register:

   | ID | Item | Evidence | Type | Impact | Interest | Effort | Priority | Proposed action | Owner |
   |---|---|---|---|---|---|---|---|---|---|

2. Top five items, each with the business consequence of leaving it.
3. Repo-health scorecard per repository with RAG for tests, dependencies, CI, documentation, and hotspots.
4. Pay-down policy options and one Recommendation.

## Quality checklist
- [ ] Every item cites evidence (command output or file).
- [ ] Impact is stated in delivery, reliability, security, or cost terms.
- [ ] Deadline-driven items (vulnerabilities, end of life) carry their dates.
- [ ] Missing tools and data are listed as gaps, not guessed.

## Pitfalls
- "Rewrite X" proposals without evidence.
- Treating style preferences as debt.
- Listing debt with no link to business impact, so it never gets prioritised.
