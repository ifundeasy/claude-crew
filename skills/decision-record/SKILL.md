---
name: decision-record
description: Structure a decision as context, weighted criteria, options with trade-offs and reversibility, and one recommendation, recorded as an ADR. Use when choosing between approaches, designs, vendors, or plans, or recording or revisiting a past decision.
---

# Decision record

## Procedure
1. **Frame.** The decision as a question, its deadline, and who decides.
2. **Classify reversibility.**
   - Two-way door (cheap to undo): decide fast, light analysis, one reviewer.
   - One-way door (costly or impossible to undo): deeper analysis, more reviewers, explicit sign-off.
3. **Context.** Forces, constraints, and facts — each fact with its evidence.
4. **Criteria.** Three to six, weighted when they differ in importance. Consider cost, risk, reversibility, time to value, operational load, security, and team skills.
5. **Options.** Two to four real options; include "do nothing" when viable. Per option: description, pros, cons, cost or effort, risks, reversibility.
6. **Evaluate.** Score each option against each criterion in a table. Make uncertainties explicit; do not hide them in the score.
7. **Recommend exactly one option** with a one-sentence reason and the condition that would change the recommendation.
8. **Record the decision** once made: decider, date, chosen option, consequences (positive, negative, follow-up actions with owners), and a review date for reversible decisions.
9. **Supersede, never rewrite.** An accepted record is immutable. A changed decision gets a new record that supersedes the old one; link both ways.

## Numbering and status
- IDs are sequential within the repository or programme: `DR-001`, `DR-002`, …
- Status: `proposed` → `accepted` or `rejected`; later `superseded by DR-<NNN>`.

## Output
Use [decision-template.md](decision-template.md).

## Quality checklist
- [ ] The question, the decider, and the deadline are explicit.
- [ ] At least two real options; none is a straw man.
- [ ] Every fact in the context cites evidence.
- [ ] Exactly one Recommendation, with its reason and what would change it.
- [ ] Consequences include the accepted downsides.

## Pitfalls
- Deciding first and writing a justification afterwards.
- Options that differ only in naming.
- Editing an accepted record instead of superseding it.
