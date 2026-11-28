---
name: policy-writing
description: Draft or revise policies, standards, and procedures — testable requirements traced to controls, exceptions with expiry, review cadence. Drafts only. Use when a control gap, regulation, audit finding, or incident needs a policy, or a review is due.
---

# Policy writing

## Rules
- One statement, one document type:

  | Type | Holds | Approved by (typical) | Changes |
  |---|---|---|---|
  | Policy | Intent, principles, scope, roles, commitments | Top management or the board | Rarely |
  | Standard | Mandatory, measurable requirements that implement the policy | Policy owner | When technology or obligations change |
  | Procedure | Steps, sequence, and records for one task (`runbook-writing` for operational runbooks) | Process owner | Often |
  | Guideline | Recommended practice; not mandatory | Topic owner | As needed |

- A requirement is testable: one obligation, an actor role, an action, a condition or threshold, and the evidence that shows it is met. If nobody can test it, it is a principle and belongs in the policy's intent.
- Use "must" and "must not" for mandatory requirements and define them in the document; "should" appears only in guidelines. A technical standard that adopts the BCP 14 key words says so; under RFC 8174 they carry that meaning only in capitals.
- Consistent with the control set. Every requirement maps to a control in `control-mapping`, and no standard requires more than is operated unless the requirement carries an effective date; otherwise the first audit finds a nonconformity on publication day.
- No conflicts. A new requirement that contradicts another document in force is resolved before approval, not by "this document prevails".
- Plain language: short sentences, active voice, one term per concept; edit with `technical-editing` (ISO 24495-1:2023 principles).
- Drafts only. Never approve, publish, or grant an exception; the named authority does. Regulatory statements are checked by legal and compliance counsel through the orchestrator.
- ISO/IEC 27001:2022 clause 5.2 requires top management to establish an information security policy with objectives (or their framework), a commitment to applicable requirements and to continual improvement, available as documented information, communicated, and available to interested parties as appropriate; Annex A.5.1 covers topic-specific policies (verified 2026-11-28 in the ISO sample text and a control listing).

## Procedure
1. **Frame.** Trigger (gap, obligation, audit finding, incident, scheduled review), document type, audience, owner role, approver, effective date, and the controls and obligations (`regulatory-mapping`) it must satisfy.
2. **Inventory** documents in force on the topic. Amend before creating; one topic, one document. List overlaps and conflicts.
3. **Draft** with [policy-template.md](policy-template.md): purpose, scope and applicability, roles, requirements, exceptions, enforcement, related documents, definitions, review, approval and history.
4. **Write requirements** as numbered statements (`ACC-STD-4.2`), each with its control IDs and evidence. Split compound sentences; replace "appropriate", "regularly", and "as needed" with a role, a frequency, or a threshold, or move the sentence to a guideline.
5. **Exceptions.** Request with business reason, scope, compensating controls, and expiry; risk scored with `risk-assessment`; approver by risk level; register with `decision-record`. Default proposal: expiry at most 12 months, renewal needs a new request.
6. **Consult** the owners who must operate each requirement and confirm feasibility, effort in person-days, and the effective date; record what changed.
7. **Edit** for plain language, terms, and consistency with `technical-editing`.
8. **Approval package** for the orchestrator: final draft, change summary against the previous version, requirement-to-control table, open exceptions, communication plan, acknowledgement requirement, and transition period for new requirements.
9. **Review cadence.** At the interval the policy states (annual is common practice, not a rule) and on triggers: new obligation, major incident, audit finding, organisational or technology change.

## Output
The document per [policy-template.md](policy-template.md), plus a traceability table:

| Req ID | Requirement (must statement) | Control IDs | Evidence of compliance | Owner role | Effective date | Source (obligation, framework) |
|---|---|---|---|---|---|---|

Then the change summary and the approval package.

## Quality checklist
- [ ] Each statement sits in the right document type; no steps in a policy and no principles in a standard.
- [ ] Every requirement is a single testable "must" statement with an actor, a condition or threshold, and evidence.
- [ ] Every requirement maps to a control; requirements not yet operated carry an effective date.
- [ ] No conflict with another document in force; related documents are linked.
- [ ] Exceptions have an approver, compensating controls, and an expiry.
- [ ] Owner, approver, version, effective date, review date, and history are filled in.

## Pitfalls
- Copying a template policy that promises controls nobody operates.
- Vague requirements ("regularly review access") that no auditor or owner can test.
- Exceptions without expiry that quietly become the real policy.
