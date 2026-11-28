---
name: cloud-cost-analysis
description: Analyse cloud and SaaS cost from billing exports — breakdowns, tag coverage, unit cost, commitments, anomalies, in FinOps terms. Use when asked where cloud money goes, why a bill is high, how well costs are tagged, or which spend is anomalous.
---

# Cloud cost analysis

## Rules
- Name the cost basis of every figure and never mix bases in one table. FOCUS 1.4 terms (focus.finops.org, accessed 2026-11-28): **Billed Cost** — the cost as invoiced in a billing period; **Effective Cost** — the cost recognised in a charge period, with prepayments amortised and negotiated and commitment discounts applied; **List Cost** — list unit price × pricing quantity. Provider exports name these differently; record the column mapping used.
- Prefer a FOCUS export where the provider offers one; otherwise the native billing export. Tie the export total to the invoice before analysing (`data-reconciliation`).
- Split by charge category (FOCUS: Usage, Purchase, Tax, Credit, Adjustment). Report credits, tax, refunds, support fees, and marketplace charges as their own lines; never net them silently into usage.
- State the period, its time zone, and the extraction time. Current-period data is incomplete and can be restated: label month-to-date figures **Provisional**.
- Measure coverage by cost, not by resource count.
- Amounts to two decimals with a comma thousands separator and a period decimal mark and an ISO 4217 currency code (`12,345.67 USD`); unit prices at the provider's precision; FX rate, source, and date for every conversion.
- Some billing APIs charge per request (AWS Cost Explorer API: 0.01 USD per request, aws.amazon.com/aws-cost-management/aws-cost-explorer/pricing, accessed 2026-11-28). Prefer exports; state the expected request count before scripting API reads.
- Analysis only. Optimisation candidates are listed with evidence and an **Estimate:** of monthly impact; resource changes and commitment purchases go to the orchestrator.

## FinOps context
FinOps Framework (finops.org/framework, accessed 2026-11-28): phases Inform, Optimize, Operate. This skill covers the domain Understand Usage & Cost (capabilities Data Ingestion, Allocation, Reporting & Analytics, Anomaly Management) and the Unit Economics capability of the domain Quantify Business Value. Allocation rules live in `cost-allocation`; forecasts in `forecasting`.

## Metrics
| Metric | Formula | Notes |
|---|---|---|
| Total cost | Σ cost on the stated basis | Per charge category, then total |
| Unallocated cost share | unallocated effective cost ÷ total effective cost × 100% | FinOps Allocation KPI; the complement is allocation coverage |
| Tag compliance | cost of resources carrying every required tag with an allowed value ÷ total taggable cost × 100% | Invalid values count as missing; untaggable charges listed separately |
| Unit cost | cost of the scope ÷ driver volume, same period and scope | Driver from a system of record (requests, customers, GB stored); FinOps Unit Economics |
| Commitment coverage | eligible usage covered by commitment discounts ÷ total eligible usage × 100% | By cost or by normalised hours; state which |
| Commitment utilisation | commitment used ÷ commitment purchased × 100% | Unused commitment is waste; list commitments expiring within 90 days |
| Concentration | share of total from the top 10 services or accounts | Shows where analysis effort pays |
| Anomaly cost share | cost of confirmed anomalies ÷ total cost × 100% | FinOps example bands < 2% / 2–7% / > 7% are adjustable guidance, not a standard |

## Procedure
1. **Frame.** Question, audience, providers and SaaS in scope, accounts, period and time zone, cost basis, reporting currency.
2. **Collect** read-only: exports or queries, invoice totals, tag policy (required keys, allowed values), account-to-owner map, driver data. Save every query and script in `.cache/<YYYYMMDD>_<topic>/` with extraction time, filters, and row counts.
3. **Check** the data (`data-quality-check`) and tie the export to the invoice (`data-reconciliation`). Do not analyse an untied dataset without a stated caveat.
4. **Break down** by charge category, service category and service, account, region, environment, and business unit. Show the top N plus "other"; give each row its share of total and change against the previous period.
5. **Coverage.** Compute unallocated share and tag compliance; list the largest unallocated or non-compliant cost by account and service, each with an owner.
6. **Unit cost.** Agree the driver and its owner; compute the trend over at least three periods; check the driver data with the same rigour as the cost data.
7. **Commitments.** Coverage, utilisation, and expiry dates per commitment type.
8. **Anomalies.** Baseline per scope (service × account): trailing 28-day median of daily cost for the same weekday. Flag days above the agreed threshold; when none is agreed, propose one labelled **Proposed:** (for example > 20% above baseline and above an absolute floor finance confirms) and tune it from false positives. For each anomaly: start date, scope, expected, actual, excess, cause from line items and change records, owner, status (expected, investigating, resolved).
9. **Explain** material movements with `variance-analysis`; present with `dashboard-design` when a recurring view is needed.
   Turn optimisation candidates into priced proposals (rightsizing, commitments, storage tiers, scheduling) with `cloud-cost-optimization`.

## Output
1. Scope line: providers, accounts, period and time zone, cost basis, currency, extraction time, tie result.
2. Breakdown:

   | Dimension value | This period | Previous | Change | Change % | Share of total | Owner |
   |---|---|---|---|---|---|---|

3. Coverage: unallocated share, tag compliance, top gaps with owners.
4. Unit costs: driver | cost | volume | unit cost | trend.
5. Anomalies: # | start | scope | expected | actual | excess | cause (evidence) | owner | status.
6. Optimisation candidates (evidence, **Estimate:** of impact) and open items with options and one Recommendation.

## Quality checklist
- [ ] Every table states its cost basis, period, time zone, and currency; bases are not mixed.
- [ ] The export total ties to the invoice, or the difference is shown and classified.
- [ ] Credits, tax, purchases, and adjustments are separate from usage.
- [ ] Coverage is measured by cost; every gap has an owner.
- [ ] Unit cost uses the same scope and period for numerator and denominator.
- [ ] Every anomaly has evidence, an owner, and a status; thresholds are agreed or labelled proposed.
- [ ] Queries and scripts are saved and reproducible.

## Pitfalls
- Comparing billed cost in one period with amortised cost in another; an upfront commitment purchase then looks like a spike.
- Treating month-to-date data as final: late charges and restatements arrive after period end.
- Counting tagged resources instead of tagged cost — many small tagged resources can hide a few large untagged ones.
