---
name: reverse-engineering
description: Plan and run a re-implementation, fork, port, or parity effort under a compliance process counsel approves — licence route, contract before code, separation guards, sizing, verification. Use before anyone opens or observes the reference.
---

# Reverse engineering

The playbook for re-implementing, forking, porting, or reaching parity with another product (the reference). The orchestrator and the roles whose Skillset lists this skill load it first; the orchestrator gives every other role the excerpt its brief needs. Compliance process, not legal advice.

**Counsel** means a qualified human lawyer for the jurisdictions in scope. No agent, including `legal-compliance-counsel`, is counsel; its analysis is never an approval, clearance, or opinion. A gate that names counsel stays closed until counsel's dated, written decision is recorded.

## Rules
- **Route first.** Classify the reference's licence and terms into one route (R1–R4) per component and version before anyone opens, clones, observes, plans, or estimates it. The route fixes the method, the team setup, and the size. Record it before step 2 of the Procedure.
- **Never open R3 material** (policy default; stricter than some licences), in any route, by any role or tool: source-available or commercially licensed code, enterprise directories inside an open-core repository, and the history that holds them. Those features become rows re-derived from public material, or deferred. The one exception: licence, COPYING, and NOTICE files and SPDX header lines of R3 paths may be read by counsel or `legal-compliance-counsel`, only to classify the path; never code, tests, or history.
- **Keep reference material away from model providers** unless the reference's terms and the provider's data terms both allow it; R3 code, tests, and history, and confidential reference material, never go into any model context.
- **Contract before code.** Nothing is built until the contract phase has released the contract for that area. The build side works from the released contract only.
- **Mirror capabilities, not shapes.** Our API, schema, names, copy, icons, and error texts are original. A compatibility surface exists only where a live integration needs it, decided in a decision record.
- **AI agents count as people.** An agent that has seen reference material is on the specification side for that area for the rest of the effort, and so is its memory.
- **Enforce separation mechanically** (hook tripwire, no web access on the build side, contract lint, per-change attestation), not by goodwill. A guard denial is final; never work around it.
- **Every difference from the reference is a recorded decision** in the deviation register of `parity-matrix`, never a silent gap.
- **Size bottom-up** against a measured anchor. Never convert by a blanket multiplier, never pad, never under-size.
- **Done is numeric.** Close the parity floor only by the definition of done in `parity-matrix`; never claim parity for deferred rows.
- **Separation does not cover patents.** Patents: separation, an original contract, and independent creation do not avoid patent claims in many jurisdictions. A patent licence in the reference's licence (for example Apache-2.0 Sec. 3, GPL-3.0 Sec. 11) does not cover a re-implementation and can end on patent litigation. Counsel decides, per market, whether a patent review is needed before release.
- Rules differ by jurisdiction and contract. Counsel identifies the applicable law for each jurisdiction in scope and the terms that bind us; this skill names the questions, not the answers.

