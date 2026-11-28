---
name: forecasting
description: Forecast cost or usage to month, quarter, or year end from actuals — one-offs separated, a fitted method, a low/expected/high range, and budget breach date. Use when asked where spend will land, if a budget will be breached, or to update a forecast.
---

# Forecasting

## Rules
- A forecast is a range with a method, a cut-off date, and an as-of date. Never publish a single unlabelled number.
- Use complete days only. Billing data lags and the latest days are partial; measure the lag with `data-quality-check` and state the cut-off.
- Project only recurring usage by rate or trend. Add one-off and scheduled charges explicitly: monthly fees, support charges calculated on the month's spend, commitment and SaaS purchases or renewals, tax.
- Planned changes (launches, migrations, decommissions, price changes, commitment purchases) enter as adjustments with an owner, a date, and an amount, not hidden in the rate.
- Forecast on the same cost basis and currency as the budget it is compared with.
- Track accuracy. FinOps Forecast Accuracy Rate = (forecast − actual) ÷ forecast (FinOps Framework, Forecasting capability, finops.org, accessed 2026-11-28); the acceptable variance is set by the organisation, not by the framework.
- Label every forecast figure **Estimate:** or **Forecast:**; actuals and forecast are never summed without saying so.

## Methods
| Method | Formula | Use when | Weakness |
|---|---|---|---|
| Run rate | EOM = MTD + mean daily cost of the last N complete days × remaining days | Stable spend; N = 7 smooths weekly cycles | Misses weekday patterns and step changes |
| Day-of-week run rate | EOM = MTD + Σ over remaining days of the mean cost of the same weekday in the last 4 weeks | Clear weekday/weekend pattern | Needs at least 4 weeks of history |
| Trend | Fit daily recurring cost over the last 60–90 days (linear or constant growth rate); project | Steady growth or decline | Breaks on step changes; check residuals |
| Seasonal index | Projection × same-period index from at least 12 months of history | Known seasonality (month-end batch, peak season) | Needs history; structural change invalidates it |
| Driver-based | Unit cost × forecast driver volume (`cloud-cost-analysis`) | Stable unit cost and an owned driver forecast | Only as good as the driver forecast |

## Range
- Preferred: apply the distribution of past forecast errors at the same day of the period (for example the 10th and 90th percentile errors on day 20) to the expected value. State the percentiles and the number of past periods.
- Without error history: run the method with the lowest and highest daily mean over recent windows, plus known adjustment uncertainty. Label the range method-based.
- Before day 7 of a month the range is wide; say so rather than narrowing it artificially.

## Procedure
1. **Frame.** Metric, scope, period end, cost basis, currency, budget for comparison, as-of date.
2. **Data.** Daily actuals for the current period and at least 3 previous periods (13 months when seasonality matters); check quality and freshness; set the cut-off at the last complete day.
3. **Separate** one-off and scheduled items from history and from month-to-date.
4. **Choose the method** by history length and pattern; compute the expected value of recurring usage.
5. **Add** scheduled charges and planned-change adjustments, each with source and owner.
6. **Range** from past error or method spread.
7. **Compare to budget:** variance, and the breach date at the expected rate (the day cumulative actual plus projection reaches the budget). Breach risk → options and one Recommendation.
8. **Record** the forecast with its as-of date; at period end, compute accuracy for each forecast made and feed the error into the next range.

Example (illustrative): MTD to 2026-11-20 (20 complete days) 41,320.00 USD; last 7 days' daily mean 2,150.00 (range 1,980.00–2,310.00); 10 days remain; scheduled support fee **Estimate:** 3,000.00. Expected 41,320.00 + 21,500.00 + 3,000.00 = 65,820.00 USD; range 64,120.00–67,420.00 USD.

## Output
1. Forecast:

   | Item | Amount | Method and source |
   |---|---|---|
   | Actual to cut-off (YYYY-MM-DD, complete days) | | |
   | Projected recurring (remaining days) | | |
   | Scheduled and one-off charges | | |
   | Planned-change adjustments | | |
   | Forecast: low / expected / high | | |
   | Budget; variance; breach date at expected | | |

2. Accuracy history: period | forecast as of | forecast | actual | error %.
3. Assumptions and open items with options and one Recommendation.

## Quality checklist
- [ ] Cut-off, as-of date, method, basis, and currency are stated.
- [ ] One-off and scheduled charges are separated from the projected rate.
- [ ] Planned changes are explicit adjustments with owners.
- [ ] The range method is stated; an early-period range is not artificially narrow.
- [ ] Budget comparison includes variance and breach date.
- [ ] Past forecasts are compared with actuals.

## Pitfalls
- Projecting the partial last day, or a day containing a one-off purchase, across the rest of the month.
- Using the calendar-month average when weekends cost much less than weekdays.
- Silently "improving" the forecast toward the budget; the forecast states where spend will land, not where it should.
