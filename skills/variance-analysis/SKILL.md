---
name: variance-analysis
description: Explain why cost or a metric moved between periods or versus budget — an exact bridge, FX, one-off, rate, usage, and mix effects, and evidenced causes. Use for month-over-month cost reviews, budget-versus-actual commentary, or finance close.
---

# Variance analysis

## Rules
- Compare like with like: same scope, cost basis, currency, and allocation keys. Restate the baseline when keys or scope changed, or show the change as its own driver.
- The bridge sums exactly: baseline + Σ drivers + unexplained = current, to the cent. Never hide a residual in another driver.
- A cause needs evidence: line items, resource IDs, usage metrics, change or deploy records, incidents, contract or price changes (provider price pages cited with date). Without evidence, label it **Hypothesis:** and say how to confirm it.
- Every material driver has an owner and two labels: expected or unexpected, one-off or recurring. Recurring drivers feed `forecasting`.
- Materiality comes from finance. If none is given, propose one labelled **Proposed:** (for example explain drivers that together cover at least 80% of the absolute change, plus any single driver above 10% of it).
- Change % is on the baseline. When the baseline is zero or near zero, report the absolute change and "n/a" for %. Differences between percentages are in percentage points.
- Amounts to two decimals with a comma thousands separator and a period decimal mark and the currency code (`12,345.67 USD`); FX rates with source and date.

## Decomposition
Peel effects in this order and state it; the order decides where interaction terms land. Notation: cost = q × p in source currency; fx = rate to the reporting currency; k = days₁ ÷ days₀; R = recurring cost (total minus one-offs).

| Order | Effect | Formula (reporting currency) | Notes |
|---|---|---|---|
| 1 | FX | cost₁ × (fx₁ − fx₀) | Later effects are at constant currency (× fx₀), per source currency |
| 2 | One-off | (one-off₁ − one-off₀) × fx₀ | Purchases, credits, adjustments, refunds; FOCUS charge categories help find them |
| 3 | Calendar | (k − 1) × R₀ × fx₀ | Months differ in length; later baseline values use q₀ × k; skip when day counts match |
| 4 | New items | cost₁ of items absent in the baseline × fx₀ | New services, SKUs, accounts, or customers |
| 5 | Removed items | − k × cost₀ of items absent now × fx₀ | Decommissioned or migrated |
| 6 | Rate (price) | Σ q₁ × (p₁ − p₀) × fx₀, continuing items | Includes discount and commitment changes on the effective basis |
| 7 | Usage (volume) | (Q₁ − Q₀) × Σ s₀ × p₀ × fx₀ | Q = total quantity in a common unit (baseline × k); s = item share of Q |
| 8 | Mix | Q₁ × Σ (s₁ − s₀) × p₀ × fx₀ | Only when items share a unit (for example normalised instance hours) |

The eight effects sum exactly to current − baseline in the reporting currency. Without a common unit, drop mix and use per item: rate = (p₁ − p₀) × q₁ × fx₀, usage = (q₁ − k × q₀) × p₀ × fx₀. Verify the sum with a script saved in `.cache/<YYYYMMDD>_<topic>/`.

## Procedure
1. **Frame.** Metric, the two periods or actual versus budget, scope, cost basis, currency, materiality, audience.
2. **Make comparable.** Check both periods (`data-quality-check`), tie each to its source (`data-reconciliation`), and restate the baseline for key or scope changes.
3. **Total change** and change per dimension (service, account, business unit, SKU); find where the change concentrates.
4. **Decompose** in the stated order; compute every effect at full precision, round at presentation.
5. **Rank** drivers by absolute amount and apply materiality.
6. **Evidence.** For each material driver, drill to line items and resource IDs; correlate with change and deploy records, launches, incidents, migrations, price and contract changes; confirm with the owner.
7. **Classify** each driver (expected or unexpected, one-off or recurring) and state its effect on next period's forecast.
8. **Write commentary**: one sentence per driver — amount, cause, evidence, owner, recurring or not. Visualise as a waterfall (`dashboard-design`).

## Output
1. Bridge:

   | Step | Driver | Amount | % of change | Cause (evidence) | Owner | Type |
   |---|---|---|---|---|---|---|
   | Baseline | Period, basis, currency | | | Source and extraction time | | |
   | … | | | | | | |
   | Unexplained | | | | Why it remains | | |
   | Current | | | | Source and extraction time | | |

2. Commentary, one sentence per material driver.
3. Open items (unconfirmed causes, unexpected recurring drivers) with options and one Recommendation.

## Quality checklist
- [ ] Periods are comparable or restated; day counts and key changes are handled.
- [ ] The bridge sums exactly; any unexplained residual is shown and below materiality or escalated.
- [ ] Decomposition order and formulas are stated.
- [ ] Every material driver has evidence, an owner, and a type; unproven causes are labelled hypotheses.
- [ ] Recurring drivers are carried into the forecast.

## Pitfalls
- Explaining the change with the largest line ("compute went up") instead of its cause (which workload, why, since when).
- Ignoring calendar and FX effects, so a 31-day month or a weaker currency reads as growth.
- Stopping at the first plausible story without checking that the amounts add up.
