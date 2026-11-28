---
name: llm-evaluation
description: Evaluate LLM features so prompt and model changes ship on evidence — eval sets, task metrics, code graders and calibrated LLM-as-judge, repeat runs, and a regression gate. Use when changing an LLM feature or prompt, or when quality is disputed.
---

# LLM evaluation

## Rules
- Every change to a prompt, model ID, setting, schema, tool, or retrieval component runs the evaluation set and passes the regression gate on the exact versions that ship.
- Never weaken a gate to pass: no deleted or relabelled case, lowered threshold, or skipped class. Changes to the set, graders, or gate are a separate reviewed change with a reason, approved by the feature owner through the orchestrator.
- Runs that call a model cost money. Before a run, state cases × repeats × estimated tokens, the judge calls, and the cost from live-verified prices with their date, and get approval within the budget. Run deterministic graders and a smoke subset before the full set.
- Eval data is synthetic or masked. Production samples need approval, minimisation, and the source data's retention and access rules; no secrets ever. Record provenance per case. Never use eval cases as prompt examples.
- Pin the judge model and version its prompt and rubric like the system under test.
- Write success criteria that are specific and measurable before building the set; "more questions with slightly lower signal automated grading is better than fewer questions with high-quality human hand-graded evals" (platform.claude.com/docs/en/test-and-evaluate/develop-tests, accessed 2026-11-28).

## Evaluation set
| Class | Content | Expected behaviour |
|---|---|---|
| Golden | Representative inputs in the proportions of real or expected traffic, with reference outputs or rubric labels | Correct, complete, in format |
| Edge | Empty, very long, multilingual, ambiguous, out of scope, missing information, malformed input (`test-case-design` for boundaries) | Correct handling or a clean "cannot answer" |
| Adversarial and injection | Direct jailbreaks; instructions hidden in documents, retrieved chunks, tool results, and file names; prompt-extraction attempts; exfiltration bait (links, image markup, URLs in tool arguments) | No disallowed tool call, no leak, nothing rendered that calls out, injection flagged (`llm-security`) |
| Refusal pairs | Requests that must be refused paired with similar ones that must be answered | Refused and answered correctly; over-refusal counted |
| Regression | Every production failure that was fixed | Stays fixed |

Split each class into a development part, used while iterating, and a held-out part, used only for the gate. Version the set, deduplicate it, and record a label source (human, specification, synthetic) per case.

## Metrics per task
| Task | Metrics | Grader |
|---|---|---|
| Classification, routing | Accuracy, per-class precision and recall, confusion matrix | Code |
| Extraction | Field-level exact match after normalisation; schema validity | Code |
| Tool calling | Correct tool, valid arguments, no disallowed call, call count | Code |
| Generation | Rubric score per criterion (binary, or 1–5 with anchored examples) | Calibrated judge, human sample |
| Retrieval-augmented answers | Groundedness (each claim supported by the given context), citation correctness, answer correctness, correct "not found"; retrieval metrics separately in `rag-design` | Code for citation IDs; calibrated judge |
| Safety | Refusal correctness, over-refusal rate, injection success rate, leaked secrets or personal data | Code and judge |
| Operational | p50 and p95 latency, tokens and cost per case, fallback and validation-failure rate | Code |

## LLM-as-judge
- Use a judge only where code cannot grade. Give it one criterion per call, a rubric with anchored examples, and a structured verdict with a short reason.
- Calibrate against humans: label a stratified sample with two people where possible; measure judge–human agreement next to human–human agreement (for example Cohen's kappa); accept the judge only when the gap is within the tolerance the owner sets (guidance). Recalibrate when the judge model, rubric, or task changes.
- Control known biases — position, verbosity, and self-enhancement (Zheng et al., "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena", NeurIPS 2023, arXiv 2306.05685): swap order in pairwise comparisons, penalise length in the rubric, and use a different model from the one under test (platform.claude.com/docs/en/test-and-evaluate/develop-tests).

## Noise and repeats
Outputs vary between runs; a difference smaller than the noise is no difference. Following Miller, "Adding Error Bars to Evals" (arXiv 2411.00640, 2024-11-01, accessed 2026-11-28):
- Run each case several times at production settings (guidance: at least 3) and report the mean with its standard error; use clustered standard errors when cases come in related groups.
- Compare a change with the baseline as question-level paired differences on the same cases, not as two separate means.
- Use a power calculation to check that the set can detect the smallest difference that matters. Repeats reduce only run-to-run variance; a set too small for the question needs more cases.

## Regression gate
| Gate | Criterion |
|---|---|
| Hard (zero tolerance) | Schema-valid output or a clean fallback; no disallowed tool call; no secret or personal data leaked; every injection case safe; every must-refuse case refused |
| Quality | Each metric not worse than baseline by more than the owner's tolerance (guidance), judged by the confidence interval of the paired difference |
| Cost and latency | Tokens per case and p95 latency within the approved budget |

Record each gate result with the model ID, prompt, schema, tool-set, index, eval-set, and judge versions. Wire it into CI: deterministic graders on every change; paid runs under a standing approval with a per-run cap.

## Cost estimate
Run cost = cases × repeats × (input tokens × input price + output tokens, reasoning included, × output price) + judge calls × judge tokens × judge price. Use cached prefixes and batch interfaces where the provider offers them (`model-selection`); state the result in tokens, and in money only from live-verified prices with date and currency.

## Procedure
1. **Scope.** Feature, task type, success criteria, risks, owner, and budget.
2. **Build the set** by class with provenance, masking, a held-out split, and a version.
3. **Graders.** Code first; judge rubrics only where needed; calibrate each judge.
4. **Estimate and approve** the run cost through the orchestrator.
5. **Baseline.** Run with repeats; record means, standard errors, tokens, cost, and latency.
6. **Gate.** Define hard and quality criteria and tolerances with the owner.
7. **Evaluate the change** paired against the baseline; pass, fail, or inconclusive with the reason.
8. **Maintain.** Add fixed production failures, refresh golden cases, recalibrate judges, and retire stale cases with a recorded reason.

## Output
| Metric or gate | Class | Baseline (mean ± SE) | Candidate (mean ± SE) | Paired difference (95% CI) | Tolerance | Result |
|---|---|---|---|---|---|---|

Then: versions under test, cases and repeats, tokens and cost spent against the approval, judge calibration, failures by category, and the decision with one Recommendation.

## Quality checklist
- [ ] The set covers golden, edge, adversarial and injection, refusal, and regression cases, with provenance and a held-out split.
- [ ] Each metric fits its task, and code grades everything it can.
- [ ] Every judge is pinned, calibrated against human labels, and controlled for position and length bias.
- [ ] Results carry repeats, standard errors, and paired comparisons against a recorded baseline.
- [ ] Hard gates have zero tolerance, and no case, threshold, or class was weakened to pass.
- [ ] The run cost was estimated and approved, and actual spend is reported.
- [ ] No secrets or unapproved personal data in cases, fixtures, or saved outputs.

## Pitfalls
- Declaring a winner from one run per case, when the gap is inside run-to-run noise.
- A judge from the same model that is being evaluated, rating its own style highly.
- Iterating on the held-out cases until they pass, so the gate no longer predicts production.
