---
name: clean-room-protocol
description: Run a clean-room re-implementation of a reference product without copying its expression — separate spec and build teams, a behaviour-only spec gate, logged handoffs. Not legal advice. Use before porting or reaching parity, or after source exposure.
---

# Clean-room protocol

## Rules
- Route first with `reverse-engineering`: the reference's licence decides the method. This protocol runs route R2 (copyleft: contract-first clean room) and the separation half of R4 (closed SaaS: public documentation and observation within the vendor's terms). Route R1 (permissive fork) uses `fork-and-rebrand`.
- Compliance process, not legal advice. Qualified counsel approves the protocol before work starts, confirms the planned observation is allowed, and reviews before release. **Counsel** means a qualified human lawyer for the jurisdictions in scope. No agent, including `legal-compliance-counsel`, is counsel; its analysis is never an approval, clearance, or opinion. A gate that names counsel stays closed until counsel's dated, written decision is recorded.
- Check the reference's licence, terms of use, acceptable-use policy, and any agreement for restrictions on reverse engineering, benchmarking, competing use, or systematic extraction before anyone observes it. When a clause may bar the planned work, stop observing and fetching until counsel clears it; keep what is already stored, unused. Jurisdictions differ: some make contract terms against observing, studying, or testing a program unenforceable, others enforce such terms, and whether such rights reach a hosted service is unsettled; counsel decides for each jurisdiction in scope.
- Never read source-available, enterprise-licensed, or commercial parts of a reference (route R3), on either side and at any tier, except their licence files and SPDX headers, read only to classify them (`reverse-engineering`). Record the exclusion (path or component, licence, date). A capability those parts provide is specified from public documentation and observation only, or deferred. Opening such a file is an exposure (Contamination).
- Two teams, no overlap. A person who has seen reference source, decompiled code, or confidential material about the reference never implements in the affected area.
- Specifications describe observable behaviour only: inputs, outputs, errors, limits, timings, protocol messages, file formats. Never code, pseudo-code that mirrors the reference's structure, internal names, comments, or copied text, assets, or test data.
- Every item reaching the implementation team passes the gate and enters the provenance log. Implementers ask questions in writing through the gate; answers are behaviour-only.
- Provenance uses `source-provenance`: every source the specification team uses gets a register row, and every released specification a SHA-256 checksum. Do not keep a second register.
- Tools count as people. Implementers' AI assistants, code search, and snippets must not carry reference code; record the tools used and their settings. A file that was excluded or refused stays unread and out of every prompt and tool input.
- Separation is enforced mechanically as well as by process, in two layers ([read-guard-hook.md](read-guard-hook.md)). Layer 1, the primary control: the build side runs where the reference is not present (separate account, machine, or container; separate filesystem), and Claude Code build sessions run under managed settings with the sandbox, deny rules for the reference path, and no web or MCP tools. Layer 2: the read guard hook, a tripwire that logs. Build roles get no web tools by default; the only relaxation is an allow list of approved documentation hosts, and a deny list of reference hosts is never the primary control. **A denial is never worked around**; the denied role stops and reports it.
- Every change on the build side carries a provenance attestation; a missing or false attestation blocks merge and release (Provenance attestation).
- The agent that designs or audits the protocol never reads reference source itself and never carries information between the teams outside the gate.

## Roles
| Role | May access | Must not | Produces |
|---|---|---|---|
| Specification team | Public documentation, standards, the running product under a lawful licence; reference repository content only under an approved source-reading tier, through the approved reader only; our test names and results, never our code or diffs | Reference source outside an approved tier; decompiled code, leaked or confidential material, and R3 parts, always; implementing | Behavioural specifications (`behavioral-specification`), observed test vectors |
| Gatekeeper | Specifications, questions, answers, the provenance log | Writing code for the project | Gate decisions, contamination checks |
| Implementation team | Released specifications, own code, open standards, dependencies cleared by `license-compliance` | Anything about the reference that did not pass the gate; direct contact with the specification team | Code, tests, per-change attestations |
| Counsel (a qualified human lawyer, never an agent) | Everything needed for the opinion | — | Protocol approval, tier approval, exposure decisions, release opinion, each dated and written |

## Specification-side source tiers
| Tier | Specification side may read | Conditions |
|---|---|---|
| Strict (default) | Ladder rungs 1–4 of `behavioral-specification`: public documentation, published interface descriptions cleared by counsel, public release notes, observation of authorised instances | None beyond counsel's protocol approval |
| Ordered source reading (opt-in, lower assurance) | Rungs 5–7 as well (commit messages and UI text catalogue, reference tests, reference implementation), in ladder order, each rung only after the lower ones cannot answer the question | Counsel's written approval naming the reference and version, the rungs, the reader, and the expiry; the owner's written acceptance of the residual risk (`decision-record`); one reader, who is a named person or a separate role defined in the approved protocol, never `clean-room-parity-analyst`, with the accountable human always named; the reader runs only on its own account, machine, or container with the reference mounted read-only, never started from a build-side session, and build-side `SPEC_ROLES` stays empty; unavailable when one person supervises or approves both specification-side and build-side agents; every read above rung 4 logged with version or commit, path, and kind (test or implementation); output is behaviour-only sentences; never for R3 parts; the build side stays under the read guard |

