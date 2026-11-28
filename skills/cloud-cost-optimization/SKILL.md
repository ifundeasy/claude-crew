---
name: cloud-cost-optimization
description: Propose evidence-based cloud cost savings — rightsizing, modernisation, commitments, storage tiering, and scheduling — each with saving, risk, and effort, never applied. Use when asked how to reduce cloud spend, what to commit, or what to resize.
---

# Cloud cost optimisation

## Rules
- Proposals only. Resizing, scheduling, lifecycle rules, and licence changes go to the devops platform engineer through the orchestrator, in code where the resource is managed by code; commitment purchases are the budget owner's and finance's decision.
- Optimise in order: remove idle resources (`idle-resource-detection`), rightsize and modernise, schedule, then commit to what remains. A commitment bought first locks in waste.
- Verify prices live and cite source, region, currency, and date: provider pricing pages, the AWS Price List Query API (`aws pricing get-products`), the Azure Retail Prices API (`https://prices.azure.com/api/retail/prices`, unauthenticated, 1,000 records per page, savings-plan rates in the `2023-01-01-preview` version), or the Cloud Billing Catalog API (`services.skus.list`) for Google Cloud (docs.aws.amazon.com, learn.microsoft.com, docs.cloud.google.com, accessed 2026-11-28). Public catalogues give list prices; contract prices come from billing or the orchestrator.
- Saving = current monthly cost − projected monthly cost, both on the effective basis from billing (`cloud-cost-analysis`). Savings computed from list prices overstate when the account has negotiated discounts, existing commitments, or Google Cloud sustained use discounts, which do not combine with committed use discounts. Label every saving **Estimate:** with its method.
- Labour in person-days; money for labour only when rates are supplied and allowed.

## Levers
| Lever | Evidence needed | Saving method | Main risks | Typical effort |
|---|---|---|---|---|
| Rightsizing | p95 CPU, p99 memory (needs an agent), network and disk throughput over ≥ 30 days including the peak; per-size limits (bandwidth, IOPS, attachments) | Price of current minus target size; target sized with `system-sizing` at its utilisation target and headroom | Memory-bound or bursty load; per-size network and storage limits; licences priced per core | Low per resource; restart required |
| Family modernisation | Current generation, newer or ARM equivalent (for example AWS Graviton, Google Axion C4A or N4A, Azure Cobalt 100), architecture support of images, agents, and licensed software | Price difference at equal or measured capacity; benchmark before claiming | Binary and image compatibility; performance differs by workload | Medium: rebuild images, test, benchmark |
| Commitments | Hourly eligible usage after the levers above, ≥ 30 days (prefer 60–90), planned migrations and growth | See commitment analysis | Usage falls below the commitment; terms cannot be changed or cancelled | Low to buy; ongoing review |
| Storage tiering and lifecycle | Access frequency, object age and size distribution, retrieval needs | Price per GB-month by tier minus transition, retrieval, and early-deletion charges | Minimum storage durations, per-object transition charges on small objects, slow retrieval | Low to medium |
| Non-production scheduling | Usage hours, who needs what when | Hours off ÷ 168 × compute cost; 12 h × 5 days on leaves 108 of 168 h off, at most about 64% of compute | Storage and addresses still bill; Azure VMs must be deallocated; hours already covered by commitments save nothing | Low to medium |
| Data transfer | Billing usage types for egress, inter-zone, NAT processing; flow evidence (`resource-dependency-mapping`) | Volume moved × price difference | Latency, resilience if traffic is pinned to one zone | Medium |
| Licences | Edition and feature use, core counts, existing licence entitlements | Licence-included versus bring-your-own; edition downgrade; fewer, faster cores | Licence terms and audits; features in use | Medium; needs the licence owner |

Licence examples: Azure Hybrid Benefit applies Software Assurance-enabled SQL Server licences to Azure SQL Database and Managed Instance, "up to 30 percent or more" by Microsoft's statement (learn.microsoft.com, accessed 2026-11-28); AWS Compute Optimizer includes commercial software licence recommendations (docs.aws.amazon.com, accessed 2026-11-28).

