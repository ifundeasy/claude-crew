---
name: data-reconciliation
description: Reconcile figures to their source of truth — tie checks, preset tolerances, every difference classified with evidence, no plug figures. Use before publishing a figure, at month-end close, or when reports, dashboards, and invoices disagree.
---

# Data reconciliation

## Rules
- Every published figure traces to a named source: system, query or file, extraction time, and filters.
- Agree the source of truth with finance before comparing. Default order: ledger or invoice, then billing export, then tools and dashboards.
- Set tolerances before comparing, per check, as an absolute amount and a share of the control total. Tolerances come from finance; if none is given, propose them labelled **Proposed:** (for example 0.01 per rounded line, and 0.5% of the control total for known timing differences) and mark the result provisional.
- Never force a tie. No plug figures; an unexplained difference stays visible and is escalated.
- Compute at full precision and round once, at presentation. When rounded parts must sum to a rounded total, assign the remainder by the largest-remainder method and say so.
- Convert currencies at the rate type finance specifies (for example month-end or monthly average) from a named source; record rate, source, and date.
- Read-only on both sides. Save every query and script in `.cache/<YYYYMMDD>_<topic>/` so the reconciliation can be re-run.

## Checks
| Check | How | Pass when |
|---|---|---|
| Row count | Source rows versus loaded rows, per day or partition | Equal |
| Period coverage | Every day (or hour) of the period present, none outside it | Complete |
| Duplicates | Distinct key count versus row count; re-delivered files | Equal |
| Control total | Σ amount per currency, source versus report | Within tolerance |
| Sum of parts | Σ breakdown = total, for every dimension shown | Exact after the rounding rule |
| Cross-foot | Row totals and column totals reach the same grand total | Exact |
| Invoice tie | Export billed cost + tax + credits + other invoice lines = invoice amount | Within tolerance |
| Basis bridge | Billed total versus effective total, bridged by purchases billed in the period and amortisation recognised in it | Every difference explained |
| FX | Converted amount = source amount × stated rate | Exact after rounding |
| Restatement | Last period's figure now versus as published | Difference explained |

## Difference classes
| Class | Typical cause | Treatment |
|---|---|---|
| Timing | Data lag, late charges, usage date versus invoice date, cut-off | Show with expected reversal date; re-check after it |
| Rounding | Rounding per line versus on the total | Within tolerance; document the rule |
| FX | Different rate type, source, or date | Re-convert at the agreed rate |
| Scope | Accounts, services, tax, credits, marketplace, or support on one side only | Align scope, then re-tie |
| Basis | Billed versus effective; list versus contracted | Bridge between the bases |
| Data error | Duplicates, missing partitions, wrong join or filter | Fix the query, re-run, record the fix |
| Unexplained | Not yet known | Escalate with options and one Recommendation |

## Procedure
1. **Define** the figure, its period and time zone, currency, cost basis, and the two (or more) sources; name the source of truth.
2. **Extract** each side reproducibly: query or file, extraction time, filters, row count.
3. **Align** scope, period boundaries, basis, and currency; list every alignment adjustment.
4. **Run the checks**, top-down: grand total, then per dimension (provider, account, service, business unit), then lines.
5. **Classify** each difference with evidence; quantify it; fix data errors and re-run.
6. **Decide:** reconciled (unexplained within tolerance), reconciled with items (timing differences listed with reversal dates), or not reconciled (escalate).
7. **Record** the reconciliation statement and who confirmed it; keep it with the published figure. The published deliverable is then gated with `deliverable-qa`.

## Output
1. Reconciliation statement:

   | Line | Amount | Evidence |
   |---|---|---|
   | Figure A (source, extraction time) | | |
   | ± Each classified difference | | Cause and evidence |
   | = Figure B (source, extraction time) | | |
   | Unexplained | | Within tolerance or escalated |

2. Check results: check | result | tolerance | pass or fail | evidence.
3. Verdict, confirmer, date, and open items with options and one Recommendation.

## Quality checklist
- [ ] Both sides are named, timestamped, and reproducible.
- [ ] Tolerances were set before comparing and are sourced or labelled proposed.
- [ ] Every difference is classified with evidence; none is plugged.
- [ ] Sum-of-parts and cross-foot checks pass for every published table.
- [ ] FX conversions show rate, source, and date.
- [ ] The verdict and its confirmer are recorded.

## Pitfalls
- Reconciling totals only: offsetting errors cancel out in the total and reappear per business unit.
- Comparing a mid-month extract with a final invoice and calling the gap an error.
- Rounding each line and then summing, so the published table never adds up.