A small team that cannot staff two separate teams says so in the residual-risk statement; it never claims a clean room it does not have.

## Read exceptions
A narrow exception (for example, a stored-data format the product must import) is allowed only through a `decision-record` approved by counsel and the owner: the fact needed, why public sources cannot give it, the reader role, the material read, the scope and expiry, and the output: facts in words only, through the gate. Exceptions never cover R3 parts and never widen into a tier.

## Specification gate
| Allowed through | Stopped at the gate |
|---|---|
| "Given X, the product returns Y" statements with the observation that shows it | Code, pseudo-code, class or function names, call structure of the reference |
| Public interface names, formats, and protocols needed for compatibility (including machine-readable codes clients parse), listed and approved by counsel | Documentation text, except short, cited quotes that counsel's approved list allows |
| UI copy, labels, and human-readable error messages cited by location only (surface, screen, state, message position); our copy is written by its owning role | Any quoted or reused reference UI copy or error message text, with or without approval |
| Test vectors created by the specification team from observation or own data | Reference test suites, fixtures, sample data, screenshots with proprietary assets |
| Citations to registered public sources | Unregistered sources, hearsay about internals |
| A reference figure seen only in non-public material, marked "comparison only" with the role who sets our value | Constants, regular expressions, queries, or control flow from the reference |

Every released specification ends with a **clean-room statement** naming the inputs actually used: ladder rungs and source IDs, the tier, any read exception, and honest notes (rungs that gave nothing, areas observed once, figures marked comparison only). An automated check rejects a specification that contains a code block other than Given/When/Then examples and Mermaid diagrams, a style class or selector string, or a term on the project's deny list of reference identifiers.

## Provenance log
| Date and time (local, UTC) | Event | Item ID | From role | To role | Gate decision | SHA-256 | Reviewer role | Notes |
|---|---|---|---|---|---|---|---|---|

Events: source registered, specification drafted, reviewed, released, question asked, answer released, guard denial, exposure reported, exposure decided, exception approved, release reviewed. People appear as role or team-member IDs; the mapping to names stays with the project owner.

## Provenance attestation
Every change (pull or merge request, or commit series) carries, in its description:

| Field | Content |
|---|---|
| Specification and row IDs | Released specification IDs and parity-matrix rows the change implements |
| Author attestation | The author has not seen reference source, decompiled code, or confidential material for this area, and used no reference-derived snippet, prompt, or tool output |
| Generated artefacts | Generator and command; nothing copied from the reference |
| Dependencies | New dependencies cleared by `license-compliance` |

A reviewer outside the implementation team checks that every behaviour in the diff traces to a cited specification ID. A change without the attestation does not merge.

## Contamination
| Signal | Check |
|---|---|
| Exposure reported or discovered (prior employment, public leak, a reference repository opened, a guard denial) | Attestations at onboarding, per change, and before each release |
| Original reachable from a build-side workspace (history, submodule, cache, archive, a fetched upstream) | Reachability check at set-up and per release: can anyone on the build side display the original? Name the control that prevents it; a control that is only a rule, with nothing technical preventing access, is the weakest kind, and the record says so |
| Code resembles the reference beyond what behaviour forces | Structural-tell sweep by someone outside the implementation team, where reference code is lawfully available to that person: identifiers, helper decomposition, arbitrary ordering, comments, error strings, magic numbers, fixtures. For each match ask whether the domain or a standard forces it or the author chose it; only the second is a finding |
| Our schema or data model mirrors the reference's | Schema provenance step: compare entity and field structure with what behaviour forces; reuse of a schema under a permissive licence is recorded once with its licence, so it is not re-argued |
| Build-side output reproduces reference code a model may have memorised | For R2, before each release, a role outside the build side (the gatekeeper or an independent reviewer, never an implementer) runs a token- or syntax-tree-based clone-detection scan of our code against the lawfully available reference source. Guidance threshold, to tune per language: report every match of 50 or more tokens or 5 or more lines after normalising identifiers and literals. The same role triages each match like a structural tell; counsel decides any match the domain does not force |
| Reproduced quirks or bugs that no specification describes | Trace the behaviour to a released specification ID |
| Large pasted blocks, missing commit history | Repository history review |

