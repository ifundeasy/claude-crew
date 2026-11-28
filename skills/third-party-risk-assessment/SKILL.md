---
name: third-party-risk-assessment
description: Run third-party risk both ways — answer customer security questionnaires from evidence with a reusable answer library, and assess our vendors by risk tier, SOC 2 review, and residual risk. Use when a questionnaire arrives or a vendor is onboarded.
---

# Third-party risk assessment

## Rules
- Never overstate. "Yes" means the control operates now, for the scope asked, with evidence. "Partially" and "No — planned by YYYY-MM-DD" are valid answers; a written policy without operation is not a "Yes". Say what a compensating control covers and what it does not.
- Answer the question asked, for the scope asked (product, legal entity, environment, data). If the scope differs from the control's scope, say so in the answer instead of narrowing the question silently.
- Never submit, upload, sign, attest, or tick a certification box on a portal, and never contact the requester or vendor. Drafts go to the orchestrator; the accountable owner approves and submits.
- Certification claims quote the certificate or report: issuer, standard and edition, scope, validity or period. A cloud provider's certificate is theirs, not ours; describe inherited controls under the shared responsibility model.
- Share evidence by least disclosure: summaries, certificates, and reports under NDA. Never share secret values, internal host names, full configurations, or personal data; detailed penetration test reports only under NDA with the owner's approval.
- Contract terms, liability, and legal interpretation go to legal and compliance counsel through the orchestrator.
- Library answers expire. Reuse an answer only if the underlying control and evidence are unchanged and its review date has not passed.

## Questionnaire formats
Verified 2026-11-28. Confirm the version the requester sends.

| Format | Facts | Answering notes |
|---|---|---|
| CSA CAIQ | v4.1 released 2026-01-28 with CCM v4.1; 283 questions. STAR accepts v4.0 and v4.1 until 2027-12; v4.0.x is withdrawn 2028-01 | Per question: answer (Yes, No, NA), SSRM control ownership (CSP-owned, CSC-owned, third-party outsourced, shared CSP and CSC, shared CSP and third party), implementation description, customer responsibilities. A STAR Level 1 entry is public: hand it to the orchestrator as a publication |
| Shared Assessments SIG | Licensed; annual editions named for the following year (SIG 2026 released 2025-09, secondary sources); Lite and Core scoping | Use the requester's copy; do not redistribute the workbook |
| DDQ, TPRA, custom | Requester-specific | Map each question to `control-mapping` IDs |
| Report instead of answers | SOC 2 report, ISO/IEC 27001 certificate and Statement of Applicability, penetration test summary | Offer it where the requester accepts it, with the question numbers it answers |

## Procedure A — answer a questionnaire
1. **Intake.** Requester and relationship, format and version, deadline, scope, confidentiality terms, submission channel, and the role who approves and submits.
2. **Triage** every question: library reuse (unchanged and in date), needs a control owner, legal or contractual (route to counsel), or not applicable (with the reason).
3. **Draft from evidence.** Answer value; one to three sentences on scope and how; control IDs; internal evidence reference; shareable evidence; gap and planned date. Use requester wording for scope; never paste internal detail the question does not need.
4. **Gaps.** List every Partially and No with the gap, owner role, and planned date; enter material gaps in `risk-assessment`. If the requester's minimum cannot be met, give options with one Recommendation (answer as is with a plan, offer a compensating control, request an exception).
5. **Consistency.** Same question, same answer: compare with earlier submissions to this requester, the answer library, the public trust page, and contracts. A contradiction blocks the draft until resolved.
6. **Review.** Each answer confirmed by its control owner; the package scanned with `sensitive-data-scan`; approval by the accountable owner.
7. **Hand over** to the orchestrator for submission; after submission, record version, date, and submitter role, and update the library.

