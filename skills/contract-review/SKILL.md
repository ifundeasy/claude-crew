---
name: contract-review
description: Review vendor and customer contract terms (DPA, SLA, liability, data use, renewal, exit) against policy, quoting clauses and rating deviations. Not legal advice; never signs. Use before signing, renewing, or accepting terms.
---

# Contract review

## Rules
- Compliance analysis, not legal advice. Qualified counsel reviews before signature: every High finding, uncapped liability or indemnity, IP assignment, governing law or venue, terms a regulator requires, and every deviation the policy does not cover.
- Review against the organisation's stated policy or playbook: standard position, acceptable fallback, walk-away. Without one, ask for it; if none exists, label positions "reference, not policy".
- Quote each clause verbatim with document, version or date, and section. Read every document incorporated by reference (order form, master terms, online terms, acceptable use policy, DPA, SLA, security addendum) and copy online terms with `source-provenance`, because they change.
- Find the order-of-precedence clause first; a conflict between documents is a finding.
- Never negotiate, contact the counterparty, accept, click through, sign, or send. Options and suggested wording are drafts for the owner.
- Keep excerpts to what each finding needs; leave signatories' personal data out; include prices only when the task allows.

## Checklist
Signals are examples; the policy decides what is a deviation.

| Area | Check | Typical deviation signal |
|---|---|---|
| Parties and documents | Correct legal entities; every incorporated document and its version; precedence | Terms "as updated from time to time" at a URL; unilateral change rights |
| Data processing agreement | Present whenever the vendor processes personal data for you, covering what each data protection law in scope requires of processor contracts (from `regulatory-mapping`). A widely used baseline is GDPR Art. 28(3)(a)–(h): documented instructions, confidentiality, security, sub-processor conditions, help with data subject rights and the controller's security, breach, and DPIA obligations, deletion or return at the end, information and audits; sub-processors need prior written authorisation with notice and a chance to object (Art. 28(2)) | A missing required term; no sub-processor notice or objection right |
| Data location and transfer | Hosting regions, support access locations, sub-processor list with countries, transfer mechanism | Transfer without the mechanism each law in scope requires (for example EU standard contractual clauses in Decision (EU) 2021/914, the UK International Data Transfer Agreement, China's standard contract for cross-border transfer); localisation rules ignored; location "anywhere the vendor operates" |
| Security and breach notice | Named standard or certification with its scope; breach notice to you with a time limit; vulnerability and penetration testing commitments | "Commercially reasonable" only; notice with no time limit, or one longer than your own shortest notification deadline allows (for example GDPR Art. 33(2): processor notifies "without undue delay") |
| SLA and service credits | Availability definition and measurement, exclusions, maintenance windows, credit scale, claim procedure and deadline, termination right for repeated failure | Credits as the sole and exclusive remedy; short claim window; measurement by the vendor only |
| Liability | Cap and its basis; excluded losses; carve-outs for data protection, confidentiality, IP indemnity, wilful misconduct | Data breach losses inside a low cap; data loss listed as an excluded loss |
| Indemnities | Vendor IP infringement indemnity; your indemnities; procedure; exclusions | One-sided or uncapped indemnity from you |
| IP and data use | Ownership of deliverables, your data, outputs, feedback; licence scope (users, affiliates, territory); vendor use of your data, including for AI training | Vendor rights to use your data beyond the service; assignment of your IP |
| Confidentiality | Definition, duration, exceptions, return or destruction | Duration ends before the information stops being sensitive |
| Audit rights | Your audit right or reports (SOC 2 report, ISO/IEC 27001 certificate and scope); regulator access where required, for example by financial regulators' outsourcing rules, such as DORA Art. 30(3)(e) for ICT services supporting critical or important functions of EU financial entities | Reports only where law or policy requires an audit right |
| Subcontracting | Notice, objection, flow-down of the same obligations | Free subcontracting of core processing |
| Term, renewal, price | Initial term, auto-renewal, notice window to cancel, price increase limits | Auto-renewal with a long notice window; uncapped increases |
| Termination and exit | For convenience and for cause; export format and period; deletion certificate; transition help; switching charges, which some laws restrict (for example EU Data Act, Regulation (EU) 2023/2854, Art. 29: no switching charges for data processing services from 2027-01-12) | No retrieval period before deletion; exit fees not stated |
| Governing law and disputes | Law, venue, arbitration, language | Venue or law unacceptable under policy |

Customer terms (you are the vendor): check the same areas in reverse; every commitment must match what you measure and operate (the SLA you can evidence, the security you run, the locations and sub-processors you use).

Severity: **High** (beyond walk-away, uncapped exposure, or a legal requirement not met), **Medium** (outside the standard position, within the fallback), **Low** (drafting or clarity).

## Procedure
1. **Scope.** Contract type, your role (customer or vendor; controller or processor), the service, the data involved, term, the policy in force, and the signing deadline. Vendor tiering, SOC 2 report review, and questionnaire answers: `third-party-risk-assessment`.
2. **Collect** every document and version; register them with `source-provenance`.
3. **Precedence and definitions.** Note conflicts.
4. **Walk the checklist.** Quote each clause, compare it with the policy, rate the deviation; record a missing clause as a finding.
5. **Options** per deviation, with one Recommendation: accept, request the fallback, mitigate outside the contract (controls, insurance), or walk away.
6. **Regulatory flow-down.** Obligations from `regulatory-mapping` that the contract must carry (DPA, transfers, audit, incident notice).
7. **Residual risk.** Deviations the owner accepts go to the register with `risk-assessment`, naming the acceptor and the date.
8. **Key dates.** Signature deadline, start, renewal, cancellation notice deadline, price review.
9. **Counsel list** and summary.

## Output
| # | Area | Document and section | Clause (quoted) | Policy position | Deviation | Severity | Options | Recommendation | Counsel review |
|---|---|---|---|---|---|---|---|---|---|

Then: the non-legal-advice statement, signing blockers, missing documents, key dates, and items for qualified counsel.

## Quality checklist
- [ ] Every document incorporated by reference was read at a recorded version or date.
- [ ] Every finding quotes its clause with document and section, or records the clause as missing.
- [ ] Every deviation is rated against the stated policy, or labelled as measured against a reference position.
- [ ] Every High finding has options, one Recommendation, and a counsel review flag.
- [ ] Renewal and notice dates are recorded as absolute dates.
- [ ] The non-legal-advice statement is present, and nothing was sent, accepted, or signed.

## Pitfalls
- Reviewing the order form but not the online terms, DPA, or policies it incorporates.
- Treating service credits as compensation while a sole-remedy clause removes every other remedy.
- Missing an auto-renewal because the cancellation notice deadline was never written down.
