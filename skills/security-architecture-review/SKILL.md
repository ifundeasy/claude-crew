---
name: security-architecture-review
description: Independently review a system design for security — identity, secrets, data protection, zero trust — with scored findings, fixes, and a GO or NO-GO verdict. Use before building a design that changes trust boundaries, or to assess an architecture.
---

# Security architecture review

## Rules
- Independent: never review a design you authored or materially shaped; say so and ask the orchestrator for another reviewer. Writing the threat model for a design does not make you its author.
- Review one identified version: path plus commit, version, or SHA-256. The verdict covers that version only; a changed design needs a new review.
- Evidence first: the design, the threat model, configuration, infrastructure code, and policies. A control the design asserts but nothing shows counts as absent when scoring.
- Severity and verdict follow [severity-scale.md](severity-scale.md), without exception.
- Never read or quote secret values; name a secret and where it lives.

## Review areas
| Area | Check | Typical evidence |
|---|---|---|
| Authentication | Every human, workload, and pipeline identity is named; one identity provider per population; phishing-resistant MFA for administrators; service-to-service authentication by workload identity or mTLS, not shared static keys; session and token lifetimes and revocation stated | Identity provider configuration, authentication flows, token settings |
| Authorisation | Model stated (role-, attribute-, or relationship-based); enforced on the server at one central point, deny by default; object- and tenant-level checks; administrative functions separated, strongly authenticated, and audited | Policy code, middleware, role matrix |
| Secrets | Inventory by name; identity federation before static secrets; store, injection, scope, and rotation per `secrets-management` | Secret inventory, pipeline and manifest references |
| Data protection | Classification per store and flow; TLS with certificate verification in transit; encryption at rest with keys whose owner, policy, and rotation are known; minimisation and retention; backups encrypted and unreachable by the production identity | Data map, key policies, backup design (`key-management`) |
| Network segmentation | Zones by trust level and environment; default-deny ingress and egress; private endpoints for data stores; administrative access through an identity-aware path, never open administrative ports | Network diagram, security groups, network policies (`network-exposure-review`) |
| Blast radius | For each identity and component, what a compromise reaches; separate accounts, projects, or clusters per environment; credentials scoped per consumer; break-glass access defined, alerted, and tested | Account structure, IAM, network paths |
| Defence in depth | Each Critical or High threat is stopped by at least two independent controls (guidance, not a standard); no single control whose failure exposes a Critical asset | Threat model mitigations |
| Logging and detection | Authentication events, authorisation failures, administrative actions, and sensitive-data access logged with who, what, when, and from where; logs centralised, tamper-resistant, and outside the producing account's control; retention stated; detections exist for the top threats | Log pipeline, retention settings, detection inventory (`logging-architecture`; coverage: `detection-coverage-mapping`) |
| Supply chain | Dependencies, images, and CI actions pinned; build provenance and signature verification before deploy (SLSA v1.2, slsa.dev/spec, accessed 2026-11-28); least-privilege CI identities; third-party and vendor access scoped and reviewed | Lock files, pipeline configuration, vendor list |
| Zero trust | The tenets below | As listed |

## Zero-trust tenets
NIST SP 800-207, *Zero Trust Architecture*, August 2020, section 2.1 (doi.org/10.6028/NIST.SP.800-207; final, with no revision or withdrawal listed on csrc.nist.gov, accessed 2026-11-28):

| Tenet (abridged) | Review question |
|---|---|
| 1. All data sources and computing services are considered resources | Are SaaS services, devices, and pipelines in the inventory and the model? |
| 2. All communication is secured regardless of network location | Is any flow trusted because it is internal? Is TLS with source authentication used inside the network too? |
| 3. Access to individual resources is granted on a per-session basis | Does authenticating to one resource grant access to another? Is each grant least privilege? |
| 4. Access is determined by dynamic policy | Does policy use identity, workload, and device or environment attributes rather than network location alone? |
| 5. The enterprise monitors the integrity and security posture of all owned and associated assets | Is asset posture (patch level, managed state) an input to access decisions? |
| 6. Authentication and authorisation are dynamic and strictly enforced before access is allowed | Are sessions re-evaluated: token lifetime, revocation, step-up for sensitive actions? |
| 7. The enterprise collects information about assets, network, and communications to improve its security posture | Do logs and telemetry feed policy and detection? |

## Procedure
1. **Independence.** Confirm you did not author or shape the design; otherwise stop and report.
2. **Identify** the artifact: path, version or commit, and the SHA-256 you computed for the file reviewed.
3. **Inputs.** Requirements and non-functional targets (`nfr-specification`), data classification, threat model, current architecture, and the obligations the orchestrator names. No threat model: build one with `threat-modeling` first. Missing targets: ask; never invent them.
4. **Walk the areas.** Mark each area assessed, not applicable (with reason), or Not assessed (with the missing evidence).
5. **Blast-radius walk.** Assume each identity and each internet-facing component is compromised in turn; trace what it reaches through IAM, network, and data paths; record the control that stops it, or the gap. Run `iam-policy-review` on identities that reach Critical assets.
6. **Findings.** Per finding: area, evidence location, R and I with reasons, severity, consequence, concrete fix, and the security requirement it should become (`security-requirements`).
7. **Verdict** by the scale's rules, naming the artifact identity.
8. **Hand over** through the orchestrator: decisions as options with one Recommendation (`decision-record`), residual risks to the register (`risk-assessment`), fixes to the design owner. The non-security parts of a design go to `design-review`.

## Output
```text
Verdict: GO | NO-GO — <one-line reason>
Artifact: <path> @ <commit or version>  sha256:<64 hex>
Reviewed: YYYY-MM-DD by security architect; author <role>
Covers: this exact version only. A changed design needs a new review.
```

| # | Severity (R, I) | Area | Evidence | Finding | Consequence | Fix |
|---|---|---|---|---|---|---|

Then: area coverage (assessed, not applicable, Not assessed); blast radius (compromised identity or component → what it reaches → stopping control or gap); zero-trust answers; follow-ups for Medium findings (finding, owner, due date).

## Quality checklist
- [ ] Independence confirmed; the artifact's path, version, and SHA-256 are in the verdict.
- [ ] Every area is assessed, not applicable with a reason, or Not assessed with the missing evidence.
- [ ] The blast radius is traced for every identity and internet-facing component.
- [ ] Every finding has evidence, R and I with reasons, a severity from the scale, and a concrete fix.
- [ ] The verdict follows the scale's rules exactly.

## Pitfalls
- Reviewing the diagram and not the configuration and policies that implement it.
- Accepting "internal network only" as an authentication or authorisation control.
- Issuing GO with conditions that change the design; that is a NO-GO and a new review of the changed version.
