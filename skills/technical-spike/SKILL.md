---
name: technical-spike
description: Answer one technical unknown with a time-boxed experiment — success criteria, a minimal throwaway prototype, evidence, and a recommendation with an updated estimate. Use when an estimate is too wide, an approach is unproven, or a decision needs data.
---

# Technical spike

## Rules
- Fix the time box up front (typically half a day to three days). At the end of the box, stop and report what is known.
- A spike answers a question; it does not ship. Prototype code lives in `.cache/` or a throwaway branch and is never merged as-is.
- Measure under realistic conditions and data; state every way the conditions differ from production.

## Procedure
1. **Question.** One specific question and the decision it unblocks.
2. **Hypotheses and criteria.** What you expect, and the quantitative pass/fail criteria where possible.
3. **Plan the smallest experiment.** What to build or measure, environment, data, versions.
4. **Execute.** Record commands, versions, configuration, and raw results as you go.
5. **Findings.** The answer, its evidence, surprises, and the limits of the experiment.
6. **Recommendation.** One option, with the updated estimate and risks, and the next step.

## Template
```markdown
# Spike — <question>

| Field | Value |
|---|---|
| Time box | <N> days (YYYY-MM-DD → YYYY-MM-DD) |
| Decision it unblocks | <decision> |

## Hypotheses and criteria
| Hypothesis | Pass if | Fail if |
|---|---|---|

## Setup
<environment, versions, data, configuration>

## Results
| Run | Condition | Measurement | Raw output location |
|---|---|---|---|

## Findings
- Answer: <…>
- Surprises: <…>
- Limits: <how this differs from production>

## Recommendation
**<option>** — <reason>. Updated estimate: O / L / P = <…>. Next step: <…>
```

## Quality checklist
- [ ] The question is answerable and tied to a decision.
- [ ] Results are reproducible from the recorded setup.
- [ ] Limits of the experiment are stated.
- [ ] Exactly one recommendation.

## Pitfalls
- A spike that quietly becomes production code.
- Benchmarking on toy data and generalising.
- Running past the time box without reporting.
