# Risk scales

Calibrate these thresholds to the organisation's risk appetite when one exists, and record which scale was used.

## Likelihood (within the stated horizon)
| Score | Label | Guide |
|---|---|---|
| 1 | Rare | < 5%; no precedent |
| 2 | Unlikely | 5–20%; has happened elsewhere |
| 3 | Possible | 20–50%; has happened here before |
| 4 | Likely | 50–80%; warning signs present |
| 5 | Almost certain | > 80%; expected unless acted on |

## Impact (use the highest applicable dimension)
| Score | Schedule | Cost | Customers / operations | Security / data | Compliance / legal |
|---|---|---|---|---|---|
| 1 | < 1 week slip | < 1% of budget | No visible effect | No exposure | No breach |
| 2 | 1–2 weeks | 1–5% | Minor degradation, workaround exists | Internal non-sensitive data exposed | Minor finding |
| 3 | 2–6 weeks | 5–10% | Partial outage of a non-critical function | Limited sensitive exposure, contained | Reportable finding |
| 4 | 6–12 weeks | 10–25% | Outage of a critical function | Sensitive or personal data exposed | Regulator notification required |
| 5 | > 12 weeks or milestone lost | > 25% | Prolonged critical outage, customer loss | Large-scale breach, credential compromise | Sanctions, licence or contract loss |

## Rating
| Score (L × I) | Rating | Expected treatment |
|---|---|---|
| 1–4 | Low | Accept or monitor |
| 5–9 | Medium | Treat within the plan; owner reviews monthly |
| 10–16 | High | Treat now; report in every status update |
| 20–25 | Critical | Escalate immediately; a decision is needed |
