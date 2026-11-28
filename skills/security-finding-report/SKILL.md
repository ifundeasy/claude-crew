---
name: security-finding-report
description: Write confidential security test reports and findings — CWE, exploit scenario, safe reproduction, masked evidence, severity, CVSS, fix, and retest status. Use after a penetration test or exploit confirmation, for interim notices, and at retests.
---

# Security finding report

## Rules
- Fields match `secure-code-review`, so findings from review and testing merge into one register: CWE at the most specific allowed level (its CWE rule), R and I with reasons, severity from [severity-scale.md](../security-architecture-review/severity-scale.md), exploit scenario as *As <actor>, I <steps>, so that <harm>*, and a fix with a negative test.
- Severity and any verdict follow the scale mechanically. CVSS is a reference beside it, never the ranking.
- CVSS v4.0 is current (first.org/cvss, accessed 2026-11-28; specification v1.2, 2024-06-18). Write the full vector (`CVSS:4.0/AV:…/AC:…/AT:…/PR:…/UI:…/VC:…/VI:…/VA:…/SC:…/SI:…/SA:…`) and label the score with its nomenclature: `CVSS-B` (Base), `CVSS-BT`, `CVSS-BE`, or `CVSS-BTE`. Base metrics describe the vulnerability; Threat and Environmental metrics are set by the consuming organisation. Add Exploit Maturity only from threat intelligence: Not Defined scores as Attacked, and a private proof of concept from this test is not "publicly available" (POC). Set SC, SI, and SA to None when nothing outside the vulnerable system is affected.
- Reproduction steps are safe: they name test accounts by role, synthetic data, and the minimal request; they never contain real data, secrets, or working tokens, and they work only against the authorised environment.
- Evidence is masked (tokens, cookies, secrets, personal data) and stored under the record's retention rule. A report never contains a secret value; a secret found during testing is a Critical finding routed for rotation.
- Confidential: recipients by role from the authorisation record only; no disclosure, publication, ticket attachment with raw evidence, or sharing outside them. Run `sensitive-data-scan` on the report before handing it over.
- The tester never closes, downgrades, or accepts a finding. Status changes only with retest evidence; acceptance of a High is the named risk owner's through `risk-assessment`; Critical findings are fixed, not accepted.

## Finding fields
| Field | Content |
|---|---|
| ID | `SEC-YYYY-NNN`, stable across retests; the regression test carries it |
| Title | Weakness and location in one line, no exploit detail |
| CWE | ID and name copied from the entry |
| OWASP | Top 10:2025 category; API Security Top 10 2023 item for APIs |
| Affected component | Service, endpoint or function, version or commit, environment tested |
| Exploit scenario | *As <actor>, I <steps>, so that <harm>* |
| Reproduction | Numbered safe steps with test-account roles and synthetic data |
| Evidence | Masked request and response, timestamp (local and UTC, `operating-principles` §9), evidence file reference |
| Severity | R, I with reasons; severity from the scale |
| CVSS (reference) | Vector, score, nomenclature |
| Impact | What an attacker gains in this system, data class affected, blast radius |
| Fix | Diff or precise instruction at the owning layer, per `secure-coding` |
| Regression test | Test name and path from `exploit-to-test`; fails before, passes after |
| Status | Open, fixed awaiting retest, retest passed, retest failed, accepted (by, date, expiry) |
| Owner and due date | From the organisation's vulnerability SLA |

## Procedure
1. **Interim notice.** For each confirmed High or Critical, send ID, title, severity, affected component, and immediate containment advice to the orchestrator within the record's reporting rule; no reproduction detail beyond what the owner needs.
2. **Write each finding** with every field above; one finding per root cause, with the sibling paths it affects.
3. **Score** R, I, and severity from the scale; add the CVSS vector as reference.
4. **Coverage and limitations** from the `web-app-pentest` coverage record: areas tested, not tested and why, accounts and roles used, build and environment, window (local and UTC), stop events, and what a black-box or time-boxed test cannot show.
5. **Executive summary**: objective, scope, counts by severity, the top risks in plain language, and decisions needed, each with options and one Recommendation.
6. **Check and hand over**: run `sensitive-data-scan`, mark the report confidential, and hand it to the orchestrator for the named recipients.
7. **Retest**: run the linked regression test and the reproduction on the fixed build within the authorised window; update status with evidence and date; keep the report's history.

## Output
One confidential document per test, in this order:

1. **Header**: document ID and version, authorisation record ID, version, and signature date, targets with environment and build, test window (local and UTC), methodology (OWASP WSTG v4.2, OWASP API Security Top 10 2023, severity scale name, CVSS v4.0 as reference), tester role, recipients by role.
2. **Executive summary**: objective, result in one to three sentences, counts by severity, top risks in plain language, decisions needed with options and one **Recommendation**.
3. **Scope, coverage, and limitations**: the coverage table (area, WSTG and API IDs, tested, not tested with reason, findings), accounts and roles used, stop events, artefacts removed, limitations.
4. **Findings table**, then one block per finding with every field above:

| ID | Title | Severity (R, I) | CWE | Component | CVSS (reference) | Regression test | Status | Owner, due |
|---|---|---|---|---|---|---|---|---|

5. **Retest log**:

| Date | Build | Finding ID | Test result | Reproduction result | New status |
|---|---|---|---|---|---|

6. **Handling**: evidence location and access, retention period, destruction method and due date.

## Quality checklist
- [ ] Every finding has all fields, a severity from the scale with R and I reasons, and a CVSS vector labelled with its nomenclature.
- [ ] Every finding links a regression test that failed on the vulnerable build.
- [ ] Reproduction steps use test accounts and synthetic data only; evidence is masked.
- [ ] Coverage, limitations, and not-tested areas are stated with reasons.
- [ ] The report passed `sensitive-data-scan`, is marked confidential, and lists recipients by role.
- [ ] Status changes are backed by retest evidence with dates.

## Pitfalls
- Ranking by CVSS Base score alone, so an internet-reachable cross-tenant read ranks below an internal admin-only issue.
- Reproduction steps that only work with the tester's session or real customer data, so engineers cannot rerun them safely.
- An executive summary that lists findings without the decisions and owners leadership must act on.
