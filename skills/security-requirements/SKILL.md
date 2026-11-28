---
name: security-requirements
description: Derive testable security requirements from the threat model, obligations, and OWASP ASVS — shall-statements with sources, priority, and verification method, traced to tests. Use when a design, feature, or procurement needs security requirements.
---

# Security requirements

## Rules
- Each requirement is one testable shall-statement with a verification method and the evidence that proves it passed. "Secure", "robust", and "industry standard" are not requirements.
- Every requirement has at least one source: a threat ID, a regulation or contract clause, or a standard requirement ID. Never invent an ID or quote a clause you have not read.
- Verification standard: OWASP ASVS 5.0.0, released 2025-05-30 (asvs.owasp.org, accessed 2026-11-28); check for a newer version before use. Cite requirements in the versioned form the project recommends, `v5.0.0-<chapter>.<section>.<requirement>`, and copy IDs from the standard itself (the published files at github.com/OWASP/ASVS), never from memory.
- Legal and contractual obligations come from the legal or compliance owner through the orchestrator (`regulatory-mapping`); this skill turns them into requirements and does not interpret law.
- State behaviour, not products: "shall reject…", not "shall use product X".
- Measurable security targets (patch times, audit coverage) use the `nfr-specification` scenario format; user-facing conditions go into `acceptance-criteria`.

## ASVS 5.0.0 levels
| Level | Intended use (OWASP ASVS 5.0.0, "What is the ASVS") |
|---|---|
| L1 | Minimum baseline and first-layer defences; about 20% of the requirements |
| L2 | "Most applications should be striving to achieve this level"; L1 plus L2 is about 70% of the requirements |
| L3 | Applications that must demonstrate the highest level of security; defence in depth and hard-to-implement controls |

Choose a level per component from its data class, exposure, and obligations, and record the reason.

## ASVS 5.0.0 chapters
| Chapter | Applies when the component |
|---|---|
| V1 Encoding and Sanitization | Renders, stores, or forwards untrusted data |
| V2 Validation and Business Logic | Accepts input or enforces business rules |
| V3 Web Frontend Security | Serves a browser interface |
| V4 API and Web Service | Exposes an API |
| V5 File Handling | Accepts, stores, or serves files |
| V6 Authentication | Authenticates users |
| V7 Session Management | Keeps sessions |
| V8 Authorization | Controls access to functions or data |
| V9 Self-contained Tokens | Issues or accepts tokens such as JWTs |
| V10 OAuth and OIDC | Uses or provides OAuth or OpenID Connect |
| V11 Cryptography | Uses cryptography |
| V12 Secure Communication | Communicates over a network |
| V13 Configuration | Is deployed (always) |
| V14 Data Protection | Stores or processes sensitive data |
| V15 Secure Coding and Architecture | Always |
| V16 Security Logging and Error Handling | Always |
| V17 WebRTC | Uses WebRTC |

Chapter names from github.com/OWASP/ASVS, `5.0/en`, accessed 2026-11-28.

## Procedure
1. **Inputs.** Threat model (`threat-modeling`), security architecture review findings, data classes, the obligations the orchestrator supplies, non-functional requirements, and the components in scope.
2. **Level.** Choose the ASVS level per component, with the reason.
3. **From threats.** Every threat of Medium or higher severity gets at least one requirement that prevents, detects, or limits it.
4. **From obligations.** Every obligation becomes one or more requirements citing the clause.
5. **From the standard.** Select the applicable chapters and take their requirements at the chosen level; record each chapter that does not apply with the reason.
6. **Write** each requirement: one behaviour, its condition and scope, and its verification method — automated test (unit, integration, end-to-end, negative), inspection (configuration, code, policy), analysis (scan, dependency audit, threat model), or demonstration (walkthrough with the owner) — with the evidence that counts as a pass.
7. **Merge** duplicates where a threat, an obligation, and an ASVS requirement ask for the same control: one requirement, all sources listed.
8. **Prioritise** must, should, could. Must covers every High or Critical threat and every legal or contractual obligation.
9. **Trace** threat → requirement → test, and hand the set to the design owner and the tests to quality assurance through the orchestrator.

Example: *SR-07 — The orders API shall return HTTP 404 for an order whose tenant differs from the caller's tenant and log the attempt with the caller's identity and a correlation ID. Sources: T-04; ASVS V8 Authorization requirement at L2 (ID copied from the standard). Verification: automated negative integration test with two tenants; evidence: passing test in CI and the log entry.*

## Output
| ID | Requirement (shall) | Component | Sources (threat, clause, ASVS ID) | Level | Priority | Verification method | Evidence of pass | Status |
|---|---|---|---|---|---|---|---|---|

Then: the ASVS level per component with reasons; chapters not applicable with reasons; and the coverage line "Medium-or-higher threats without a requirement: <n>", which must be 0.

## Quality checklist
- [ ] Every requirement is one testable shall-statement with a verification method and evidence of pass.
- [ ] Every requirement names its sources; every ASVS ID is versioned and copied from the standard.
- [ ] Every Medium-or-higher threat traces to at least one requirement.
- [ ] Each component has an ASVS level with a reason; each skipped chapter has a reason.
- [ ] Must priority covers every High or Critical threat and every obligation.

## Pitfalls
- Pasting a whole ASVS level as the requirement set, unconnected to the system's threats and components.
- Requirements that name a product instead of the behaviour to verify.
- Unversioned ASVS IDs, which change meaning between versions.
