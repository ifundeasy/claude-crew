---
name: research-synthesis
description: Turn evidence into decision-ready findings — claims per question, source grades, confidence separate from likelihood, contradictions, gaps, and one Recommendation. Use after desk research, to merge parallel research, or when asked how sure we are.
---

# Research synthesis

## Rules
- Separate what sources say (evidence) from what you conclude (judgement) and what you take as given (assumption). Label each.
- Count independent sources, not mentions. Sources sharing an origin, author, or dataset count once.
- Confidence describes how strong the evidence is; likelihood describes how probable an event is. Never combine the two in one sentence (ICD 203, as amended 2023-06-12).
- When stating likelihood, use one row of terms consistently:

  | almost no chance | very unlikely | unlikely | roughly even chance | likely | very likely | almost certain |
  |---|---|---|---|---|---|---|
  | 01–05% | 05–20% | 20–45% | 45–55% | 55–80% | 80–95% | 95–99% |

- Keep every contradiction and gap visible. Absence of evidence is reported as a gap, not as evidence of absence.
- A finding without a source ID is not a finding.

## Confidence
Guidance; adjust per question and state any change.

| Level | Typical basis |
|---|---|
| High | At least two independent sources graded A–B with credibility 1–2, or direct primary evidence (code at a commit, measurement, the governing text); no unresolved credible contradiction; current for the version and period in scope |
| Medium | One reliable primary source, or several consistent sources graded C, or a minor contradiction still open |
| Low | A single source graded D–F or credibility 4–6, inference from indirect evidence, stale material, or an unresolved credible contradiction |

## Procedure
1. **Merge inputs.** Combine evidence logs and registers (`source-provenance` step 8); deduplicate; recount independence across source areas.
2. **Atomise.** One claim per row, linked to its sub-question and source IDs.
3. **Group** claims into themes per sub-question; write each finding as one testable sentence.
4. **Rate** each finding: independent-source count, best and worst grade, consistency, currency, confidence level, and the main caveat.
5. **Contradictions.** For each conflict, list the positions with sources and test the usual explanations: different date or version, scope, definition, method, or interest of the source. Where several explanations remain, compare them against all the evidence and favour the one with the least evidence against it, not the most for it (analysis of competing hypotheses; Heuer, *Psychology of Intelligence Analysis*, 1999, ch. 8). Resolve, or leave open with its effect on confidence.
6. **Gaps.** Unanswered sub-questions and thin findings: what is missing, why it matters, how to obtain it (source, owner role, effort in person-days).
7. **What would change the conclusion.** Per key conclusion: the linchpin assumptions, the evidence that would overturn it, observable indicators, and the cheapest check.
8. **Answer.** Bottom line up front: the answer to each research question in one or two sentences with its confidence; then implications, options, and one Recommendation for the decision it informs (`decision-record` when the decision is recorded).

## Output
1. Bottom line: question | answer | confidence.
2. Findings:

   | ID | Finding | Sources | Independent n | Grades | Confidence | Caveat |
   |---|---|---|---|---|---|---|

3. Contradictions: topic | position A (sources) | position B (sources) | likely explanation | status | effect on confidence.
4. Gaps: question | missing evidence | why it matters | how to obtain | owner role | effort.
5. What would change the conclusion: conclusion | linchpin assumption | disconfirming evidence | indicator | cheapest check.
6. Options with one Recommendation; the sources register path and search log path.

## Quality checklist
- [ ] Every finding has source IDs, an independent-source count, grades, and a confidence level.
- [ ] Confidence and likelihood are never combined in one sentence; likelihood terms come from one row.
- [ ] Evidence, judgements, and assumptions are labelled.
- [ ] Every contradiction is resolved with evidence or left open with its effect stated.
- [ ] Every gap says how to close it and at what effort.
- [ ] Each key conclusion names what would change it.
- [ ] The bottom line answers the questions asked, with one Recommendation.

## Pitfalls
- Counting many mentions of one origin as strong corroboration.
- Averaging away a contradiction instead of explaining it.
- Burying the answer under the method; the reader should get it in the first three lines.
