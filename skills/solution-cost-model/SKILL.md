---
name: solution-cost-model
description: Estimate a solution's run cost and total cost of ownership — components, usage drivers, verified prices, low to high scenarios, unit economics, and cost levers. Use when proposing a budget, comparing options by cost, or preparing a business case.
---

# Solution cost model

## Rules
- Unit prices come from the provider's live pricing page or calculator, cited with region, currency, and retrieval date. Use list prices unless the orchestrator supplies contract prices.
- Keep unit prices at the provider's precision (often up to six decimals); round computed amounts to two decimals with a comma thousands separator and a period decimal mark (`12,345.67 USD`). Always show the currency code.
- Show every formula so the model can be re-run.
- Labour appears as person-days or FTE. Convert it to money only when the orchestrator supplies rates and confirms the output may contain them.
- Monthly hours: state the convention used (730 hours per month is the common cloud convention).

## Procedure
1. **Scope and horizon.** Monthly run cost and one-to-three-year total cost of ownership; environments included (production, staging, development).
2. **Inventory components:** compute, storage (by tier), databases, network egress and inter-zone traffic, load balancers, managed services, licences and SaaS seats, observability (logs, metrics, traces), backups and snapshots, support plans, security services. Include model API tokens and embeddings (cost per request: `model-selection`).
3. **Usage drivers** per component (requests, GB-months, hours, seats, users), linked to `system-sizing` where available, with growth assumptions.
4. **Unit prices.** Look up live; record source, region, date. Note free tiers and tiered pricing.
5. **Compute** monthly cost per component = quantity × unit price; then totals per environment and per scenario (low, expected, high).
6. **One-time vs recurring.** Migration, setup, licences, and build effort (person-days) separately from monthly run cost.
7. **Unit economics.** Cost per transaction, per active user, or per customer — whichever the business tracks.
8. **Levers.** Commitments (savings plans, reserved capacity), right-sizing, ARM-based instances, storage tiering and lifecycle rules, autoscaling and scheduling non-production environments, log retention. Each lever with its saving, its commitment or risk, and its trade-off; mark one Recommendation. For an existing estate, derive levers from evidence with `cloud-cost-optimization`.
9. **Sensitivity.** The three drivers that move the total most.

## Output
| Component | Environment | Driver | Quantity | Unit price (source, region, date) | Monthly cost | Notes |
|---|---|---|---|---|---|---|

Then: totals by scenario; one-time costs; build effort in person-days; unit economics; levers; sensitivity; caveats (list vs contract price, currency, exchange rate source if converted). When the model feeds a funding decision, carry it into a `business-case`.
To explain an actual cost change between billing periods, use `variance-analysis`.

## Quality checklist
- [ ] Every unit price has a source, region, and date.
- [ ] Formulas are shown; totals reconcile with the line items.
- [ ] Egress, observability, backup, and non-production environments are included.
- [ ] Labour is in person-days unless money is explicitly allowed.
- [ ] Scenarios and the dominant drivers are stated.

## Pitfalls
- Forgetting data transfer, log volume, and snapshot growth — common sources of surprise bills.
- Mixing contract and list prices without saying so.
- Comparing options on run cost alone while ignoring build and operating effort.
