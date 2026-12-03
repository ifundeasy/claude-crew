---
name: parity-matrix
description: Audit how far our product covers a reference product — capability rows, our coverage with evidence, deliberate deviations, and prioritised gaps. Use for clean-room rebuilds, vendor migrations, or compatibility layers, or before claiming parity.
---

# Parity matrix

## Rules
- One row per observable capability, at the grain a user or client would notice: one operation, one task, one format feature, one integration event. Rows describe behaviour in own words; never derive them from the reference's code.
- Row IDs are stable: `<SURFACE>-<AREA>-<nnn>` (for example `API-INV-014`). Never renumber or reuse an ID. A split row keeps its ID as "superseded by" and the parts get new IDs; a retired row stays with status Retired.
- Every row cites reference evidence: observation IDs from `behavioral-specification` or source IDs from `source-provenance`, and the reference version and date it was seen on. A later observation that contradicts the row supersedes the earlier evidence and any decision resting on it, by a new record, never by silent edit.
- Every row has a fidelity class (F0, F1, F2) that sets how exact it must be and how it is verified. The class is a different axis from gap priority (P1–P4).
- Status is evidence-gated. Implemented means built but not yet verified; Verified needs the named tests existing and passing on a named build, asserting the specification's examples; a test that only shows the code runs is not evidence. A ticket, plan, or claim supports only Planned. Test names appear in the row; names listed after `planned:` are a contract, not evidence.
- In a clean-room project the specification side may see our test names and their results, never our code, diffs, or repository. Results arrive by test name and vector ID through the orchestrator.
- A baseline move only moves rows backward. A new reference version, a re-observation, or a raised expectation sets affected rows back (for example Verified to Implemented or Unknown) with the reason and the rebase date and version; a row moves forward only on new evidence.
- A difference from the reference is a deviation (delta), decided, never a silent gap: what differs, the reason, the decider role, the date, and its state (proposed, approved, rejected, withdrawn). A rejected deviation means the row follows the reference and its notes say what to build. Matching or not matching a reference quirk or bug is always decided this way, never by default. An unlisted difference found in an audit or walk is a finding.
- When following the reference would weaken a safeguard (security, privacy, data integrity), prefer the safer behaviour as a deviation; accepting the weaker one needs a written residual risk, the owner as decider, and a compensating control (`risk-assessment`).
- Descoped needs a written reason, a deviation ID, and the owner's sign-off. Deferred needs a trigger, a target milestone, and an owner role.
- "Unknown" is a status with a next step; no cell stays blank.
- A public "compatible with" or "parity" claim rests on the matrix at a stated date and reference version, counts only Verified rows, excludes Deferred and Descoped rows and says so, and goes to counsel before publication together with any use of the reference's name.

## Fidelity class
| Class | Meaning | Verification |
|---|---|---|
| F0 Behaviour-identical | Same outputs, validity rules, state transitions, audit semantics, and file output for the same inputs | Contract tests or golden files per specification example |
| F1 Feature-equivalent | The same job gets done with the same rules; our flow and presentation may differ | Acceptance tests per specification example |
| F2 UX-equivalent | The same task with comparable effort and clarity; visual differences allowed unless a budget says otherwise | Side-by-side walk ([walk-record.md](walk-record.md)) plus acceptance tests for the task |

## Surfaces
| Surface | Row grain | Reference evidence | Our evidence |
|---|---|---|---|
| UI | One user task or screen capability: view, action, setting, state | Public help pages; observation and measurement with our own data on an authorised instance | Same task on our build against the specification's examples; side-by-side walk |
| API | One operation, plus field groups, error classes, pagination, authentication scheme, rate limits | Public API reference; observed requests and responses | Contract tests by vector ID |
| CLI | One command or flag group, output format, exit codes | Public command reference; observed output | Scripted runs by vector ID |
| File formats | One format feature: import, export, round trip, version, encoding, size limit | Published format specification; files generated from our data | Round-trip and fixture tests from our own files |
| Integrations | One event, webhook, connector, or identity standard (SSO, provisioning) | Public integration docs; deliveries observed at our endpoint | Delivery tests at a test endpoint |
| Commercial readiness | One capability that makes the rebuild sellable (Commercial readiness) | Our product and legal requirements; reference figures for comparison only | Tests, decisions, or counsel opinions per row |

