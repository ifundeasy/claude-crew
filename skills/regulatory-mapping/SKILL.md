---
name: regulatory-mapping
description: Identify which laws, regulations, and binding standards apply to a system or activity and build an obligations register with controls and verified citations. Not legal advice. Use when scoping a product, market, or vendor, or before a DPIA or audit.
---

# Regulatory mapping

## Rules
- Compliance analysis, not legal advice. Every register says so. Applicability decisions, and every "does not apply", go to qualified counsel for the jurisdiction before anyone relies on them.
- Jurisdiction-neutral. No country's or region's law is the default. The jurisdictions in scope come from the facts (establishment, data subjects' locations, markets, sector, contracts); every instrument named in this skill is an example to test, not a presumption.
- Cite the official text: instrument, article and paragraph, version or consolidation date, URL, and access date, from the official legislation portal or gazette of each jurisdiction (for example EUR-Lex for EU law, legislation.gov.uk, govinfo.gov or eCFR for US federal law, Singapore Statutes Online, peraturan.go.id for Indonesia). Law-firm summaries, aggregators, and AI answers are leads; translations are labelled unofficial; a source that cannot be read directly is labelled secondary.
- Verify live each time. Laws are amended, implementing rules are issued later, and courts and regulators reinterpret them; check the consolidation date and recent decisions and guidance before relying on a provision.
- Applicability is conditional. Write the scope condition and the fact that meets it. A missing fact makes the candidate **unknown**, with the question that resolves it; never assume it away.
- Quote deadlines, thresholds, and penalties from the text; never round, convert, or recall them.
- Standards that bind by contract (card-scheme or acquirer agreements, customer contracts) are obligations too; record the contract as the source.

## Triggers
The candidate column is what to look for in every jurisdiction in scope. The examples span regions, are not exhaustive, and are never defaults; confirm each one's current version and scope article live. Each candidate still needs its scope test.

| Trigger fact | Questions | Candidate instruments (each jurisdiction in scope) | Examples |
|---|---|---|---|
| Personal data | Whose data, where the subjects are, where the organisation is established, to whom goods or services are offered, whether behaviour is monitored | The data protection law of each jurisdiction where the organisation is established or the data subjects are, and of any jurisdiction whose law reaches processing from abroad | EU GDPR, Regulation (EU) 2016/679, Art. 3; UK GDPR and Data Protection Act 2018; US state privacy laws such as the California Consumer Privacy Act as amended by the CPRA; Brazil LGPD, Law No. 13,709/2018; China PIPL; India Digital Personal Data Protection Act 2023; Singapore PDPA 2012; Indonesia Law No. 27 of 2022 |
| Special or sensitive categories, children | Health, biometric, genetic, criminal records, children's data, financial data | The special-category, sensitive-data, and children's-data rules of each data protection law in scope; sector health-data and children's online privacy laws | GDPR Art. 8 and 9; US HIPAA for health data of covered entities; US COPPA for online services directed to children |
| Transfers and hosting location | Where data is stored and accessed from; sub-processors and their countries | Cross-border transfer rules and data localisation laws of each jurisdiction in scope, including sector localisation rules | GDPR Art. 44–49 with standard contractual clauses in Commission Implementing Decision (EU) 2021/914; UK International Data Transfer Agreement; China PIPL cross-border transfer rules; financial-sector localisation rules |
| Electronic transactions and signatures | Contracts concluded online, e-signatures, operating an electronic system | The electronic transactions and e-signature law of each jurisdiction in scope | EU eIDAS, Regulation (EU) No 910/2014 as amended by Regulation (EU) 2024/1183; US ESIGN Act and state UETA laws; national laws based on the UNCITRAL Model Law on Electronic Signatures |
| Security and incidents | Essential or important entity, critical infrastructure, financial entity, listed company, product with digital elements | Cybersecurity, critical-infrastructure, breach-notification, and securities-disclosure rules of each jurisdiction in scope | EU NIS2, Directive (EU) 2022/2555, through national law; EU DORA, Regulation (EU) 2022/2554; EU Cyber Resilience Act, Regulation (EU) 2024/2847; US SEC cybersecurity incident disclosure (Form 8-K Item 1.05) for registrants; US state breach-notification laws; Singapore Cybersecurity Act 2018 |
| Sector | Banking, payments, insurance, health, telecommunications, public sector | The rules of each sector regulator in scope (central bank, financial services, health, telecommunications authority); PCI DSS by contract for card data, at the current version in the PCI SSC document library | Financial regulators' outsourcing and technology-risk rules; health-data rules; public-sector hosting rules |
| Artificial intelligence | Providing or deploying AI systems | AI-specific laws, regulations, and binding guidance in each market | EU AI Act, Regulation (EU) 2024/1689; China's interim measures for generative AI services; US state AI laws |
| Other | Consumer protection, accessibility, records retention and tax, employment, export control | Identify with counsel for each jurisdiction | — |

## Procedure
1. **Facts.** System and purpose; data inventory (types, subjects, volumes as counts); data flows and locations, including sub-processors; legal entities and establishments; markets and users; sector; activities. Every missing fact is an open item with an owner.
2. **Candidates** from the trigger table, existing registers, and the compliance owner.
3. **Scope test** per candidate: quote the scope article; decide applies, does not apply, or unknown, with the fact relied on. Record the organisation's role under each (controller, processor, provider, deployer, financial entity).
4. **Extract obligations** as atomic statements with article and paragraph, quoting any deadline or threshold.
5. **Map to controls.** The existing control, its owner role, and the evidence that it operates; no control is a gap. Retention periods feed `data-retention`. Use control IDs from `control-mapping`; one control may satisfy many obligations.
6. **Reconcile overlaps.** Where regimes set different rules for the same event, record both and propose the route that satisfies all; counsel confirms. Example: one personal data breach can start different clocks for the authority, data subjects, sector regulators, securities regulators, and contract counterparties in each jurisdiction in scope; record each and plan to meet the earliest. Incident clocks and drafts: `incident-communication`.
7. **Gaps to risks** with `risk-assessment`: options and one Recommendation per gap.
8. **Watch list.** Effective dates, transition periods, pending implementing rules, and reviews with dates. Example: a transition period between a law's enactment and its enforcement date, or implementing regulations announced but not yet issued.
9. **Counsel list.** Each applicability decision and gap counsel must confirm, with the date it is needed by.

## Output
Applicability table:

| Instrument and version | Scope article | Decision | Fact relied on | Role | Open facts |
|---|---|---|---|---|---|

Obligations register:

| ID | Instrument | Article | Obligation | Applies because | Role | Deadline or threshold (quoted) | Control | Owner role | Evidence | Status | Verified (URL, date) |
|---|---|---|---|---|---|---|---|---|---|---|---|

Example row: `OB-001` · `<instrument and version>` · `<article(paragraph)>` · Notify the supervisory authority of a personal data breach · `<scope fact, e.g. customers resident in the jurisdiction, processed as controller>` · Controller · `"<deadline quoted from the official text>"` · Incident response runbook notification step · Privacy owner · Runbook and last drill record · Partial · `<official URL>`, `<access date>`.

Status: met, partial, gap, unknown. Then: the non-legal-advice statement, gaps with options and one Recommendation, the watch list, and items for qualified counsel.

## Quality checklist
- [ ] Every applicability decision quotes the scope article and names the fact relied on; unknowns are listed with their question.
- [ ] Every obligation cites article and paragraph from the official text, with version and access date, and checks for amendments and court decisions.
- [ ] Every obligation has a control or is marked as a gap, with an owner role and evidence.
- [ ] Deadlines and thresholds are quoted, not paraphrased.
- [ ] Overlaps are reconciled, and every gap has options and one Recommendation.
- [ ] The non-legal-advice statement and the counsel review list are present.

## Pitfalls
- Citing a summary, a translation, or an outdated version instead of the current official text.
- Concluding "does not apply" because the organisation is established elsewhere, ignoring extraterritorial scope.
- Treating one jurisdiction's law, often the home country's or the EU's, as the default for every market.
- A register with obligations but no control, owner, or evidence, so nobody can act on it.
