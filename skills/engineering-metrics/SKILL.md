---
name: engineering-metrics
description: Measure delivery performance and team health with DORA and flow metrics from git, CI, tracker, and incident data, as trends with caveats. Use to show how a team is performing, find bottlenecks, or back a status report or retrospective with numbers.
---

# Engineering metrics

## Rules
- Measure systems, not individuals. Never rank people by commits, lines changed, or story points.
- Every metric states its definition, source, period, and sample size.
- Report the median and the 85th percentile, and the trend against the previous period — not a single average.
- Pair every speed metric with a quality metric (deployment frequency with change failure rate).
- When comparing with published benchmark bands, cite the report and year; bands change between editions.

## Definitions
| Metric | Definition |
|---|---|
| Deployment frequency | Production deployments per period |
| Lead time for changes | First commit (or PR opened) → running in production |
| Change failure rate | Share of deployments causing a production failure that needs remediation |
| Time to restore | Production failure start → service restored |
| Cycle time | Work started → done |
| Throughput | Work items done per period |
| WIP | Items in progress at a point in time |
| Work-item age | Time an in-progress item has been open |
| Review time | PR opened → first review; PR opened → merged |
| PR size | Lines changed per merged PR |

## Procedure
1. **Agree the question** the numbers must answer.
2. **Identify sources** and confirm access: code host (PRs), CI/CD (deployments), tracker (items), incident log. Read-only.
3. **Extract reproducibly.** Save every command or query next to its output. Prefer the code host's or tracker's export for PR and item timestamps; git alone gives proxies. Useful git proxies:
   - Merges per ISO week: `git log --merges --since='<YYYY-MM-DD>' --format='%ad' --date=format:'%G-W%V' | sort | uniq -c`
   - Release tags over time: `git tag --list --sort=creatordate --format='%(creatordate:short) %(refname:short)'`
4. **Compute** median and p85 per metric for the period and the previous period.
5. **Find the bottleneck.** The stage with the largest wait time (waiting for review, for QA, for deploy). Correlate changes with events (holidays, incidents, team changes, process changes).
6. **State caveats:** data gaps, definition mismatches, small samples (n < 20), mixed work types.
7. **Recommend at most three actions**, each with the metric expected to move and by how much.

## Output
| Metric | Definition | This period (median / p85) | Previous | Trend | n | Source |
|---|---|---|---|---|---|---|

Then: bottleneck analysis, caveats, and up to three actions with options and one Recommendation.

## Quality checklist
- [ ] Every number has a definition, source, period, and n.
- [ ] Speed metrics are paired with quality metrics.
- [ ] No per-person ranking.
- [ ] Extraction commands are saved and reproducible.

## Pitfalls
- Goodhart's law: a metric used as a target stops measuring.
- Velocity treated as productivity; story points compared across teams.
- Averages hiding long tails.
