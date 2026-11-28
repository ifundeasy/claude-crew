---
name: technical-plan
description: Turn a requirement or feature into an executable technical plan — current state from code, alternatives, failure modes, tests, rollout and rollback, ordered briefs. Use before any non-trivial change, or to agree an approach across people or agents.
---

# Technical plan

## When a plan is needed
Write one when a change touches more than one module, changes a contract or schema, needs a migration, carries security or data risk, or will be split across several people or agents. For a small local change, a `work-brief` is enough.

## Procedure
1. **Understand the requirement.** Restate the user-visible outcome and its acceptance criteria. Resolve open questions that change the design before going further.
2. **Read the current state.** Trace the affected code path: entry points, modules, data stores, contracts, tests, and the conventions in force. Cite files.
3. **Constraints and non-functional requirements.** Performance targets, data volume, availability, security and privacy, compatibility, cost, deadline, team skills. Ask for missing targets; never invent them.
4. **Approach.** Components and data flow of the chosen approach. Consider at least one alternative. If the choice is significant or hard to reverse, write a `decision-record`.
5. **Changes per component.** What changes and why, naming files or modules. Contract changes go through `api-contract-design`; schema and data changes through `migration-planning`.
6. **Failure modes.** For every external call, queue, and data write: behaviour on timeout, retry, partial failure, duplicate delivery, and concurrent access. State the idempotency and consistency choices.
7. **Security and privacy.** Authentication, authorisation on every path, input validation, secrets handling, personal data, audit logging. Flag anything that needs a security review; model new trust boundaries with `threat-modeling`.
8. **Observability.** The logs, metrics, traces, and alerts that prove the change works and reveal when it does not (`observability-instrumentation`).
9. **Test strategy.** What unit, integration, contract, and end-to-end tests prove; which edge cases and failure paths are covered; what is verified manually and how.
10. **Rollout and rollback.** Feature flag or staged rollout when risky; the exact rollback per step; data that cannot be rolled back called out explicitly.
11. **Breakdown.** Ordered `work-brief`s, each independently reviewable and, where possible, independently deployable.
12. **Risks and open questions** with options and one Recommendation (`risk-assessment`).

## Output
Use [plan-template.md](plan-template.md).

## Quality checklist
- [ ] Every statement about current code cites a file.
- [ ] At least one alternative considered; significant choices have a decision record.
- [ ] Failure modes addressed for every external interaction and write.
- [ ] Every step has a rollback; irreversible steps are explicit.
- [ ] The test strategy covers failure paths, not only the happy path.
- [ ] Briefs are small, ordered, and each has acceptance criteria.

## Pitfalls
- Planning from memory of the codebase instead of reading it.
- Designing for hypothetical scale while ignoring the real constraints.
- "Revert the deploy" as rollback for a change that migrated data.