## Route by licence
Route each component of the reference separately (main code, enterprise directory, bundled libraries, documentation, API specification, assets) **and per version**: record the licence of the exact version used and check the licence history of later versions. A version released under a source-available licence is R3 in full. A version under a licence that converts on a date (for example BUSL-1.1, which grants the Change License's rights on the Change Date or the fourth anniversary of that version's first public distribution, whichever comes first; https://mariadb.com/bsl11/, accessed 2026-12-03) is routed by the licence in force for that version on the day of use. Where components share a path, the strictest route wins.

| Route | Reference | Method | Allowed inputs | Forbidden inputs | Approvals | Residual risks |
|---|---|---|---|---|---|---|
| **R1** | Permissive base (MIT, BSD, Apache-2.0, ISC, and similar), or the permissive edition of an open-core product | Fork with notices kept, R3 parts removed, rebranded: `fork-and-rebrand` | The permissive source and its history once R3 parts are confirmed unreachable; public docs | R3 directories and their history; the reference's marks, logos, and get-up | Counsel confirms the licence per path and version and the marks plan; tech lead signs the fork record | R3 code reachable in shipped history; trade dress, get-up, passing off, unfair competition, design rights; latent copyleft dependencies; later versions relicensed; patents (not reduced by separation) |
| **R2** | Strong or network copyleft base. Weak copyleft (for example MPL-2.0, LGPL, EPL-2.0) defaults to R2; forking it and meeting its file-level or library-level duties is an alternative only through a decision record counsel approves | Contract-first clean room: `clean-room-protocol`. Output under our own licence; no copyleft code or dependency in what we ship | Specification side: the source ladder in `behavioral-specification` (public docs, public API contract, observation of an instance we operate); higher rungs only with counsel's written approval. Build side: the released contract only | Copying, translating, or paraphrasing code; reference tests, fixtures, strings, assets; any build-side access to the reference, including through web tools | Counsel approves the protocol and every approved source-reading rung; the owner accepts the residual risk in writing | Derivation claim from structural similarity; same-model exposure; small-team separation; trade dress, get-up, passing off, unfair competition, design rights; patents (not reduced by separation) |
| **R3** | Source-available, commercially licensed, or enterprise parts, including enterprise directories in an open-core repository | Never read (policy default). The features become parity rows re-derived R4-style from public material, or deferred with a trigger | Public docs and marketing pages; the fact that the part exists (path and size from a directory listing); licence, COPYING, NOTICE files and SPDX header lines, read only by counsel or `legal-compliance-counsel` to classify the path | Code, tests, diffs, history, licence-key logic; pasting any of it into a tool or prompt | Counsel confirms which paths are R3; the exclusion is recorded in the route record | Accidental exposure through search, history, or an AI context: run the contamination response in `clean-room-protocol`; patents (not reduced by separation) |
| **R4** | Closed SaaS or closed binary | Public documentation and observation on our own account, within the vendor's terms; specification and build sides separated as in R2 | Public docs, help centre, release notes; a published API specification or typings only if their own licence permits reuse; observation in an account or tenant we own | Partner, customer, or parent-company tenants; decompiling or disassembling; bypassing technical measures; automated collection before counsel clears the terms; extracting content or data for reuse; reusing screenshots, icons, or copy | Counsel reads the terms of service **and** the acceptable-use policy before the first observation; automated collection stops until counsel clears it | Contract claim where terms bar competitive use, benchmarking, or systematic extraction; copyright in documentation; database rights where they exist over catalogues, templates, dictionaries, and content; trade dress, get-up, passing off, unfair competition, design rights; patents (not reduced by separation) |

In every route, buying a licence or obtaining written permission from the rightholder is an option; counsel reviews the terms with `contract-review`, and agents never accept them. A reference offered under both copyleft and commercial terms (dual-licensed) is R2 unless we buy the commercial licence. For SPDX expressions: `OR` means elect one option and record the election; `AND` means meet every licence named.

Latent traps checked in every route, with `license-compliance`:

| Trap | Check |
|---|---|
| Rows whose usual library is copyleft or source-available (media codecs, document or canvas rendering, spell check, tracing and error-reporting agents) | Pre-select a permissive option per row before sizing |
| Formats, codecs, and protocols covered by patents or patent pools | Counsel decides on a patent review before the row is sized |
| Multi-licence packages | Elect the permissive option and record the election |
| Data and asset licences: fonts, icon sets, dictionaries, grammars, datasets, map tiles, sample content | An asset manifest with source, licence, and obligations. Our icons come from our own design made without reference to the reference's icons, or from a licensed set; reference icons are never redrawn or traced |
| Reference content and data sets (catalogues, templates, dictionaries, sample content) | Never extracted for reuse; counsel rules where a database right may apply |
| The reference's own API specification, typings, and documentation | Each has its own licence: a permissive specification may serve shape compatibility; documentation text is described in our own words |
| Policy drift | A licence denylist in CI (policy as code); a failing check is fixed by replacing or licensing the dependency, never by widening the allowlist |

When the organisation has no written licence practice, `legal-compliance-counsel` drafts one as a policy proposal (`policy-writing`) from this route table; the owner decides.

## Contract phase: contract before code
Per capability area, seven artefacts, released through the specification gate with a checksum. Templates: [contract-templates.md](contract-templates.md).

| Artefact | Content | Owner role | Skill |
|---|---|---|---|
| Route record and counsel gate | Route per component and version, allowed and forbidden inputs, counsel's dated decision, accepted residual risks | legal-compliance-counsel prepares; counsel and the owner decide | this skill, `license-compliance` |
| Surface inventory | Every surface (screens, flows, API operations, jobs, events, notifications, files, settings, integrations, limits) with a reproducible count: source, method or query, date, count | clean-room-parity-analyst | `parity-matrix`, `source-provenance` |
| Feature contracts | One per feature: behaviour rules and examples, flows, states, permissions, limits, linked parity rows, gate grade | clean-room-parity-analyst | `behavioral-specification` |
| Backend and API contract | Our own operations, events, errors, permissions, and schema; capabilities mirrored, shapes not | tech-lead | `api-contract-design`, `schema-design` |
| Design contract | Our tokens, light and dark themes, contrast, values per breakpoint and pixel density, motion timings; reference measurements are comparison only; our own or licensed icons; licensed fonts | product-designer; clean-room-parity-analyst supplies the measurements | `screen-specification`, `design-system` |
| Parity rows | One row per observable capability, stable ID, fidelity class, status, test reference | clean-room-parity-analyst; product-manager decides scope | `parity-matrix` |
| Copy catalogue | Every user-visible string written by us, per shipped locale; reference strings cited by location only, never quoted | product-designer | `ux-writing` |

## Source ladder
The ordered ladder, who may climb each rung, and what each output may carry are in `behavioral-specification`. Apply it as follows:
- **Access order:** least exposure first; exhaust a rung before the next. **Truth precedence:** observation over documentation.
- Register every source with `source-provenance`: origin, access date, item count, checksum, and fetch quirks (rate limits, pages that render only navigation, localised terms).
- Where the terms allow it, or once counsel has cleared automated collection: prefer machine-readable public indexes (documentation indexes, help-centre APIs, release-note feeds, published specifications), fetch them raw, and parse them locally, because a summarising fetch drops list items. Honour robots directives, published rate limits, and API terms; identify the client honestly; stop at a block, login wall, or CAPTCHA and never get around it.
- Observe only in accounts the organisation owns. Where counsel's observation conditions allow it, produce rare states by changing responses inside our own browser, never by touching the vendor's servers; rows built that way are marked "simulated".
- Read-only probes can still harm a fragile host: probe through APIs and metrics, not shells on the system being replaced. A figure that needs a riskier probe is marked unmeasured and names the source it came from.
- A narrow read exception (for example a file format an import must accept) needs a decision record and counsel's written approval; the specification side records facts in words only.

## Gates before code
Each epic declares its gate grade, and code tasks depend on the gate tasks. Each artefact line is a path, `n/a: <reason>`, or `pending (<task>)`; a documentation check fails an epic that lacks the lines.

| Grade | When | Required artefacts |
|---|---|---|
| Full | A new table or a growing column or index; list, search, count, or sort over growing data; a new API operation, tool, command, or service; a new screen | UX contract (`screen-specification`); query sketch with each statement, the index it reads, and its plan at target data size (`query-optimization`); NFR budget with target data size (`nfr-specification`); time-boxed scale spike on seeded data of that size (`technical-spike`) |
| Light | An existing feature changed inside its named contract and budget | Contract delta and a budget re-check |
| None | Records, tests, documentation only | — |

A spike that misses its budget twice stops the epic; the figures go to the decider. Judge performance by method (algorithm, plan shape) pinned by a test, not by a machine-dependent figure alone.

## Sizing a reimplementation
Hand the result to `delivery-planning` and `capacity-planning`.

| Rule | Detail |
|---|---|
| Bottom-up per task | Each feature is a task whose sub-tasks are the layers it really touches: specification, data model, logic, rendering, panel or screen UI, interaction, real-time collaboration, API or plugin exposure, import mapping, tests. An engine or runtime gets explicit sub-tasks, never one lump |
| Measured anchor | From the team's delivered history: median, 75th and 90th percentile task size on the team's own scale; split anything above the upper bound |
| Row tags | `contract`, `build`, `integrate`, `operate`, `verify` on every leaf row |
| Calibration at matching granularity | A delivered-over-estimated factor measured on build rows applies to build rows of the same grain only; other rows stay at anchor. Never a blanket multiplier, never days converted by a factor |
| Side by side | Report the anchor total and the calibrated total, each split by tag; recommend one and offer re-measurement |
| Contract priced per unit | Screens, flows, operations, parity rows, strings; state the ratio assumption when no history exists |
| Fork versus rebuild | Where R1 is possible, size both; scale the fork from a measured precedent by a stated size ratio; judge product fit against the competitors' sold products, not the free reference alone; recommend one |
| Baseline scope | When the product sells against several competitors, the baseline is the de-duplicated union of their documented features |
| Honest total | No padding in the base: rework and overhead are a separate, visible option. No capability-level lumps, which under-size. Quote totals from leaf rows on one scale only |
| Non-coding work | Counsel, approvals, and waiting are scheduled in working days on the team calendar, not in size units |
| One source | Generate the sizing sheet from a one-line-per-task source file; edit the source, never the sheet |

## Commercial readiness
When the result will be sold, each item below is a parity row, a descope with sign-off, or a deferral with a trigger, in `parity-matrix`. A plan that stops at feature parity is not a product.

| Row | Skill |
|---|---|
| Multi-tenancy and tenant isolation | `multi-tenant-data-isolation` |
| Billing, plans, entitlements, quotas | `product-requirements`, `parity-matrix` |
| White-label and theming | `design-system` |
| Trademarks, trade dress or get-up, passing off or unfair competition, and design rights (names and scope differ by jurisdiction); naming clearance; "compatible with" claims | `license-compliance` via legal-compliance-counsel, decided by counsel |
| Patent review where counsel requires it | counsel |
| Counsel packet: terms and acceptable-use extracts, observation plan, marks list, residual risks | this skill, [contract-templates.md](contract-templates.md) |
| Import from the reference: repeatable, dry-run, verifiable, non-destructive; personal data in it goes through `regulatory-mapping` and `contract-review` first | `migration-planning` |

## Separation enforced mechanically
| Control | Rule |
|---|---|
| Separate briefs, worktrees, memory | Specification-side agents (clean-room-parity-analyst; legal-compliance-counsel when it reads reference material; qa-engineer while it walks the reference, its findings reaching implementers only through the gate) and build-side agents never share a brief, a worktree, or a memory directory that holds reference material. Reference material lives in its own folder outside every build worktree |
| Orchestrator as courier | The orchestrator passes only released contracts (by path and checksum), never reads the reference itself, and keeps no reference facts in its own memory |
| Layer 1: the reference is not there | The build side runs on a separate account, machine, or container with the reference on a separate, unmounted filesystem; Claude Code build sessions run under managed settings with the sandbox, deny rules for the reference path, and bypass mode disabled: [read-guard-hook.md](../clean-room-protocol/read-guard-hook.md). The reader (opt-in tier) runs only on its own host, never started from a build-side session, with its accountable human named |
| Layer 2: read guard | A PreToolUse hook on every tool denies and logs build-side calls that reach the reference or cannot be checked. A tripwire, not a sandbox; a denial is logged and triggers the contamination response |
| No web on the build side | Build roles get no WebFetch, WebSearch, or MCP tools (permission deny, and a managed MCP allow list that is empty and locked), and shell commands reach only package registries through a sandbox network allow list that managed settings lock (`allowManagedDomainsOnly`, `strictAllowlist`), so an unlisted host is refused, never prompted. The only relaxation is an allow list of approved documentation hosts; a deny list of reference hosts is never the primary control |
| Reachability | No remote, submodule, vendored copy, or history of the reference is reachable from a build worktree |
| Contract lint | A check fails a contract that holds a code block, a reference identifier, or a class list |
| Attestation per change | Every change states the contract rows it implements and that no reference material was used; a false attestation blocks the release |
| Residual-risk statement | Names the separation actually achieved, the team size, the human operators of each side, same-model exposure (specification and build agents share a model and its training), and patents; the owner accepts it in writing and counsel reviews it before commercialisation |

## Verification and done
- Fidelity classes F0 (behaviour-identical), F1 (feature-equivalent), F2 (UX-equivalent), statuses, and the definition of done for the parity floor are defined in `parity-matrix`; F0 rows need golden or contract tests.
- qa-engineer runs the side-by-side walk of the running reference and our build, by observation only, with severity-rated findings and a re-walk to a verdict (`acceptance-verification`; record in [walk-record.md](../parity-matrix/walk-record.md)). clean-room-parity-analyst supplies the observation evidence for the reference side.
- Before closing an area, re-observe the reference; a new observation supersedes earlier decisions through a new decision record, never an edit.
- Release review: clean-room check for structural tells (`clean-room-protocol`), licence check and NOTICE (`license-compliance`), counsel's written release opinion.
- Never claim parity for deferred rows; release notes state what is not at parity. "Compatible with" claims go through counsel.

## Roles and phase order
```mermaid
flowchart LR
  A[Route and counsel gate] --> B[Contract phase]
  B --> C[Size and plan]
  C --> D[Gates before code]
  D --> E[Build from contract]
  E --> F[Verify and walk]
  F --> G[Release review]
```

| Phase | Owner role | With | Exit |
|---|---|---|---|
| Route and counsel gate | legal-compliance-counsel prepares; counsel and the owner decide | tech-lead | Route record approved; counsel's dated, written decision recorded |
| Contract phase | clean-room-parity-analyst | product-manager (scope, deviations, commercial rows), tech-lead (backend contract), product-designer (our tokens and copy) | Contract released through the gate with checksums |
| Size and plan | tech-lead | engineering-manager or delivery-program-manager (schedule), product-manager (scope) | Anchor and calibrated totals; one recommendation |
| Gates before code | tech-lead | database-engineer (query sketch), solution-architect (NFR budget) | Gate lines resolved per epic |
| Build | backend-engineer, frontend-engineer, database-engineer; devops-platform-engineer for an R1 fork's pipeline and patches | — | Tasks done per the working agreement, each with an attestation |
| Verify | qa-engineer (walks both products) | clean-room-parity-analyst (reference-side evidence), legal-compliance-counsel (clean-room and licence checks) | Parity floor done; walk verdict |
| Release review | release-change-manager | counsel, quality-compliance-reviewer | Counsel's release opinion; residual risks accepted |

Roles without this skill in their Skillset (such as product-designer, database-engineer, frontend-engineer, backend-engineer, devops-platform-engineer, solution-architect, security-architect, engineering-manager, delivery-program-manager, release-change-manager, quality-compliance-reviewer) get the relevant section in their brief; build-side roles get only the released contract, never reference material.

## Procedure
1. **Frame.** Reference, version, purpose (internal use, sold product, migration), jurisdictions, whether the result is distributed or hosted, and export-control and sanctions screening of the components (for example cryptography) and of the places where work is done.
2. **Route.** Fill the route record per component and version; legal-compliance-counsel prepares the counsel packet; counsel decides in writing; the owner accepts residual risks. Nobody observes or clones before this exits.
3. **Separate.** Name the specification and build sides, their human operators, worktrees, memory locations, and web access, the reference folder, and the read guard; collect attestations.
4. **Contract phase.** Produce the seven artefacts per area, through the gate.
5. **Size and plan** bottom-up; decide fork versus rebuild where both are open.
6. **Gate** each epic: full, light, or none.
7. **Build** from released contracts only, with tests and an attestation per change.
8. **Verify** with the side-by-side walk and the parity-floor definition of done.
9. **Release review**, then record decisions with `decision-record`.

## Output
A reverse-engineering plan:

| Element | Decision | Owner role | Evidence |
|---|---|---|---|

Elements: reference and version, route per component and version, counsel's dated decisions, separation setup, contract-phase artefacts per area with checksums, gate grade per epic, sizing (anchor and calibrated), commercial-readiness rows, residual-risk statement with the owner's acceptance date, verification plan, open items with options and one Recommendation.

## Quality checklist
- [ ] Every component and version has a route recorded before anyone opened or observed it; counsel's dated, written decision is recorded; terms and acceptable-use policy read for R4.
- [ ] No agent's analysis was treated as counsel's approval.
- [ ] No R3 material beyond licence files and SPDX headers was opened by any role or tool, and none reached a model context; the exclusion is recorded.
- [ ] The seven contract-phase artefacts exist and are released for every area being built.
- [ ] Specification and build sides share no brief, worktree, or memory; the read guard is active and tested; the build side has no web access to the reference; every change carries an attestation.
- [ ] Sizing is bottom-up per layer with anchor and calibrated totals side by side; no blanket multiplier; no padding in the base.
- [ ] Commercial-readiness rows are rows, descopes with sign-off, or deferrals with triggers.
- [ ] The parity floor meets the definition of done in `parity-matrix`; no claim covers deferred rows.
- [ ] The residual-risk statement names same-model exposure and patents, and has the owner's dated acceptance.

## Pitfalls
- Plans that skip the route and run the reference unchanged, or treat the job as replacing its libraries.
- Cloning an open-core repository whose history holds the enterprise directory.
- Re-using a route after the reference's licence changed in a later version.
- Reading the terms of service but not the acceptable-use policy, then collecting pages automatically.
- One agent that wrote the specification later briefed to build the same area.
- A build-side agent with web access to the reference's public repository.
- A sizing at capability level, or a person-day total multiplied by a factor.
- A parity claim that silently includes deferred rows.