## Procedure B — assess our vendor
1. **Intake.** Service, business owner role, data types and volumes (counts), access to our systems or networks, criticality (what stops if it fails), sub-processors and locations, contract value band if allowed.
2. **Tier** by inherent risk. Thresholds are proposals until the risk owner confirms them:

   | Tier | Typical triggers |
   |---|---|
   | 1 High | Personal data at scale, specific or special categories, payment or confidential data; privileged or network access; critical service without a ready alternative |
   | 2 Medium | Limited personal or internal data; non-privileged access; important but replaceable service |
   | 3 Low | No data or access; non-critical |

3. **Request evidence by tier.** Tier 1: SOC 2 report for a recent period or ISO/IEC 27001 certificate covering the service, full questionnaire, penetration test summary, DPA, continuity and recovery evidence, sub-processor list. Tier 2: certificate or report, or a short questionnaire. Tier 3: attestation and contract terms.
4. **Evaluate.** Certificate: issuer, scope covers the service, validity. SOC 2 report: period, services and locations in scope, carved-out subservice organisations, exceptions and management responses, complementary user entity controls we must operate (each becomes a control in `control-mapping`). Questionnaire: answers backed by evidence, not assertions.
5. **Findings** with severity and a proposed fix or condition.
6. **Contract controls** through `contract-review`: DPA, security obligations, breach notice time, audit or report rights, sub-processor notice, data location, exit and deletion.
7. **Residual risk** with `risk-assessment`: options and one Recommendation; acceptance names the role and date.
8. **Decision** for the business owner: approve, approve with dated conditions, or reject; record exceptions with `decision-record`.
9. **Monitor and reassess.** Proposed cadence: Tier 1 annually, Tier 2 every two years, Tier 3 at renewal; also on a breach, scope change, new sub-processor, certificate expiry, or change of control. On offboarding, confirm access removed and data returned or deleted with evidence.

References (verified 2026-11-28): ISO/IEC 27001:2022 A.5.19–A.5.23 (supplier relationships and cloud services); NIST CSF 2.0 GV.SC-04 (suppliers prioritised by criticality), GV.SC-05 (requirements in contracts), GV.SC-06 (due diligence before entering relationships), GV.SC-07 (risks monitored over the relationship), GV.SC-10 (provisions after the relationship ends); TSC CC9.2 (vendor and business partner risk); AICPA DC 200 for carve-out and complementary user entity controls.

## Output
Questionnaire draft:

| Q ID | Question (short) | Answer | Explanation and scope | Controls | Evidence (internal ref) | Shareable evidence | Gap and planned date | Owner confirmed (role, date) |
|---|---|---|---|---|---|---|---|---|

Answer library:

| Lib ID | Canonical question | Answer | Scope | Controls | Evidence and date | Owner role | Last reviewed | Review by | Used in (requester, date) |
|---|---|---|---|---|---|---|---|---|---|

Vendor assessment register:

| Vendor | Service | Tier | Data and access | Evidence received (type, scope, period) | Findings (severity) | Contract controls | Residual risk | Decision and conditions | Next reassessment |
|---|---|---|---|---|---|---|---|---|---|

## Quality checklist
- [ ] Every "Yes" cites operating evidence for the scope asked; every Partially or No has an owner role and a planned date or a stated decision.
- [ ] Answers agree with earlier submissions, the library, public statements, and contracts.
- [ ] Certification claims quote issuer, scope, edition, and validity, and inherited controls are labelled as inherited.
- [ ] The package passed `sensitive-data-scan`; nothing was submitted or sent.
- [ ] Every vendor has a tier with its triggers, evidence matched to the tier, findings, residual risk, and a reassessment date.
- [ ] Every SOC 2 report reviewed records its period, scope, exceptions, and the complementary user entity controls we must operate.

## Pitfalls
- Answering "Yes" from a policy or a roadmap to win a deal; the answer often ends up in the contract as a commitment nobody operates.
- Accepting a vendor's certificate whose scope excludes the service we buy.
- Reusing a library answer after the control changed, so two customers receive contradictory statements.
