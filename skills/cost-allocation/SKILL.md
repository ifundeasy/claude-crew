---
name: cost-allocation
description: Allocate cloud, SaaS, and shared technology costs to business units and products as showback or chargeback — shared-cost keys, unallocated cost shown, COGS/OPEX split, and a tie check. Use when splitting a shared bill or asking what a unit costs.
---

# Cost allocation

## Rules
- **Showback** reports costs to the teams that drive them; **chargeback** sends them to official accounting budgets. Every FinOps practice needs showback; chargeback depends on accounting policy (FinOps Framework, Invoicing & Chargeback capability, finops.org, accessed 2026-11-28). Chargeback needs finance's approval of the model.
- Allocation is complete: Σ allocated + unallocated = source total, to the cent, per currency. Unallocated cost is its own line with an owner to fix it, never spread silently.
- Every allocated line records the rule that allocated it, so any figure can be audited.
- Keys are agreed before the period closes, documented in a key register, and changed only by a recorded decision (`decision-record`) with an effective date. A key change restates the comparison period or is shown as a separate variance driver.
- Allocate effective (amortised) cost unless finance specifies otherwise, so upfront purchases and commitment discounts land with the consumers; bridge back to billed cost for the invoice.
- Credits and discounts follow the cost they apply to; tax follows finance's policy.
- COGS, OPEX, and any capitalisation are finance's decisions. Propose a classification per line from documented rules; list ambiguous lines for finance.
- Allocate to teams, products, and cost centres, never to individuals.

## Allocation hierarchy
Apply in order; the first rule that matches wins.

| Order | Rule | Example |
|---|---|---|
| 1 | Account, subscription, or project ownership | Account `prod-payments` → Payments BU |
| 2 | Resource tag or label | `cost-center=CC-1234` |
| 3 | Mapping rule | Service-to-owner map, name pattern, cluster namespace |
| 4 | Shared-cost key | Support plan split by each BU's direct cost |
| 5 | Unallocated | Remaining cost, reported with owner to fix |

## Shared-cost methods
The FinOps Allocation capability names proportional, fixed, and even-split distribution, often mixed (finops.org/framework/capabilities/allocation, accessed 2026-11-28).

| Method | Share of a pool | Use when | Trade-off |
|---|---|---|---|
| Proportional | consumer's driver ÷ Σ drivers (direct cost, requests, vCPU-hours, GB) | Cost scales with use and the driver is measured | Fairest; shares move when other consumers change |
| Fixed | Agreed percentages, reviewed on a set date | No reliable driver; stable consumers | Simple and predictable; drifts from reality |
| Even split | pool ÷ number of consumers | Small, truly common cost | Easy; unfair under uneven use |
| Held centrally | Not allocated; funded by a central budget | Pool is small or contested | No allocation effort; no accountability |

Example (proportional on direct cost): shared pool 12,000.00 USD; direct cost BU A 60,000.00, BU B 30,000.00, BU C 10,000.00 → A 7,200.00, B 3,600.00, C 1,200.00 USD.

## Procedure
1. **Model.** Showback or chargeback; target entities (BU, product, cost centre) and their source list; period; cost basis; currency; policy owner in finance.
2. **Inputs.** Billing export, account and owner map, tag policy, mapping rules, key register, finance's classification policy. Missing keys or policy → **[TO CONFIRM]** with an owner.
3. **Check and tie** the source (`data-quality-check`, `data-reconciliation`).
4. **Direct allocation** through the hierarchy; record the matched rule per line.
5. **Shared pools.** Identify them (support plans, shared networking, shared clusters, security and observability tooling, enterprise SaaS); choose a method and key per pool; compute.
6. **Classify** each allocated amount as COGS or OPEX by documented rule (for example production workloads serving customers versus development, test, and internal tools); list lines that need finance's decision.
7. **Round** at the end: compute at full precision, round to two decimals, and assign the rounding remainder by the largest-remainder method so parts sum to the total.
8. **Tie checks:** Σ business units = source total; COGS + OPEX = total; current shares versus previous period, with changes above the agreed threshold explained (`variance-analysis`).
9. **Review.** Owners validate their lines; log disputes with a decision date; restatements are dated and explained.
10. **Prepare** showback reports or chargeback files for finance; do not post or send them.

## Output
1. Allocation summary:

   | Business unit | Direct | Shared | Credits | Total allocated | Share % | COGS | OPEX | Change vs previous |
   |---|---|---|---|---|---|---|---|---|

2. Key register: pool | amount | method | key and driver source | owner | effective from.
3. Unallocated: amount, share of total, top contributors, owner, target date.
4. Tie checks with results, and lines awaiting finance's classification.

## Quality checklist
- [ ] Allocated plus unallocated equals the source total to the cent, per currency.
- [ ] Every line records the rule that allocated it.
- [ ] Every shared pool has a method, a key with a source, an owner, and an effective date.
- [ ] Cost basis is stated and bridged to billed cost.
- [ ] COGS and OPEX follow finance's policy; open lines are listed, not guessed.
- [ ] No allocation to individuals.

## Pitfalls
- Spreading unallocated cost across business units, which hides the tagging gap and removes the incentive to fix it.
- Changing a key mid-year without restating, so a business unit's "increase" is only a rule change.
- Proportional keys on direct cost that punish the teams with the best tagging.