## Commitments
| Provider | Instruments (terms) | Flexibility and exit |
|---|---|---|
| AWS | Compute Savings Plans (up to 66% off), EC2 Instance Savings Plans (up to 72%), Database Savings Plans (up to 35%), SageMaker AI Savings Plans (up to 64%); 1 or 3 years; Reserved Instances | Terms cannot change after purchase; a plan of ≤ 100 USD per hour can be returned within 7 days and the same calendar month |
| Google Cloud | Resource-based committed use discounts (vCPU, memory, GPU, local SSD in a region) and compute flexible (spend-based) commitments; 1 or 3 years | Cannot be cancelled after purchase |
| Azure | Reservations (resource, size, region) and savings plans for compute and for databases (hourly spend); 1 or 3 years | Savings plans cannot be cancelled; reservation refunds capped at 50,000 USD per rolling 12 months; from 2027-02-01, new reservations for services that savings plans cover are not exchangeable |

Sources: docs.aws.amazon.com (Savings Plans types; returning a Savings Plan), docs.cloud.google.com (committed use discounts overview), learn.microsoft.com (savings plans overview; reservation exchanges and refunds), accessed 2026-11-28. Discount ceilings are provider maxima, not expected rates; price the actual configuration.

Analysis:
1. **Baseline**: hourly eligible on-demand cost after other levers, by the scope the instrument covers.
2. **Coverage** = covered eligible usage ÷ total eligible usage; **utilisation** = commitment used ÷ commitment purchased (`cloud-cost-analysis`).
3. **Break-even utilisation** = commitment rate ÷ on-demand rate (= 1 − discount). At a 30% discount, the commitment costs more than on-demand when less than 70% of it is used.
4. **Size** to the level the usage stays above in most hours (**Proposed:** the 10th-percentile hourly baseline), layered in tranches rather than one purchase.
5. **Compare** term, payment option, and flexibility; prefer flexible instruments when a migration, modernisation, or rightsizing is planned within the term.
6. **Expiry**: list commitments ending within 90 days with renew, resize, or lapse options.

## Procedure
1. **Scope** accounts, period, cost basis, currency, and the agreed constraints (performance targets, change windows, commitment appetite).
2. **Inputs**: inventory (`cloud-inventory`), idle findings, billing at effective cost, utilisation metrics, existing commitments.
3. **Evaluate** each lever in order; drop candidates without evidence.
4. **Price** current and target live; compute saving, effort, risk, reversibility.
5. **Commitment analysis** on the post-optimisation baseline.
6. **Rank** by saving per person-day and risk; mark one Recommendation per decision.
7. **Hand over** each approved proposal: exact change, verification metric, rollback, owner, window.

## Output
| # | Lever | Scope (resources) | Evidence (metric, window, source) | Current monthly | Projected monthly | Saving **Estimate:** | Price source (region, date) | Risk | Effort (person-days) | Reversible | Owner |
|---|---|---|---|---|---|---|---|---|---|---|---|

Then: commitment table (instrument, term, payment, hourly commitment, expected coverage and utilisation, break-even, saving), decisions with 2–4 options and one **Recommendation**, and caveats (list versus contract prices, currency, FX source).

## Quality checklist
- [ ] Every saving uses the same cost basis before and after and names its price source, region, and date.
- [ ] Rightsizing uses percentiles over a window that includes the peak, with memory or a stated gap.
- [ ] Commitments are sized on the post-optimisation baseline with break-even and exit terms stated.
- [ ] Every proposal has risk, effort in person-days, reversibility, and an owner.
- [ ] Each decision has options and exactly one Recommendation.

## Pitfalls
- Buying commitments before cleanup and rightsizing, locking in waste for one to three years.
- Counting savings against list price when discounts, sustained use discounts, or existing commitments already apply.
- Rightsizing on average CPU, ignoring memory, peaks, and per-size network and storage limits.
