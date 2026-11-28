---
name: parity-matrix
description: Audit how far our product covers a reference product — capability rows, our coverage with evidence, deliberate deviations, and prioritised gaps. Use for clean-room rebuilds, vendor migrations, or compatibility layers, or before claiming parity.
---

# Parity matrix

## Rules
- One row per observable capability, at the grain a user or client would notice: one operation, one task, one format feature, one integration event. Rows describe behaviour in own words; never derive them from the reference's code.
- Row IDs are stable: `<SURFACE>-<AREA>-<nnn>` (for example `API-INV-014`). Never renumber or reuse an ID. A split row keeps its ID as "superseded by" and the parts get new IDs; a retired row stays with status retired.
- Every row cites reference evidence: observation IDs from `behavioral-specification` or source IDs from `source-provenance`, and the reference version it was seen on.
- Coverage evidence is behavioural: our build observed against the released specification's examples, test results by test-vector ID, or an `acceptance-verification` verdict. A ticket, plan, or claim supports only "planned". In a clean-room project the specification side never receives our source code, diffs, or repository access; results arrive by vector ID through the orchestrator.
- A deviation is a decision, not a gap. It names what differs, the reason, the decider role, and the date. Matching or not matching a reference quirk or bug is always decided this way, never by default.
- "Unknown" is a status with a next step; no cell stays blank.
- A public "compatible with" or "parity" claim rests on the matrix at a stated date and reference version, and goes to counsel before publication together with any use of the reference's name.

## Surfaces
| Surface | Row grain | Reference evidence | Our evidence |
|---|---|---|---|
| UI | One user task or screen capability: view, action, setting, state | Public help pages; observation with our own data on an authorised instance | Same task on our build against the specification's examples |
| API | One operation, plus field groups, error classes, pagination, authentication scheme, rate limits | Public API reference; observed requests and responses | Contract tests by vector ID |
| CLI | One command or flag group, output format, exit codes | Public command reference; observed output | Scripted runs by vector ID |
| File formats | One format feature: import, export, round trip, version, encoding, size limit | Published format specification; files generated from our data | Round-trip and fixture tests from our own files |
| Integrations | One event, webhook, connector, or identity standard (SSO, provisioning) | Public integration docs; deliveries observed at our endpoint | Delivery tests at a test endpoint |

## Coverage status
| Status | Meaning | Evidence required |
|---|---|---|
| Implemented | Every rule and example of the row passes, except rules covered by a recorded deviation | Results for every vector on a named build, or a pass verdict |
| Partial | Some rules or examples pass | Results per vector; missing or failing rule IDs listed |
| Planned | Not built; scheduled | Backlog item and target release |
| Out of scope | Deliberately not built | Deviation ID |
| Unknown | Reference behaviour or our coverage not yet established | The cheapest next step and its owner role |

## Gap priority
Guidance scale; replace it with the team's own when one exists. Rank within a level with `backlog-prioritization` when capacity forces a cut.

| Priority | Meaning |
|---|---|
| P1 Blocker | Blocks migration or interoperability for a target segment: data import, an API that integrations call, a required format |
| P2 High | Frequent task whose only workaround is costly |
| P3 Medium | Workaround exists, or the task is infrequent |
| P4 Low | Cosmetic or rare |

Impact comes from our target users' evidence (usage, migration requests, support data from the product manager), not from the reference's marketing.

## Procedure
1. **Scope.** Reference product, edition, and version; our product and build; surfaces and areas in scope; the decision the matrix informs (scope, release claim, migration readiness). For the job-level comparison across alternatives use `competitive-analysis`; the matrix is the capability-level view of one reference.
2. **Inventory** the reference from public documentation (navigation, API reference, command reference, format specifications, integration catalogue) and from observations. Rows seen only in documentation carry "documented only".
3. **Identify** each row: ID, surface, area, capability in own words, evidence, reference version, and its specification ID, or "no specification yet".
4. **Assess coverage** per row from behavioural evidence; set the status; list the failing or missing rule IDs for Partial.
5. **Record deviations** in the register. Deciders: the product manager for product reasons, counsel for legal ones (an interface name not approved, a protected format), the security architect for security ones.
6. **Prioritise gaps** (Partial, Planned, Unknown); give each P1 options and one Recommendation.
7. **Summarise** by surface and area; coverage is Implemented divided by rows in scope, excluding Out of scope and retired rows, with the date and the reference version.
8. **Set the cadence** and log the audit: a full audit at the start, before any release or public statement that claims parity, and on each major reference version; a delta audit of affected rows on each reference changelog entry and on each of our releases. A fixed interval between audits is the team's choice (guidance: quarterly).

## Output
Matrix:

| Row ID | Surface | Area | Capability (own words) | Reference evidence (Obs or source IDs) | Reference version | Spec ID | Status | Our evidence (build, vector results, verdict) | Missing rule IDs | Deviation ID | Priority | Owner role | Last audited |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

Deviation register:

| Deviation ID | Row IDs | Reference behaviour (own words) | Our behaviour | Reason class (product, legal, security, quality, cost) | Reason | User impact and migration note | Decider role | Date | Review date |
|---|---|---|---|---|---|---|---|---|---|

Summary:

| Surface | Rows in scope | Implemented | Partial | Planned | Unknown | Out of scope | Coverage % |
|---|---|---|---|---|---|---|---|

Audit log:

| Audit date | Type (full, delta) | Reference version | Our build | Rows checked | Status changes | Auditor role |
|---|---|---|---|---|---|---|

## Quality checklist
- [ ] Every row has a stable ID, reference evidence with observation or source IDs, and the reference version.
- [ ] Every Implemented and Partial row cites a build and vector results or a verdict, not a plan.
- [ ] Every Out of scope row and every deliberate difference has a deviation with reason, decider role, and date.
- [ ] Every Unknown row names its next step and owner role; no cell is blank.
- [ ] Every gap has a priority; every P1 has options and one Recommendation.
- [ ] Coverage percentages state the denominator, the date, and the reference version.
- [ ] No reference text, UI copy, or code in capability descriptions; no source code of ours in evidence.

## Pitfalls
- Marking a row Implemented because the screen or endpoint exists while its limits, errors, or side effects differ.
- Renumbering rows after a split or a reordering, which breaks every specification, test, and deviation that cites them.
- Reproducing a reference bug by default instead of deciding it as a deviation per row.
