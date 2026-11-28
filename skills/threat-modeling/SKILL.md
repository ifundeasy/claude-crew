---
name: threat-modeling
description: Build or update a threat model for a system, feature, or change — data flow diagram, trust boundaries, STRIDE, LINDDUN, abuse cases, mitigations, residual risk. Use for any new or changed design crossing a trust boundary or handling sensitive data.
---

# Threat modeling

## Rules
- Answer the four questions of the Threat Modeling Manifesto: "What are we working on?", "What can go wrong?", "What are we going to do about it?", "Did we do a good enough job?" (threatmodelingmanifesto.org, accessed 2026-11-28).
- Model what exists or is decided, from evidence: code, configuration, infrastructure definitions, architecture documents, runbooks. Label anything else **Inferred:** and confirm it with the owner.
- One model per scope that fits on one diagram; split larger systems and link the models.
- Score threats with [severity-scale.md](../security-architecture-review/severity-scale.md); never rank by feel.
- A threat model is versioned with the system and updated when an update trigger (step 10) fires.

## STRIDE per element
| Threat | Property violated | Element types it applies to |
|---|---|---|
| Spoofing | Authentication | External entities, processes |
| Tampering | Integrity | Processes, data stores, data flows |
| Repudiation | Non-repudiation | External entities, processes; data stores that hold audit logs |
| Information disclosure | Confidentiality | Processes, data stores, data flows |
| Denial of service | Availability | Processes, data stores, data flows |
| Elevation of privilege | Authorisation | Processes |

Source: Shostack, "Uncover Security Design Flaws Using the STRIDE Approach", Figures 3 and 5 (shostack.org/files/essays/uncover.html, accessed 2026-11-28). Repudiation on audit-log stores is added here because tampering with them defeats non-repudiation. Per-element analysis misses threats that arise between elements, so also walk every trust-boundary crossing.

## LINDDUN for personal data
Where a privacy impact assessment is needed, continue with `privacy-impact-assessment`.
Where personal data flows, apply the seven LINDDUN threat types to the same diagram (linddun.org/threat-types, accessed 2026-11-28):

| Threat type | Meaning |
|---|---|
| Linking | Associating data items or user actions to learn more about an individual or group |
| Identifying | Learning the identity of an individual through leaks, deduction, or inference |
| Non-repudiation | Being able to attribute a claim to an individual |
| Detecting | Deducing the involvement of an individual through observation |
| Data disclosure | Excessively collecting, storing, processing, or sharing personal data |
| Unawareness and unintervenability | Insufficiently informing, involving, or empowering individuals in the processing of their personal data |
| Non-compliance | Deviating from security and data management best practices, standards, and legislation |

A privacy impact assessment required by law goes to the privacy owner through the orchestrator; this model is an input to it.

## Procedure
1. **Scope.** System and version or commit, what is in and out, security objectives (what must never happen), assumptions, and the data classes handled.
2. **Diagram.** A data flow diagram in plain Mermaid: external entities, processes, data stores, and data flows labelled with protocol and data class. Each trust zone is a `subgraph`; a flow that leaves a zone crosses a trust boundary. Give every element an ID (E1, P1, D1, F1). Include the paths teams forget: administration, CI/CD, support tooling, backups, monitoring, and third parties. Features that call a language model also get `llm-security`.
3. **Trust boundaries.** Per crossing: what crosses, how the caller is authenticated, where authorisation is enforced, and what validates the data.
4. **Assets.** Data, credentials and keys, privileged functions, and availability-critical services, each with classification and owner.
5. **Threats.** Apply STRIDE to every element and every boundary crossing, and LINDDUN where personal data flows. Write each as *<actor> <action> against <element or asset>, leading to <impact>*. Mark a category that does not apply with the reason.
6. **Abuse cases.** For each attacker profile in scope — unauthenticated internet user, authenticated user, malicious tenant, insider with legitimate access, compromised dependency or pipeline, compromised workload — write the highest-severity abuse cases as *As <actor>, I <steps>, so that <harm>*. Each becomes a negative test. Each also becomes a hunt hypothesis (`threat-hunting`), is confirmed on authorised targets with `web-app-pentest` and landed as a test with `exploit-to-test`, and detective mitigations get a battle-test case or exercise step (`detection-testing`, `purple-team-exercise`).
7. **Score** each threat: R, I, and severity with a reason for each.
8. **Mitigate.** Per threat: the mitigation, the control it maps to (the organisation's control ID, or an OWASP ASVS requirement via `security-requirements`), its status — verified, present but unverified, planned, none — and how it will be verified. Detective mitigations become rules with `detection-rule-authoring`; coverage is tracked in `detection-coverage-mapping`.
9. **Residual risk.** Re-score counting only verified mitigations. Every residual Medium or higher goes to the risk register through `risk-assessment` with an owner; acceptance is the risk owner's, never the model author's.
10. **Validate and maintain.** Check that every element and crossing has threats or a reason for none; walk the model with the system owner and an engineer who built it; record the update triggers: a new entry point, trust boundary, data class, identity, dependency, or deployment model.

Diagram pattern:

```mermaid
flowchart LR
  E1[Customer browser]
  subgraph Z1 [Edge]
    P1[API gateway]
  end
  subgraph Z2 [Application network]
    P2[Orders service]
    D1[(Orders database)]
  end
  E1 -- F1 HTTPS order request --> P1
  P1 -- F2 mTLS order and user ID --> P2
  P2 -- F3 SQL over TLS --> D1
```

## Output
A threat model document from [threat-model-template.md](threat-model-template.md). Its core is the threat table:

| ID | Element or crossing | Category | Threat | R | I | Severity | Mitigation | Control | Status | Residual | Owner |
|---|---|---|---|---|---|---|---|---|---|---|---|

## Quality checklist
- [ ] Every element and every boundary crossing has threats or a stated reason for none.
- [ ] Every threat names an actor, an element or asset, and an impact, and has R, I, and a severity with reasons.
- [ ] Every Medium or higher threat has a mitigation mapped to a control with a verification method.
- [ ] Residual Medium or higher risks are in the risk register with an owner.
- [ ] Personal-data flows were checked with LINDDUN.
- [ ] The diagram is plain Mermaid and matches the evidence, including administration, pipeline, and backup paths.

## Pitfalls
- Drawing the intended architecture instead of what is deployed, so administration consoles, pipelines, support tools, and backups are missing.
- Generic threats ("attacker hacks the server") with no element, actor, or impact, which cannot be mitigated or tested.
- Counting a planned control as a mitigation and reporting the residual risk as low.
