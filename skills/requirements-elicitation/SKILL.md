---
name: requirements-elicitation
description: Elicit, analyse, and trace requirements — a technique per source, classification, quality checks, conflict resolution, traceability matrix. Use when a request is vague, before a PRD or brief, when stakeholders disagree, or to audit coverage.
---

# Requirements elicitation

## Rules
- Elicit needs and outcomes, not solutions. When a source states a solution, ask for the need behind it; record the solution as a constraint only when the source can mandate it.
- Every requirement has a source (role, document and section, or system with evidence), a date, and a status: draft, confirmed, baselined, changed, or rejected.
- Results are draft until the source confirms a written summary.
- Separate facts (observed, documented, measured) from opinions and assumptions; observed behaviour outweighs reported behaviour.
- Record participants by role; keep personal data to the minimum. End-user research for a product goes to `product-discovery`.
- Read the documents before meeting people; never spend interview time on what a document already answers.

## Techniques
| Technique | Best for | Prepare | Watch out for |
|---|---|---|---|
| Interview | Depth, expert knowledge, sensitive topics | Goal, 8–12 open questions, documents read first | Leading questions; one voice taken as consensus |
| Workshop | Agreement across roles, process walkthroughs, prioritisation | Agenda, decisions sought, pre-read, facilitator and scribe, time box | Dominant voices; ending without decisions |
| Document analysis | Policies, contracts, regulations, specifications, tickets | Inventory with version, date, and owner | Outdated documents taken as current practice |
| Observation | Tacit steps, workarounds, real durations | Consent; what to time and count | Observer effect; a single sample |
| Survey | Quantifying a known issue across many people | Closed questions from earlier interviews; a pilot | Surveying before knowing what to ask |
| Interface analysis | Data and integration needs between systems | Interface list, sample payloads, owners | Missing error, volume, and timing cases |
| Prototype walkthrough | Confirming understanding of screens or reports | Low-fidelity artefact and a scenario | Feedback on looks instead of needs |

Question stems: "Walk me through the last time you…"; "What happens when … goes wrong?"; "How often, how many, how long?"; "Who works on this before and after you?"; "What would tell you this is solved?"; "What must not change?".

## Classification
Based on the BABOK Guide v3 requirements classification schema.

| Type | Describes | Example |
|---|---|---|
| Business | Why: goals and outcomes of the organisation | Cut invoice processing from 5 to 2 working days by 2027-06-30 |
| Stakeholder | What a group needs to reach a business requirement | Accounts payable sees every invoice awaiting approval in one list |
| Solution — functional | Behaviour and information the solution manages | Invoices above a configured amount go to a second approver |
| Solution — non-functional | Qualities and conditions (`nfr-specification`) | The list loads in ≤ 2 s at the 95th percentile with 10,000 invoices |
| Transition | Temporary needs to move from current to future state | Open invoices migrate from the old tool before cutover |

## Quality
- Each requirement is necessary, appropriate, unambiguous, complete, singular, feasible, verifiable, correct, and conforming (ISO/IEC/IEEE 29148:2018, characteristics of individual requirements).
- The set is complete, consistent, feasible, comprehensible, and able to be validated.
- Coverage prompts: every role and actor; create, read, update, delete for each business entity; every exception and error; reports and exports; audit and history; data retention; access rights; migration and training.

## Procedure
1. **Frame.** Business objective, scope, the deliverable the requirements feed (PRD, brief, tender, configuration), and who signs off.
2. **Sources.** Stakeholders from `stakeholder-analysis`; documents and systems with owners.
3. **Plan.** Per source: technique, questions or agenda, date, facilitator, expected output.
4. **Conduct and capture.** One record per session: ID, date, roles present, statements (verbatim where it matters), decisions, open questions; each item tagged fact, opinion, or assumption.
5. **Confirm.** Send the summary to participants; update the status when confirmed.
6. **Analyse.** Deduplicate, split compound statements, classify, rewrite to the quality characteristics, and run the coverage prompts to find gaps.
7. **Resolve conflicts.** For each conflict: the positions with sources, options, one Recommendation, and the decider (`raci-matrix`).
8. **Prioritise** with the decider using one method (`backlog-prioritization`).
9. **Trace and baseline.** Link each requirement to its objective, acceptance criteria (`acceptance-criteria`), story or design reference, and test. After baselining, every change goes through the change log with its impact.

## Output
1. Elicitation plan: source | technique | questions or agenda | date | owner | status.
2. Session records as described in step 4.
3. Requirements catalogue and traceability matrix:

   | ID | Requirement | Type | Source (role or document, date) | Objective | Priority | Acceptance criteria | Story / design ref | Test ref | Status |
   |---|---|---|---|---|---|---|---|---|---|

4. Conflicts and open questions, each with options, one Recommendation, owner, and due date.
5. Change log: date | requirement ID | change | reason | impact | approved by.

## Quality checklist
- [ ] Every requirement has a source, a date, a type, and a status.
- [ ] Each requirement passes the individual quality characteristics; compound statements are split.
- [ ] Coverage prompts were run and gaps are listed.
- [ ] Every requirement traces back to an objective and forward to acceptance criteria.
- [ ] Session summaries were confirmed, or are marked draft.
- [ ] Conflicts have options, one Recommendation, and a decider.

## Pitfalls
- Recording requested solutions as requirements and losing the underlying need.
- Treating the most senior or loudest voice as the consensus.
- A traceability matrix built once and never updated after changes.
