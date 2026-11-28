---
name: product-metrics
description: Define how product success is measured — north-star and input metrics, OKRs, guardrails, definitions, targets, instrumentation, and experiment plans. Use when setting product goals, writing PRD success metrics, or evaluating a launch or A/B test.
---

# Product metrics

## Rules
- Every metric has a name, formula, unit, population or segment, time window, source, and owner.
- Pair success metrics with guardrails: quality, performance, cost, and user harm.
- Baseline before target; targets come from evidence.
- Collect only the data needed; personal data minimised and covered by consent and privacy rules.
- Never declare success from noise: predefine the criteria, sample size, and duration of an evaluation.

## Hierarchy
| Level | Purpose | Example |
|---|---|---|
| North star | Value delivered to users | Documents signed per week |
| Input metrics | Drivers teams can move | Activation rate, time to first signature |
| Feature metrics | Adoption and success of one feature | Template usage, task success rate |
| Guardrails | What must not get worse | Error rate, p95 latency, support tickets, cost per document |

Frameworks: HEART (Happiness, Engagement, Adoption, Retention, Task success) with goals → signals → metrics; AARRR (Acquisition, Activation, Retention, Referral, Revenue) for funnels. OKRs: one qualitative objective with two to four measurable key results that are outcomes, not tasks.

## Procedure
1. **Outcome** from the PRD or OKR.
2. **Choose** three to six metrics across the hierarchy, including at least one guardrail.
3. **Define** each precisely.
4. **Baseline** from current data with its source, or plan how to measure it first.
5. **Target and time frame.**
6. **Instrumentation plan:** events named `object_action` (for example `invoice_sent`), properties, trigger, where emitted (client or server), owner, privacy classification; dashboards.
7. **Evaluation plan:** for a launch, before/after with seasonality controls; for an experiment, hypothesis, primary metric, minimum detectable effect, sample size, duration, stopping rules, and guardrails. Do not stop early on a promising peek.
8. **Review cadence** and owner.

## Output
1. Metric definitions: name | formula | unit | population | window | source | owner | baseline | target.
2. Instrumentation plan: event | properties | trigger | emitted by | privacy class | owner.
3. Evaluation plan.

## Quality checklist
- [ ] Every metric is precisely defined and owned.
- [ ] At least one guardrail exists.
- [ ] Baselines exist or are planned before targets are set.
- [ ] Events carry no unnecessary personal data.
- [ ] Evaluation criteria are fixed before data arrives.

## Pitfalls
- Vanity metrics (sign-ups) without activation or retention.
- Changing the definition mid-measurement.
- Peeking at an experiment and stopping when it looks good.