## Coverage status
| Status | Meaning | Evidence required |
|---|---|---|
| Verified | Every rule and example of the row passes, except rules covered by an approved deviation | Named tests passing on a named build, or a PASS verdict; F2 rows also a walk verdict |
| Implemented | Built, not yet verified | Build and change IDs; tests named or listed as `planned:` |
| Partial | Some rules or examples pass | Results per test or vector; missing or failing rule IDs listed |
| In progress | Behaviour being built; user surface not complete | Work item |
| Planned | Not built; scheduled | Backlog item and target release |
| Deferred | Not in this milestone by decision | Trigger, target milestone, owner role |
| Descoped | Deliberately not built | Deviation ID, written reason, owner sign-off |
| Unknown | Reference behaviour or our coverage not yet established | The cheapest next step and its owner role |
| Retired | No longer a capability of the reference or our product | Date and evidence |

## Gap priority
Guidance scale; replace it with the team's own when one exists. Rank within a level with `backlog-prioritization` when capacity forces a cut.

| Priority | Meaning |
|---|---|
| P1 Blocker | Blocks migration or interoperability for a target segment: data import, an API that integrations call, a required format |
| P2 High | Frequent task whose only workaround is costly |
| P3 Medium | Workaround exists, or the task is infrequent |
| P4 Low | Cosmetic or rare |

Impact comes from our target users' evidence (usage, migration requests, support data from the product manager), not from the reference's marketing.

## Commercial readiness
A rebuild that stops at feature parity is not a product. Every plan carries these rows (Surface: Commercial readiness), each with an owner role and phase, or recorded as Deferred with a trigger, or Descoped with sign-off:

| Row | Typical deferral trigger |
|---|---|
| Tenancy and data isolation (`multi-tenant-data-isolation`) | Never deferred when more than one customer shares a deployment |
| Billing, plans, and entitlements | The commercial model is decided |
| Quotas and rate limits | Abuse evidence or the first external tenant; safety limits are never deferred |
| White-label and rebrand (`fork-and-rebrand` for R1) | First reseller or partner deal |
| Clearance of our name, marks, get-up, and designs (`license-compliance`) | Before any public launch; not deferrable past it |
| Counsel packet: route, residual risk, provenance log, licence register | Before commercialisation |
| Import from the reference product (`migration-planning`) | First customer migrating from the reference |
| Upgrade, rollback, and backup evidence | First production tenant |
| Compliance tiers and certifications the target segment requires | First customer that requires them |

Reference figures for these rows (prices, quotas, limits) are comparison only; our value is set by its owner role.

## Definition of done (parity floor)
The parity floor of a milestone is reached when, over the rows in its scope:
1. 100% of F0 rows are Verified.
2. 100% of F1 and F2 rows are at least Implemented, and every F2 area has a walk verdict of PASS.
3. 0 rows are Unknown, Planned, In progress, or Partial, unless the row is Deferred or Descoped.
4. 0 deviations are in state proposed.
5. Rows of later milestones are excluded only by a recorded Deferred status.

The summary states each figure. A floor that misses one is not reached; scope is not cut to reach it, only recorded deviations remove rows.

