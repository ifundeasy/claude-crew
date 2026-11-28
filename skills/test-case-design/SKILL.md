---
name: test-case-design
description: Derive test cases from requirements — equivalence partitioning, boundary values, decision tables, state transitions, pairwise, exploratory charters — traced to acceptance criteria. Use when writing or checking tests for a story, feature, or API.
---

# Test case design

## Rules
- In a clean-room project, expected results come from the released `behavioral-specification` examples (observed test vectors).
- Design from the specification (acceptance criteria, contract, state model, rules), not from the implementation. Read the code afterwards only to find partitions the specification missed, and raise each as a question.
- Every case traces to an acceptance criterion, requirement, or risk ID. A criterion without a case is a gap; a case without a criterion tests unspecified behaviour and needs a decision.
- Expected results come from the specification or an agreed oracle, never from running the system and copying its output.
- Put one invalid value in each negative case, so one defect cannot mask another.
- State coverage per technique as items exercised over items identified.

## Technique selection
| Specification shape | Technique | Coverage items | Source |
|---|---|---|---|
| Input or output classes treated alike | Equivalence partitioning | Each valid and invalid partition | CTFL 4.2.1 |
| Ordered ranges and limits | Boundary value analysis, 2-value or 3-value | Boundary values (and neighbours) | CTFL 4.2.2 |
| Rules combining conditions | Decision table | Each feasible column (rule) | CTFL 4.2.3 |
| Lifecycle, workflow, protocol | State transition | States, valid transitions, or all transitions | CTFL 4.2.4 |
| Many parameters or configurations | Combinatorial: base choice or pairwise | Parameter-value pairs | CTAL-TA 3.1.2 |
| Known failure patterns, defect history | Error guessing, fault attacks | Listed likely errors | CTFL 4.4.1 |
| New, unclear, or high-risk area | Exploratory testing in sessions | Charter objectives | CTFL 4.4.2 |

Sources: ISTQB CTFL syllabus v4.0.1 (2024-09-15) and CTAL-TA syllabus v4.0 (2025-05-02), both checked 2026-11-28.

## Techniques
**Equivalence partitioning.** For each input, output, and relevant state, list valid and invalid partitions: wrong type, missing, null, empty, too long, out of range, wrong format. With several inputs, reach at least Each Choice coverage — every partition of every input used once.

**Boundary value analysis.** Only for ordered partitions. For a valid range 18–65: 2-value tests 17, 18, 65, 66; 3-value tests 17, 18, 19, 64, 65, 66. 3-value catches defects 2-value can miss (a `<=` mistyped as `==`); use it for money, quotas, limits, and safety rules. Include boundaries of size (0, 1, maximum, maximum + 1), precision, and time (midnight, month end, daylight-saving change, leap day, time zone).

**Decision tables.** Conditions as rows, actions below, one column per combination; n binary conditions give 2^n columns. Merge columns with "don't care" only where the specification says the condition does not matter; drop infeasible columns with the reason.

**State transition.** Build the state table (rows states, columns events with guards); empty cells are invalid transitions. Valid transitions (0-switch) coverage is the usual minimum; all-transitions coverage, which also attempts every invalid transition, is the minimum for critical software (CTFL 4.2.4). One invalid transition per case.

**Combinatorial.** Reduce each parameter's values with equivalence partitioning first, then generate with a tool such as PICT or NIST ACTS. Base choice: start from the most common values and vary one parameter at a time. Pairwise: every pair of parameter values appears in some case. Express constraints in the generator rather than deleting invalid cases afterwards, which loses valid pairs (PICT documentation). Add combinations known to be problematic by hand. NIST reports that most failures are triggered by one or two parameters, with fewer by three or more, and observed failures involving up to six; ISTQB cites a limited study with about 97% of failures caused by one or two interacting conditions. Use pairwise by default and 3-way (PICT `/o:3`) for high-risk spaces.

**Error guessing and fault attacks.** Keep a list of likely errors and attack each: input (empty, whitespace, Unicode, very long, special and injection characters), output (format, rounding), logic (missing case, off-by-one), computation (overflow, division by zero, floating point for money), interfaces (timeout, partial failure, duplicate delivery, retries), data (defaults, nulls, time zones). Seed the list with this codebase's past defects.

**Exploratory sessions.** One charter per session: *Explore* <target> *with* <resources> *to discover* <information> (Hendrickson, *Explore It!*, 2013). Time-box the session (about 90 minutes in Bach's session-based test management, 2000), take notes of steps, findings, and questions, and debrief; turn every confirmed finding into a defect or an automated test.

## Procedure
1. List the test basis: acceptance criteria, requirements, contract, state model, rules, risks, past defects.
2. Pick techniques per item with the selection table.
3. Identify coverage items and derive cases; record expected results with their source.
4. Map each case to its criterion or risk; list criteria without cases.
5. Choose the level for each case (`automated-testing`, `e2e-testing`) and mark manual or exploratory ones.
6. Read the implementation and existing tests to find missed partitions; raise them as questions.
7. Write charters for areas the cases cannot cover.

## Output
| Case ID | Criterion or risk | Technique | Coverage item | Preconditions | Input | Expected result (source) | Level | Automated test |
|---|---|---|---|---|---|---|---|---|

Then: coverage per technique (items exercised / identified), criteria without cases, questions about unspecified behaviour, and exploratory charters with their time box.

## Quality checklist
- [ ] Every acceptance criterion has at least one case, and every case traces to a criterion or risk.
- [ ] Invalid partitions, boundaries, and error paths are covered, one invalid value per case.
- [ ] Expected results cite the specification, not observed behaviour.
- [ ] Coverage is stated per technique.
- [ ] Combinatorial models declare their constraints and the strength used.
- [ ] Exploratory charters have a target, resources, information sought, and a time box.

## Pitfalls
- Deriving cases from the code, so the tests confirm what was built instead of what was asked.
- Testing only valid partitions and the happy path.
- Pairwise generation over raw values without partitioning or constraints, producing hundreds of meaningless cases.
