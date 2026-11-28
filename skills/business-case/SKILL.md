---
name: business-case
description: Build a business case — alternatives including do nothing, sourced costs and benefits, NPV, ROI, payback, sensitivity, and one recommendation with the funding ask. Use when a change needs funding or approval, or to compare options on value.
---

# Business case

## Rules
- At least three alternatives: do nothing (status quo, the baseline), do minimum, and one or more full options (for example build, buy, partner, outsource). Do nothing is rarely free: cost its trend (rising maintenance, incidents, lost revenue, compliance exposure).
- Measure every option incrementally against do nothing. Exclude sunk costs.
- Every input cites a source (document, quote, price page with URL and date, data extract) or is labelled **Assumption:** with an owner who can confirm it. Never invent a figure.
- Financial parameters come from finance: discount rate (hurdle rate or cost of capital), horizon, currency, tax, inflation, and capitalisation policy. If one is missing, ask; never pick one silently. While waiting, NPV may be shown across a range of rates labelled illustrative.
- Internal labour stays in person-days or FTE. Monetise it only with loaded rates the orchestrator supplies and allows in the output; otherwise compute the metrics on cash items and state that they exclude internal effort of N person-days.
- Separate hard benefits (cash in or cash not spent) from soft ones (productivity, experience, risk). Hours saved become cash only when they avoid hiring, overtime, or contractor spend, or are redeployed to measured revenue work.
- One timing convention for the whole case: year 0 = start, flows at the end of each period unless stated. Nominal flows with a nominal rate, real flows with a real rate.
- Show every formula and input so finance can re-run the model.

## Formulas
| Metric | Formula | Notes |
|---|---|---|
| Net cash flow | CF_t = benefits_t − costs_t, incremental to do nothing | t = 0 … n |
| NPV | Σ_{t=0..n} CF_t ÷ (1 + r)^t | r = discount rate per period; NPV > 0 creates value at that rate |
| ROI | (total benefits − total costs) ÷ total costs × 100% | State the horizon and whether undiscounted or on present values |
| Simple payback | A + abs(C_A) ÷ CF_(A+1) | A = last period with negative cumulative cash flow; C_A = cumulative cash flow at end of A; CF_(A+1) = cash flow of the next period |
| Discounted payback | Same formula on discounted cash flows | Not reached within the horizon → say so |
| Benefit-cost ratio | PV(benefits) ÷ PV(costs) | > 1 means benefits exceed costs in present value |
| IRR | r at which NPV = 0 | Only when asked; ambiguous when cash-flow signs change more than once; never rank exclusive options by IRR alone |
| Break-even value | Value of one driver at which NPV = 0, others unchanged | Distance from the base value is the margin of safety |

Spreadsheet trap: `NPV(rate, values)` in Excel and Google Sheets discounts the first value by one period. Use `NPV(r, CF1:CFn) + CF0`, or `XNPV` for dated flows.

## Procedure
1. **Frame.** Objective as a measurable outcome, the problem and its evidence, sponsor, decider, decision deadline, horizon, and constraints (budget ceiling, dates, policy). For public-sector or large programmes, use the business-case format the funding body or government requires; where none is set, a widely used structure is the Five Case Model from HM Treasury's Green Book (strategic, economic, commercial, financial, management).
2. **Options.** Generate a long list across scope, solution, delivery route, timing, and funding; discard each with a stated reason; short-list at least three, including do nothing and do minimum. Use `competitive-analysis` for market options.
3. **Costs** per option per year: one-time (purchase, implementation, migration, training, contingency) and recurring (licences, run cost from `solution-cost-model`, support, maintenance), plus exit and decommissioning. Internal effort in person-days. CAPEX or OPEX per finance policy.
4. **Benefits** per option per year: revenue, cost reduction, cost avoidance, risk reduction (expected loss avoided = likelihood × impact, from `risk-assessment`), productivity (hours, then FTE), compliance. Each with baseline, driver, source, ramp-up, and hard or soft label.
5. **Cash flows and metrics.** Fill the cash-flow table per option; compute NPV, ROI, simple and discounted payback; totals must reconcile with the line items.
6. **Sensitivity.** Vary each key driver one at a time across the range its source supports (±20% as a default when none is given); rank by NPV swing; compute break-even values for the top three drivers; run low, expected, and high scenarios. State whether the recommendation survives the pessimistic case.
7. **Risks and non-financial factors.** Top risks per option (`risk-assessment`); strategic fit, reversibility, time to value, dependencies, compliance — weighted when they decide the choice (`decision-record`).
8. **Recommend** exactly one option with its reason, the condition that would change it, and the ask: amount per year, one-time versus recurring, effort in person-days.
9. **Benefit realisation.** Per benefit: metric, baseline with source and date, target, measurement date, owner.
10. **Validate and record.** Finance confirms parameters and figures; the decision is recorded with `decision-record`.

## Output
Use [business-case-template.md](business-case-template.md).

## Quality checklist
- [ ] At least three alternatives, including do nothing and do minimum; none is a straw man.
- [ ] Every figure cites a source or is labelled an assumption with an owner.
- [ ] Cash flows are incremental to do nothing; sunk costs are excluded.
- [ ] NPV, ROI, and payback show formula, rate, horizon, and timing convention; totals reconcile.
- [ ] Labour is in person-days or FTE unless rates were supplied and allowed; each metric states what it excludes.
- [ ] Sensitivity names the top drivers and their break-even values, and says whether the recommendation holds in the pessimistic case.
- [ ] Hard and soft benefits are separated; every benefit has a metric, an owner, and a measurement date.
- [ ] Exactly one Recommendation, with the funding ask.

## Pitfalls
- Counting hours saved as cash.
- Modelling do nothing at zero cost, which flatters every other option.
- Benefits from day one and costs without contingency — model ramp-up and add contingency explicitly.
