---
name: secure-code-review
description: Independently review a diff or component for security defects — source-to-sink data flow, authorisation, injection, crypto misuse, and secrets — with CWE-tagged findings and a GO or NO-GO verdict. Use before risky changes merge or to audit code.
---

# Secure code review

## Rules
- Independent: never review code you wrote or shaped; say so and ask the orchestrator for another reviewer.
- Review one identified change: `<base-sha>...<head-sha>`, or path plus commit for a component. The verdict covers that range only; new commits need a delta review.
- A finding needs a traced path: the source, every transformation and check on the way, and the sink. A suspicion without a path is a question, not a finding.
- Severity and verdict follow [severity-scale.md](../security-architecture-review/severity-scale.md) mechanically. Record a CVSS v4.0 vector only as a reference — for a published advisory, or when the finding will be published as one — with its nomenclature (`CVSS-B`, `CVSS-BT`, `CVSS-BE`, `CVSS-BTE`). CVSS v4.0 is the current version (first.org/cvss, accessed 2026-11-28); its Base score rates intrinsic severity and FIRST asks consumers to add Threat and Environmental metrics.
- Map each finding to the most specific CWE whose mapping usage is Allowed. Avoid Discouraged entries (CWE-20, CWE-200, CWE-284, CWE-285, CWE-287, CWE-330, CWE-400, CWE-693) when a lower-level entry fits. CWE 5.0 (released 2026-10-28) removed common names from titles and deprecated CWE-613; copy the ID and name from the entry (cwe.mitre.org, accessed 2026-11-28).
- Write exploit scenarios; never run them against a deployed system. Confirming exploitability on a live target belongs to the offensive security engineer within an authorised scope (`pentest-scoping`, `web-app-pentest`).
- Never print a secret found in code: record location, type, and length only, and route it through `secret-scanning`.
- Fixes follow the controls in `secure-coding`. You propose them; the owning engineer applies them.

## Check areas
| Area | Look for | CWE (examples) | OWASP |
|---|---|---|---|
| Authorisation | Route or handler without a server-side check; check only in the UI; object or tenant ID from the request without an ownership check; role or price taken from the client | CWE-862, CWE-863, CWE-639 | A01:2025 |
| Mass assignment | Request bound straight to a model with privileged fields (role, owner, tenant, price) | CWE-915 | A08:2025 |
| Authentication and session | Missing authentication on a function; unthrottled guessing; session not renewed at login; hard-coded or default credentials; weak recovery | CWE-306, CWE-307, CWE-384, CWE-798, CWE-1392, CWE-640 | A07:2025 |
| CSRF and cookies | Cookie-authenticated state change without CSRF protection; missing `Secure`, `HttpOnly`, or `SameSite` | CWE-352, CWE-614, CWE-1004, CWE-1275 | A01:2025, A02:2025 |
| Query injection | SQL, LDAP, XPath, or NoSQL built from strings; dynamic identifiers not allow-listed | CWE-89, CWE-90, CWE-643 | A05:2025 |
| Command and code injection | Shell invocation with input; argument injection; `eval`, dynamic import, expression language | CWE-78, CWE-88, CWE-94, CWE-917 | A05:2025 |
| Cross-site scripting | Auto-escaping bypassed (`innerHTML`, `dangerouslySetInnerHTML`, `v-html`, a `safe` filter); encoding for the wrong context | CWE-79 | A05:2025 |
| Template injection | Input used as the template rather than as template data | CWE-1336 | not mapped |
| Deserialisation | Native object deserialisation or unsafe YAML loaders on untrusted data | CWE-502 | A08:2025 |
| XML | External entities or DTD processing enabled | CWE-611, CWE-776 | A02:2025 |
| SSRF | Server-side fetch of a user-influenced URL; host checked before DNS resolution or redirects | CWE-918 | A01:2025 |
| Files and paths | Client file names or relative paths joined to a base without a canonical-path check; upload type trusted from name or header | CWE-22, CWE-434 | A01:2025, A06:2025 |
| Open redirect | Redirect target from input without an allow-list | CWE-601 | A01:2025 |
| Cryptography | Broken or risky algorithm, ECB, static IV, non-CSPRNG tokens, fast or unsalted password hashing, certificate verification off | CWE-327, CWE-328, CWE-338, CWE-916, CWE-295 | A04:2025, A07:2025 |
| Errors | Internals in responses; an exception path that skips the check and continues | CWE-209, CWE-636 | A10:2025 |
| Logging | Security events not logged; secrets or personal data logged; unneutralised input in log lines | CWE-778, CWE-532, CWE-117 | A09:2025 |
| Resource limits | Unbounded body, upload, page, or batch size; catastrophic regex backtracking; costly calls without a rate limit | CWE-770, CWE-1333 | API4:2023 |