Response:
1. **Stop.** The exposed person stops work in the affected area; log what was seen, when, and the scope. No blame in the log.
2. **Assess** with counsel: what was seen and which code the person touched after the exposure.
3. **Contain.** List affected commits from history since the exposure date.
4. **Remediate** as counsel decides: unexposed implementers rewrite the affected code from the specification, or counsel accepts it in writing.
5. **Prevent.** Fix the control that failed and record it.

## Residual risk
The protocol reduces derivation risk; it does not remove it. The protocol document states, for counsel and the owner to accept or reject in writing with a date:

| Risk | Statement to complete |
|---|---|
| Separation | Teams and people kept apart, with the human operators of each side named, or the honest note that one party did both and the defence rests on the permitted-sources list |
| Same-model exposure | Specification and implementation agents run on the same model (or not); a model may have seen public reference source in training and cannot be attested like a person; the contract-only handoff and the read guard reduce, not remove, this exposure; the source-reading tier widens it |
| Tier and exceptions | Tier in force, rungs read, approved read exceptions |
| Mechanical guard | Tripwire limits (what it cannot see) and its test date |
| Patents | Separation, an original contract, and independent creation do not avoid patent claims in many jurisdictions. A licence's express patent grant (for example Apache-2.0 Sec. 3, GPL-3.0 Sec. 11) covers the licensed work, not a re-implementation, and can end when the licensee brings patent litigation. Counsel decides, per market, whether a patent review is needed before release |
| Trademarks, trade dress or get-up, passing off or unfair competition, and design rights (names and scope differ by jurisdiction) | Separate exposures from code copying, not reduced by separation; listed for counsel through `license-compliance` |

## Procedure
1. **Frame.** Reference product and version, route from `reverse-engineering`, behaviour in scope, purpose, jurisdictions, the reference's licence, terms, and acceptable-use policy, and the R3 exclusions. Counsel approves before step 2.
2. **Set up.** Name the teams and the gatekeeper; separate repositories, channels, and access; keep the reference outside every build-side workspace and run the reachability check; set up layer 1 (separate host or account, managed settings with the sandbox and deny rules) and install and test the read guard, recording its SHA-256; decide the source tier (strict unless counsel approves otherwise); collect attestations; list implementers' tools.
3. **Register sources** with `source-provenance` as the specification team uses them.
4. **Specify** behaviour with `behavioral-specification`, following the source ladder within the tier.
5. **Gate** each specification and answer; run the automated specification check; release with checksum, clean-room statement, and a log entry.
6. **Implement** from released specifications; tests come from the released test vectors; every change carries its attestation. Measure coverage with `parity-matrix`.
7. **Monitor** contamination signals and guard denials during the work; respond with the steps above.
8. **Release review.** Log complete; every behaviour traced to a released specification; attestations current; reachability, structural-tell, and (R2) code-similarity checks done; dependencies cleared by `license-compliance`; residual risk accepted in writing; counsel's written release opinion.

## Output
Protocol document:

| Element | Decision | Owner role | Evidence |
|---|---|---|---|

Elements: reference and version, route, terms and acceptable-use policy checked, R3 exclusions, scope, teams, gatekeeper, source tier, read exceptions, separation controls (read guard and its test result, reachability), tools policy, approved interface list, gate rules, attestation form, contamination response, residual-risk statement, release criteria, counsel approval date. Then the provenance log, the release review checklist, and items for qualified counsel.

## Quality checklist
- [ ] The route came from `reverse-engineering`; counsel approved the protocol before observation; terms and acceptable-use policy were checked.
- [ ] No one read R3 parts beyond licence files and SPDX headers; exclusions are recorded.
- [ ] No implementer has had access to reference source, decompiled code, or confidential material; attestations are current, including one per change.
- [ ] Layer 1 is in place (the reference is absent from build hosts; managed settings with the sandbox and deny rules); the read guard passed its test cases and its SHA-256 matches the tested one at release; every denial is logged and none was worked around.
- [ ] A source-reading tier or read exception, if any, has counsel's written approval and a recorded residual risk.
- [ ] Every specification and answer passed the gate and has a log entry, a checksum, and a clean-room statement.
- [ ] No reference UI copy or error message text was quoted or reused.
- [ ] Every source has a register row in `source-provenance`; every implemented behaviour traces to a released specification ID.
- [ ] Every counsel gate has counsel's dated, written decision; no agent's analysis stood in for it.
- [ ] Every exposure has a logged decision and remediation; the residual-risk statement, including patents, is accepted in writing.

## Pitfalls
- An implementer who once read the reference source in a public repository or a leak.
- Specifications that paraphrase the reference's code structure instead of its behaviour.
- An AI assistant prompted with reference code, or asked to "write it like" the reference.
- A deleted reference folder whose history is still one command away in the build repository.
- Treating a guard denial as a puzzle to solve with another tool instead of a stop to report.
- Quoting a reference error message "for precision" instead of citing where it appears.
