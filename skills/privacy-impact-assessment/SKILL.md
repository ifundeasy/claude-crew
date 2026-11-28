---
name: privacy-impact-assessment
description: Run a data protection impact assessment (DPIA) under the laws in scope — screening, necessity, risks to individuals, measures, residual risk. Not legal advice. Use before high-risk personal data processing, or when asked if a DPIA is needed.
---

# Privacy impact assessment

## Rules
- Compliance analysis, not legal advice. Applicability, lawful basis, and the prior-consultation decision go to legal and compliance counsel through the orchestrator; the advice of the data protection officer (DPO) or equivalent role is recorded where a law requires it (for example GDPR Art. 35(2)).
- Before processing starts, and reviewed when the risk changes, as the laws in scope require (for example GDPR Art. 35(1) and 35(11)). A DPIA started after go-live is a finding.
- Risks are to individuals' rights and freedoms, not to the organisation. Organisational risks go to the risk register separately with `risk-assessment`.
- Record the screening even when no DPIA is needed, with the reasons (WP248 rev.01). When unclear, do the DPIA (WP248 rev.01).
- Minimise personal data in the DPIA itself: categories and counts, never real records or names of data subjects.
- Never consult the authority, publish, or contact data subjects; prepare the pack and hand it to the orchestrator.
- Verify each article live with `regulatory-mapping` rules: official text, version, URL, access date. The jurisdictions and laws in scope come from `regulatory-mapping`; none is assumed, and counsel confirms them.

## Screening
Method baseline: the WP248 rev.01 criteria (Article 29 Working Party, last revised 2017-10-04, endorsed by the EDPB at its first plenary), widely used as good practice beyond the EU. Then apply each jurisdiction's own triggers, authority lists, and thresholds from `regulatory-mapping`; where they differ, the stricter one decides. GDPR mapping verified 2026-11-28 (gdpr-info.eu; official text on EUR-Lex).

| WP248 rev.01 criterion | Example mapping: GDPR |
|---|---|
| Evaluation or scoring, including profiling | Art. 35(3)(a) |
| Automated decision with legal or similarly significant effect | Art. 35(3)(a); Art. 22 |
| Systematic monitoring | Art. 35(3)(c) (publicly accessible area, large scale); user behaviour baselines (`anomaly-baselining`) are an example |
| Sensitive or highly personal data | Art. 35(3)(b); Art. 9(1), Art. 10 |
| Large scale | Art. 35(3)(b) and (c) |
| Matching or combining datasets | — |
| Vulnerable data subjects (children, employees, patients) | Recital 75 |
| Innovative use of new technology | Art. 35(1) "new technologies"; Recitals 89, 91 |
| Prevents exercising a right or using a service or contract | Art. 22; Recital 91 |

- WP248 rev.01: "In most cases, a data controller can consider that a processing meeting two criteria would require a DPIA"; one criterion can be enough. Under the GDPR, Art. 35(3) cases and processing on the national authority's Art. 35(4) list always require one.
- Other laws set their own triggers, and a single listed case can be enough. Record, per jurisdiction, which trigger was met.

Examples of DPIA-type duties. Names and triggers are summarised and were not checked against the official text; read it before relying on any row.

| Jurisdiction | Assessment | Typical trigger |
|---|---|---|
| EU, UK | DPIA, GDPR and UK GDPR Art. 35 | Likely high risk; the Art. 35(3) cases; the authority's list |
| US states (for example Colorado, Virginia) | Data protection assessment | Targeted advertising, sale of personal data, certain profiling, sensitive data |
| Brazil | Data protection impact report, LGPD | On the authority's request and for certain processing |
| China | Personal information protection impact assessment, PIPL | Sensitive data, automated decision-making, cross-border provision, and other listed cases |
| India | Periodic DPIA, DPDP Act 2023 | Significant data fiduciaries |
| Indonesia | DPIA, Law No. 27 of 2022, Art. 34 | High-risk processing; Art. 34(2) lists the cases |

## Procedure
Steps 2, 4, 5, and 6 cover the minimum content most DPIA laws require (for example GDPR Art. 35(7)(a)–(d)).

1. **Screen** with the table; record criteria met, the decision, and who decided.
2. **Describe the processing:** purposes, lawful basis (from counsel), data subjects and counts, data categories, sources, recipients, processors and sub-processors, transfers and locations, retention, systems, and a plain Mermaid data flow diagram.
3. **Confirm the inventory.** Run `sensitive-data-scan` on schemas, sample exports, logs, analytics events, and support tooling the owner supplies; reconcile with the declared inventory. Undeclared data is a finding.
4. **Necessity and proportionality:** each field justified by a purpose; purpose limitation; accuracy; retention periods from the retention owner (`data-retention`); transparency notice; data subject rights and how they are served; processors under contract (`contract-review`); transfer mechanism.
5. **Risks to individuals:** for each source (illegitimate access, unwanted change, loss, excessive collection, function creep, unfair or opaque decisions, re-identification), the harm to the person, likelihood from `risk-assessment` scales, and severity from the table below.
6. **Measures:** legal, organisational, technical; each mapped to a control in `control-mapping`, with owner role and due date.
7. **Residual risk** per risk after measures. Residual risk rated High or Critical on the shared rating is a candidate for prior consultation where a law in scope requires it (for example GDPR Art. 36(1)); take the authority's response period from the text. Give options with one Recommendation: reduce further, change the design, consult, or do not proceed.
8. **Consult and record**: the advice of the DPO or equivalent role and whether it was followed (with reasons); data subjects' views where appropriate (for example GDPR Art. 35(9)); security, the processor, and the system owner.
9. **Sign-off** by the controller's accountable owner accepting residual risk, with date, review date, and review triggers. Propose a public summary where it builds trust (WP248 rev.01 suggests it; not required).

## Severity for individuals
Guidance; replace with the scale the DPO or authority prescribes.

| Score | Label | Example harm |
|---|---|---|
| 1 | Negligible | Brief inconvenience, easily overcome |
| 2 | Limited | Annoyance, time lost, re-entering data |
| 3 | Significant | Financial loss, distress, or loss of a service, overcome with difficulty |
| 4 | Serious | Discrimination, identity fraud, job loss, lasting financial or psychological harm |
| 5 | Severe or irreversible | Physical harm, danger to life or liberty, irreversible financial ruin |

## Output
The DPIA per [dpia-template.md](dpia-template.md). Risk table:

| ID | Risk source and harm to individuals | L | S | Score | Measures (control IDs) | Residual L | Residual S | Residual score | Owner role | Due |
|---|---|---|---|---|---|---|---|---|---|---|

Then the prior-consultation decision with options, the DPO's advice, sign-off, review triggers, and items for qualified counsel.

## Quality checklist
- [ ] Screening is recorded with criteria met and the decision, including a "no DPIA" decision.
- [ ] Every article cited is verified live with URL and access date; a source that could not be read directly is marked secondary.
- [ ] The data inventory was confirmed with `sensitive-data-scan`; undeclared data is listed.
- [ ] Every data field has a purpose; retention, rights handling, processors, and transfers are covered.
- [ ] Every risk is to individuals, scored, and has measures mapped to controls with owners and dates.
- [ ] Residual risk, the prior-consultation decision, the DPO's advice, sign-off, and the non-legal-advice statement are present.

## Pitfalls
- Writing the DPIA after launch to document a decision already taken.
- Scoring risks to the company (fines, reputation) instead of harm to the people whose data is processed.
- Trusting the declared data inventory when logs, analytics, and support tools hold more.
