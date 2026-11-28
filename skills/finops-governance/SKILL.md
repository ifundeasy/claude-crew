---
name: finops-governance
description: Run the FinOps practice — operating model and personas, KPIs with formulas, budgets and guardrails, anomaly response, commitment cadence, cost policies, and a Crawl, Walk, Run maturity assessment. Use when setting up, assessing, or improving FinOps.
---

# FinOps governance

## Rules
- FinOps is a shared practice. The FinOps Foundation principles: teams need to collaborate; business value drives technology decisions; everyone takes ownership for their technology usage; FinOps data should be accessible, timely, and accurate; FinOps should be enabled centrally; take advantage of the variable cost model of the cloud (finops.org/framework, accessed 2026-11-28).
- Policies, targets, and RACI assignments are proposals until the accountable owner approves them. The analyst never changes budgets, alerts, tags, or commitments; it prepares them for the owner.
- Every KPI has a formula, a data source, a cost basis, an owner, an owner-set target, and a review cadence. Never invent a target or threshold; leave it **[TO CONFIRM]** with the owner.
- Prefer FOCUS-normalised billing data. FOCUS 1.4 is the current specification; providers publish versions 1.0 to 1.3 (focus.finops.org, accessed 2026-11-28). Record the version each source uses.
- Score maturity per capability from evidence, never from interviews alone.

## Framework map
FinOps Framework phases: Inform, Optimize, Operate. Domains and capabilities as published at finops.org/framework (accessed 2026-11-28; poster March 2026 v3), with the skill in this catalog that does the work:

| Domain | Capabilities | Skills |
|---|---|---|
| Understand Usage & Cost | Data Ingestion, Allocation, Reporting & Analytics, Anomaly Management | `data-quality-check`, `data-reconciliation`, `cost-allocation`, `cloud-cost-analysis`, `dashboard-design` |
| Quantify Business Value | Planning & Estimating, Forecasting, Budgeting, KPIs & Benchmarking, Unit Economics | `solution-cost-model`, `forecasting`, `budget-request`, `variance-analysis`, this skill (KPIs) |
| Optimize Usage & Cost | Architecting & Workload Placement, Usage Optimization, Rate Optimization, Licensing & SaaS, Sustainability | `solution-cost-model` (placement), `cloud-cost-optimization` (usage, rate, licence and SaaS savings), `idle-resource-detection` |
| Manage the FinOps Practice | Executive Strategy Alignment, FinOps Practice Operations, Governance, Policy & Risk, FinOps Education & Enablement, Invoicing & Chargeback, FinOps Assessment, Automation, Tools & Services, Intersecting Disciplines | This skill; `cost-allocation` for chargeback |

Personas: core — FinOps Practitioner, Engineering, Finance, Leadership, Procurement, Product; allied — ITAM, ITFM, ITSM, Security, Sustainability.

## KPIs
Targets come from the owner. State the cost basis (billed, effective, list) of every figure.

| KPI | Formula | Source |
|---|---|---|
| Allocation coverage | allocated cost ÷ total cost × 100% | `cloud-cost-analysis` (complement of unallocated share) |
| Commitment coverage | commitment-covered eligible usage cost ÷ total eligible usage cost × 100%, on-demand-equivalent basis | Provider commitment reports or FOCUS data |
| Commitment utilisation | used commitment ÷ purchased commitment × 100% | Provider commitment reports |
| Effective savings rate | (on-demand-equivalent cost − effective cost) ÷ on-demand-equivalent cost × 100% | Rate-optimisation data; state your tool's definition, since definitions vary |
| Forecast accuracy | as defined in `forecasting` | Forecast versus actual |
| Budget variance | (actual − budget) ÷ budget × 100%, explained with `variance-analysis` | Budget and actuals |
| Unit cost | cost of the scope ÷ driver volume, same period and scope | `cloud-cost-analysis` |
| Anomaly response | time from anomaly start to detection, and from detection to resolution | Anomaly records |

## Procedure
1. **Scope.** Technology categories in scope (public cloud, SaaS, AI, licences, data centre, others), the organisation's units, and the decision the work serves.
2. **Assess.** For each capability in scope: current practice, evidence (reports, policies, tools, records), owner, and maturity (Crawl, Walk, or Run) per the FinOps Foundation maturity model at finops.org; read its current criteria before scoring.
3. **Operating model.** Who runs the practice, a RACI per activity (tagging policy, budgets, anomaly response, commitment purchases, chargeback, SaaS renewals) across the personas, and a meeting cadence proposed for the owner's decision.
4. **Policies.** Draft only what the assessment shows is missing:
   - tagging and allocation, with required keys and the owner map;
   - budgets and alert thresholds, set by the budget owners;
   - an anomaly response runbook: detection, triage, owner, and closure;
   - commitment purchasing: coverage band, term, payment option, approval, and review cadence, using `cloud-cost-optimization` for the analysis;
   - SaaS and licence renewal reviews;
   - exceptions, each with an expiry.
5. **KPIs.** Choose the KPIs that serve the decision, define each with the table above, and specify the dashboard with `dashboard-design`.
6. **Roadmap.** Next maturity steps per capability, ranked by value and effort, with options and one Recommendation.

## Output
1. Maturity table: capability | evidence | owner | level | gap.
2. RACI table: activity | FinOps Practitioner | Engineering | Finance | Leadership | Procurement | Product.
3. Policy drafts, each with owner, approver, review date, and exception rule.
4. KPI table: KPI | formula | cost basis | source | owner | target ([TO CONFIRM]) | cadence.
5. Roadmap with options and one Recommendation.

## Quality checklist
- [ ] Every maturity score cites evidence.
- [ ] Every KPI has a formula, cost basis, source, owner, and an owner-set or [TO CONFIRM] target.
- [ ] Every policy is marked as a draft with its owner and approver.
- [ ] Framework terms match finops.org as accessed, with the access date.
- [ ] No budget, alert, tag, or commitment was changed.

## Pitfalls
- A FinOps team that owns every saving instead of enabling the engineers who own usage.
- KPIs without an owner or a target nobody agreed.
- Buying commitments before allocation and usage optimisation are under control.
