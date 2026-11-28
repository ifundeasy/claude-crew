---
name: data-quality-check
description: Check whether a dataset is fit for use — grain, keys, profile, executable rules for completeness, validity, and consistency, impact-rated failures, and a verdict. Use before analysis, reconciliation, or dashboards, or when numbers look wrong.
---

# Data quality check

## Rules
- Check before analysing. End with a verdict: **fit for use**, **fit with caveats** (listed), or **not fit** (blocking issues).
- Every rule is explicit and executable. Save the script or query and its output in `.cache/<YYYYMMDD>_<topic>/`.
- Measure impact in the units of the question: share of cost, of revenue, or of events affected, not only rows.
- Never fix the source. Correct in the analysis layer with documented transformations, or report the issue to the data owner.
- Negative amounts are not automatically invalid: credits, refunds, and adjustments are negative by design.
- Read-only. Work on copies; do not read personal-data columns the question does not need.

## Dimensions
DAMA UK, *The Six Primary Dimensions for Data Quality Assessment* (2013; dqglobal.com/wp-content/uploads/2013/11/DAMA-UK-DQ-Dimensions-White-Paper-R37.pdf, accessed 2026-11-28).

| Dimension | Question | Example checks for cost and usage data |
|---|---|---|
| Completeness | Is everything there? | Every day of the period present; rows per day versus trailing median; required fields non-null (date, account, service, cost, currency); required tags present |
| Uniqueness | Is each fact recorded once? | Line-item key unique; the same file delivered twice; overlapping export versions for one period |
| Timeliness | Is it current enough? | Latest charge date versus now; measured lag; provisional versus final periods |
| Validity | Does it follow the rules? | Types; ISO 8601 dates; ISO 4217 currency codes; allowed tag values; charge category in the allowed set |
| Accuracy | Does it match reality? | Export total versus invoice (`data-reconciliation`); sample lines re-priced from quantity × unit price |
| Consistency | Does it agree with itself and other sources? | Cost = quantity × unit price within rounding; one currency per sum; stable account names; same total in two tools |

## Procedure
1. **Scope.** Dataset, the question it serves, grain (what one row is), key, and expected volume.
2. **Profile.** Rows, columns, types, null rate, distinct count, minimum and maximum, date span, currencies. Example (SQL; adapt column names):

   ```sql
   SELECT CAST(charge_period_start AS DATE) AS day,
          COUNT(*) AS row_count,
          COUNT(DISTINCT line_item_id) AS distinct_keys,
          SUM(effective_cost) AS cost,
          COUNT(DISTINCT billing_currency) AS currencies
   FROM cost_export
   GROUP BY 1
   ORDER BY 1;
   ```

3. **Run the rules** per dimension; record failing rows, failing share, failing amount, and up to five sample keys (no personal data).
4. **Rate severity** by impact on the answer: **blocking** (changes the answer beyond the agreed tolerance), **caveat** (visible but does not change the conclusion), **cosmetic**.
5. **Verdict and actions.** Per issue: workaround in the analysis layer, owner of the source fix, and target date; blocking issues get options and one Recommendation.

## Output
| # | Dimension | Rule | Failing rows | Failing amount | Share | Severity | Action and owner |
|---|---|---|---|---|---|---|---|

Then: profile summary, verdict, and the caveats that must travel with any figure built on this data.

## Quality checklist
- [ ] Grain, key, and expected volume are stated.
- [ ] All six dimensions were considered; skipped ones say why.
- [ ] Failures are measured in the units of the question, not only rows.
- [ ] Rules and outputs are saved and re-runnable.
- [ ] The verdict is explicit and blocking issues have owners.

## Pitfalls
- Checking only nulls and calling the data clean while a whole day or account is missing.
- Deduplicating on the wrong key, which deletes legitimate repeated charges.
- Treating the latest day as a drop in spend when it is only incomplete.
