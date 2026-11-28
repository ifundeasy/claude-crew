---
name: design-review
description: Review a design or architecture before it is built — requirement fit, non-functional requirements, failure modes, alternatives, and reversibility — with a go, go-with-conditions, or no-go verdict. Use when a design doc, plan, or RFC needs approval.
---

# Design review

## Procedure
1. **Restate** the problem, the requirements, and the non-functional targets. If targets are missing, ask; never invent them.
2. **Requirement fit.** Map each requirement to the design element that satisfies it. Unmapped requirements are findings.
3. **Non-functional walkthrough:**

   | Concern | Questions |
   |---|---|
   | Scalability | Load assumptions stated with numbers? Where is the bottleneck? What grows with users or data? |
   | Availability | Single points of failure? Dependency SLAs compatible with ours? Degraded modes? |
   | Latency | Budget per hop; synchronous chains; caching and its invalidation |
   | Durability and consistency | Where is the source of truth? Consistency model; backup and restore |
   | Security | Trust boundaries, authentication and authorisation, secrets, attack surface; deep review with `security-architecture-review`, threats with `threat-modeling` |
   | Privacy | Personal data flows, retention, minimisation, access |
   | Operability | Deploy, configure, observe, debug, on-call burden, runbooks |
   | Cost | Build cost and run cost, and how run cost scales |
   | Compliance | Regulatory and contractual obligations touched |

4. **Failure modes.** Per component and dependency: slow, down, wrong data, duplicates, partial failure. Blast radius and recovery path for each.
5. **Data and contracts.** Schema changes, migrations, compatibility, data ownership.
6. **Simplicity.** Could fewer components or familiar technology meet the requirements? Is each new technology justified?
7. **Alternatives.** At least one real alternative considered and rejected for stated reasons.
8. **Reversibility.** What will be hard to change later, and is that justified?
9. **Findings** with severity (Blocker, Major, Minor) and a recommendation each.
10. **Verdict:** go; go with conditions (listed, each with an owner); or no-go (what must change).

## Output
**Verdict:** <go | go with conditions | no-go> — <one-line reason>

| # | Severity | Area | Finding | Recommendation |
|---|---|---|---|---|

Conditions (if any): condition — owner — due.

## Quality checklist
- [ ] Every requirement is mapped or flagged.
- [ ] Every non-functional concern is assessed against a stated target.
- [ ] Failure modes and blast radius are covered for each dependency.
- [ ] The verdict follows from the findings.

## Pitfalls
- Accepting "it scales" without numbers.
- Reviewing diagrams for aesthetics instead of behaviour.
- Ignoring the operational cost the design hands to on-call.