## Procedure
1. **Scope.** Reference product, edition, and version; our product and build; surfaces and areas in scope; the decision the matrix informs (scope, release claim, migration readiness). For the job-level comparison across alternatives use `competitive-analysis`; the matrix is the capability-level view of one reference. Route the reference first with `reverse-engineering`.
2. **Inventory** the reference from public documentation (navigation, API reference, command reference, format specifications, integration catalogue) and from observations. Check each area against background jobs, emails and notifications, events and webhooks, configuration options, limits, localisation, and import and export paths. Rows seen only in documentation carry "documented only"; record any count with the method that reproduces it.
3. **Identify** each row: ID, surface, area, capability in own words, fidelity class, evidence, reference version and date, and its specification ID, or "no specification yet". Add the commercial-readiness rows.
4. **Assess coverage** per row from behavioural evidence; set the status; list the failing or missing rule IDs for Partial; name the tests.
5. **Record deviations** in the register. Deciders: the product manager for product reasons, counsel for legal ones (an interface name not approved, a protected format), the security architect for security ones, the owner for descopes and accepted risks. Batch proposed deviations to the owner at a gate; each ruling is approved, rejected, or withdrawn. Features the reference lacks are additive deviations, with no parity row.
6. **Walk** each F2 area side by side with `acceptance-verification`; record it in [walk-record.md](walk-record.md); re-walk to a verdict.
7. **Prioritise gaps** (Partial, Planned, Unknown); give each P1 options and one Recommendation.
8. **Summarise** by surface and area: coverage is Verified divided by rows in scope, excluding Deferred, Descoped, and Retired rows, with Implemented shown beside it, the date, and the reference version; then the definition-of-done figures.
9. **Set the cadence** and log the audit: a full audit at the start, before any release or public statement that claims parity, and on each major reference version; a delta audit of affected rows on each reference changelog entry and on each of our releases. A fixed interval between audits is the team's choice (guidance: quarterly).

## Output
Matrix:

| Row ID | Surface | Area | Capability (own words) | Class (F0–F2) | Reference evidence (Obs or source IDs) | Reference version and date | Spec ID | Status | Tests (names; `planned:` list) | Our evidence (build, results, verdict) | Missing rule IDs | Deviation ID | Deferral trigger | Priority | Owner role | Last audited |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

Deviation register:

| Deviation ID | Row IDs | Reference behaviour (own words) | Our behaviour | Kind (difference, additive, risk-accepting) | Reason class (product, legal, security, quality, cost) | Reason | Compensating control | User impact and migration note | State (proposed, approved, rejected, withdrawn) | Decider role | Date | Review date |
|---|---|---|---|---|---|---|---|---|---|---|---|---|

Summary:

| Surface | Rows in scope | Verified | Implemented | Partial | In progress | Planned | Unknown | Deferred | Descoped | Coverage % (Verified) |
|---|---|---|---|---|---|---|---|---|---|---|

Definition of done: F0 Verified n/N; F1 and F2 at least Implemented n/N; F2 walks PASS n/N; open rows without a record n; proposed deviations n; floor reached yes or no.

Audit log:

| Audit date | Type (full, delta, rebase) | Reference version | Our build | Rows checked | Status changes (forward, backward) | Auditor role |
|---|---|---|---|---|---|---|

## Quality checklist
- [ ] Every row has a stable ID, a fidelity class, reference evidence with observation or source IDs, and the reference version and date.
- [ ] Every Verified row names passing tests on a named build, or a verdict; every Implemented row is counted apart from Verified.
- [ ] Every Descoped row has a deviation, a written reason, and the owner's sign-off; every Deferred row has a trigger; every deviation has a state, decider role, and date.
- [ ] Commercial-readiness rows are present, each with an owner, a deferral trigger, or a descope.
- [ ] Baseline moves moved rows backward only, with reasons.
- [ ] Every Unknown row names its next step and owner role; no cell is blank.
- [ ] Every gap has a priority; every P1 has options and one Recommendation.
- [ ] Coverage percentages state the denominator, the date, and the reference version; the definition-of-done figures are stated; claims exclude Deferred and Descoped rows.
- [ ] No reference text, UI copy, or code in capability descriptions; no source code or diffs of ours on the specification side.

## Pitfalls
- Marking a row Verified because the screen or endpoint exists while its limits, errors, or side effects differ, or because a test only shows the code runs.
- Renumbering rows after a split or a reordering, which breaks every specification, test, and deviation that cites them.
- Reproducing a reference bug by default instead of deciding it as a deviation per row.
- Confusing fidelity class with gap priority: an F0 row can be P4, and a P1 gap can be F2.
- Claiming parity while billing, tenancy, or import rows are silently missing.
- Leaving a proposed deviation unruled, so the build follows neither the reference nor a decision.
