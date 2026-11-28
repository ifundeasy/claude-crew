---
name: control-mapping
description: Map controls to ISO 27001, SOC 2, and regulatory obligations in one control register with owners, status, evidence, and gaps; never declares compliance. Use when preparing for an audit, building a control library, or tracing requirements to controls.
---

# Control mapping

## Rules
- Report status with evidence, never a verdict of "compliant" or "certified". Only a certificate from a certification body (quote issuer, scope, standard and edition, validity dates) or an auditor's report (quote type, period, opinion, exceptions) supports a certification statement, and only within its scope.
- One register, many mappings. Each control has one ID (`CTL-001`) and is mapped to every requirement it satisfies; never copy a control per framework. A requirement may need several controls.
- A control is a testable statement: what is done, by which role, how often, on which systems, and what evidence it leaves. "We take security seriously" is not a control.
- Status comes from evidence for the period, not from a policy existing. Inquiry alone never proves operation; inspection, observation, or re-performance does.
- Evidence has a location (system, path, ticket, report ID), a date, the period it covers, and an owner role. Evidence older than the control's frequency plus its grace period is stale. Pin evidence that can change with `source-provenance`. Reference secrets and personal data by location and count; never copy them.
- Cite framework identifiers with the edition. Standards text is licensed: quote IDs and titles, paraphrase the rest, and verify editions live before each use.

## Frameworks
Verified 2026-11-28. Re-check the edition before each use.

| Framework | Edition and status | Structure | Notes |
|---|---|---|---|
| ISO/IEC 27001 | 2022 (third edition, 2022-10) with Amd 1:2024 (climate action changes to clauses 4.1 and 4.2; no Annex A change). No later edition published; 2013 certificates had to transition by 2025-10-31 | Clauses 4–10 are the requirements; Annex A lists 93 controls: A.5 Organizational (37), A.6 People (8), A.7 Physical (14), A.8 Technological (34) | Clause 6.1.3 d) requires a Statement of Applicability: necessary controls, justification for inclusion, whether implemented, and justification for excluding any Annex A control. Annex A is a checklist against omission, not exhaustive (6.1.3 Notes 2–3) |
| AICPA Trust Services Criteria (SOC 2) | 2017 TSC with revised points of focus 2022 (TSP Section 100); the 2022 revision changed points of focus, not criteria | Common criteria CC1–CC9 (control environment, communication and information, risk assessment, monitoring, control activities, logical and physical access, system operations, change management, risk mitigation) plus additional criteria for availability, processing integrity, confidentiality, and privacy | Points of focus are characteristics, not a checklist: TSP 100.07 says use of the criteria does not require assessing whether each point of focus is addressed |
| NIST CSF 2.0 | NIST CSWP 29, 2024-02-26 | 6 Functions (GV, ID, PR, DE, RS, RC), 22 Categories, 106 Subcategories; Current and Target Profiles | Outcomes, not controls, and not certifiable; map controls to Subcategories and express gaps as Current vs Target Profile |
| Obligations from law or contract | `regulatory-mapping` register (`OB-001`) | One row per atomic obligation | Write the mapped CTL IDs into the register's Control column and the evidence reference into its Evidence column |

Other frameworks (CSA CCM, PCI DSS, ISO/IEC 27701) map the same way; verify their edition first.

## Procedure
1. **Scope.** Frameworks and editions; organisational scope (ISMS scope statement, entities, sites, systems, services); the period under review; the audience (internal readiness, external auditor, customer). Record the source of each.
2. **Inventory controls** from the existing library, policies, standards, runbooks, and system configuration. Write each as a testable statement with owner role, frequency, systems, and the evidence it produces. Merge duplicates.
3. **Map requirements.** For each requirement (Annex A control, TSC criterion, CSF Subcategory, `OB-` obligation), list the controls that satisfy it and rate coverage: full, partial, none. A requirement with no control is a gap. Propose the Control and Evidence column updates for the obligations register to its owner.
4. **Applicability (ISO/IEC 27001).** For each of the 93 Annex A controls: included or excluded, the justification (risk treatment, legal or contractual requirement, or why not relevant to the scope), and implementation status. Excluding a control because it is hard is not a justification.
5. **Collect and test evidence.** Per control: evidence item, location, date, period covered, owner role, test method (inquiry, inspection, observation, re-performance), and result. For recurring controls, sample across the period: state population size, sample size, and selection. Request extracts the owner holds; never estimate them.
6. **Status.** Assign one status per control and per requirement (table below). A control that exists but failed its test is partially implemented, with the exception recorded.
7. **Gaps.** Per gap: requirement, what is missing, root cause, remediation action, owner role, effort in person-days, due date. Score with `risk-assessment`; record accepted gaps and exceptions with `decision-record` (acceptor role, date, expiry). For a readiness or maturity view, feed the gap list to `gap-analysis`.
8. **Coverage view.** Counts per framework by status and by owner. Never convert counts into a "percent compliant".
9. **Maintain.** Evidence refresh date per control, owner confirmation each cycle, and a re-map when a framework edition changes (keep the old-to-new mapping with the transition date).

## Status scale
| Status | Meaning | Minimum evidence |
|---|---|---|
| Operating | In place and evidenced throughout the period | Test passed on dated samples across the period |
| Implemented | In place, period evidence not yet available | Inspection or observation on a date |
| Partially implemented | Some scope, steps, or periods missing, or test exceptions | What is and is not covered |
| Planned | Not in place; funded and owned | Owner role and due date `YYYY-MM-DD` |
| Not implemented | Not in place, no plan | — |
| Not applicable | Outside scope | Justification |

## Output
Control register:

| CTL ID | Control statement | Owner role | Frequency | Systems | Status | Evidence (location, date, period) | Test (method, sample, result) | Requirements mapped | Gap and remediation | Next evidence date |
|---|---|---|---|---|---|---|---|---|---|---|

Requirement mapping:

| Framework and edition | Requirement ID | Title | Controls | Coverage | Status | Gap ID |
|---|---|---|---|---|---|---|

Example row: `ISO/IEC 27001:2022` · `A.5.18` · Access rights · `CTL-014` quarterly access review, `CTL-015` leaver deprovisioning · Full · Partially implemented (Q3 review closed 21 days late) · `GAP-006`.

Then: Statement of Applicability inputs (Annex A ID, title, included or excluded, justification, status, CTL IDs), the gap register, coverage counts, and the evidence index.

## Quality checklist
- [ ] Every framework is cited with edition and verification date.
- [ ] Every control is a testable statement with an owner role, frequency, and evidence type.
- [ ] Every status cites evidence with location, date, and period; inquiry-only items are not marked Operating.
- [ ] Every requirement in scope maps to a control or is a gap; every Annex A exclusion has a justification.
- [ ] Every gap has remediation, an owner role, and a due date, or a recorded acceptance with expiry.
- [ ] No statement says "compliant" or "certified" beyond what a quoted certificate or report supports.

## Pitfalls
- Counting a written policy as an operating control.
- Duplicating one control per framework, so evidence is collected three times and drifts apart.
- Reusing last year's evidence for this year's period.