OWASP categories are the CWE mappings published on top10.owasp.org/2025 and, for resource limits, the OWASP API Security Top 10 2023 (both accessed 2026-11-28).

## Procedure
1. **Identify.** The brief or pull request, `<base-sha>...<head-sha>`, `git diff --stat`, the author's role, and the threat model and security requirements if they exist. Confirm independence.
2. **Attack surface.** List every entry point the change adds or reaches — routes, RPC methods, GraphQL resolvers, consumers, scheduled jobs, CLI commands, webhooks, file and archive parsers — with the trust boundary it crosses, the caller identity, and the data class. A new boundary, identity, or data class without a threat model: build one with `threat-modeling` or flag it for the security architect.
3. **Source to sink.** Sources: parameters, headers, cookies, bodies, uploads, webhook and queue payloads, third-party responses, and stored data a user wrote. Follow each through calls, framework binding, and storage to every sink in the check areas, including sinks in unchanged code the diff now reaches. Note each validation, encoding, and check and whether it fits that sink's context.
4. **Authorisation per path.** For every new or changed route and object access: authenticated, which permission, object and tenant ownership checked on the server. Compare with sibling paths: list against fetch by ID, update, delete, export, bulk, admin, background job.
5. **Walk the remaining check areas** on the diff and the code it calls.
6. **Tools.** Run the static analysis and secret scanners already installed and configured for the project, locally and in check mode; record tool, version, rule set, and result. Output is a list of candidates: triage each. Never add an ignore without reason, scope, owner, and expiry.
7. **Findings.** One per root cause, with the Output fields. Write the exploit scenario as *As <actor>, I <steps>, so that <harm>* (the abuse-case form in `threat-modeling`). The fix is a diff or precise instruction plus a negative test that fails before the fix and passes after.
8. **Verdict** by the scale's rules. Hand over through the orchestrator: fixes to the owning engineer; Medium follow-ups with owner and due date; acceptance of a High to the named risk owner (`risk-assessment`); design flaws to the security architect or tech lead. For the merge gate in `code-change-review`, Critical and High are Blockers.

## Output
```text
Verdict: GO | NO-GO — <one-line reason>
Change: <repository> <base-sha>...<head-sha> (<n> files, <n> changed lines)
Reviewed: YYYY-MM-DD by application security engineer; author <role>
Covers: this exact range only. New commits need a delta review.
```

| # | Severity (R, I) | CWE | OWASP | Location | Source → sink | Exploit scenario | Fix and negative test | CVSS (reference) |
|---|---|---|---|---|---|---|---|---|

Then: entry points reviewed (entry point, boundary, authentication, authorisation, result); check areas assessed, not applicable with a reason, or Not assessed with the missing evidence; tools run (name, version, result); open questions; Medium follow-ups (finding, owner, due date).

## Quality checklist
- [ ] Independence confirmed; the verdict names the exact commit range.
- [ ] Every entry point the change adds or reaches has its authentication and authorisation recorded.
- [ ] Every finding has a traced source-to-sink path, a CWE at the most specific allowed level, R and I with reasons, a severity from the scale, an exploit scenario, and a fix with a negative test.
- [ ] Every check area is assessed, not applicable with a reason, or Not assessed with the missing evidence.
- [ ] No secret value, payload run against a live system, or unrecorded ignore.
- [ ] The verdict follows the scale's rules exactly.

## Pitfalls
- Reviewing only the changed lines while the vulnerable sink sits in unchanged code the diff now reaches.
- Trusting validation that fits one context (HTML) at a sink with another (SQL, shell, URL, path).
- Mapping everything to CWE-20 or CWE-284, which tells the engineer nothing about the fix.
