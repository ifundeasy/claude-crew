---
name: clean-room-protocol
description: Run a clean-room re-implementation of a reference product without copying its expression — separate spec and build teams, a behaviour-only spec gate, logged handoffs. Not legal advice. Use before porting or reaching parity, or after source exposure.
---

# Clean-room protocol

## Rules
- Compliance process, not legal advice. Qualified counsel approves the protocol before work starts, confirms the planned observation is allowed, and reviews before release.
- Check the reference's licence, terms of use, and any agreement for restrictions on reverse engineering, benchmarking, or competitive use before anyone observes it. Rules differ by jurisdiction and contract; counsel identifies the law in each jurisdiction in scope. For example, in the EU a person with a right to use a program may "observe, study or test the functioning of the program in order to determine the ideas and principles" while running it (Directive 2009/24/EC Art. 5(3)), and contract terms contrary to that exception are "null and void" (Art. 8); counsel confirms what applies to the facts.
- Two teams, no overlap. A person who has seen reference source, decompiled code, or confidential material about the reference never implements in the affected area.
- Specifications describe observable behaviour only: inputs, outputs, errors, limits, timings, protocol messages, file formats. Never code, pseudo-code that mirrors the reference's structure, internal names, comments, or copied text, assets, or test data.
- Every item reaching the implementation team passes the gate and enters the provenance log. Implementers ask questions in writing through the gate; answers are behaviour-only.
- Provenance uses `source-provenance`: every source the specification team uses gets a register row, and every released specification a SHA-256 checksum. Do not keep a second register.
- Tools count as people. Implementers' AI assistants, code search, and snippets must not carry reference code; record the tools used and their settings.
- The agent that designs or audits the protocol never reads reference source itself and never carries information between the teams outside the gate.

## Roles
| Role | May access | Must not | Produces |
|---|---|---|---|
| Specification team | Public documentation, standards, the running product under a lawful licence | Reference source, decompiled code, leaked or confidential material; implementing | Behavioural specifications (`behavioral-specification`), observed test vectors |
| Gatekeeper | Specifications, questions, answers, the provenance log | Writing code for the project | Gate decisions, contamination checks |
| Implementation team | Released specifications, own code, open standards, dependencies cleared by `license-compliance` | Anything about the reference that did not pass the gate; direct contact with the specification team | Code and tests |
| Counsel | Everything needed for the opinion | — | Protocol approval, exposure decisions, release opinion |

## Specification gate
| Allowed through | Stopped at the gate |
|---|---|
| "Given X, the product returns Y" statements with the observation that shows it | Code, pseudo-code, class or function names, call structure of the reference |
| Public interface names, formats, and protocols needed for compatibility, listed and approved by counsel | Documentation text copied beyond short cited quotes; error messages copied without counsel approval |
| Test vectors created by the specification team from observation or own data | Reference test suites, fixtures, sample data, screenshots with proprietary assets |
| Citations to registered public sources | Unregistered sources, hearsay about internals |

## Provenance log
| Date and time (local, UTC) | Event | Item ID | From role | To role | Gate decision | SHA-256 | Reviewer role | Notes |
|---|---|---|---|---|---|---|---|---|

Events: source registered, specification drafted, reviewed, released, question asked, answer released, exposure reported, exposure decided, release reviewed. People appear as role or team-member IDs; the mapping to names stays with the project owner.

## Contamination
| Signal | Check |
|---|---|
| Exposure reported or discovered (prior employment, public leak, a reference repository opened) | Attestations at onboarding and before each release |
| Code resembles the reference beyond what behaviour forces: identifiers, comments, odd structure | Similarity scan by someone outside the implementation team, where reference code is lawfully available to that person |
| Reproduced quirks or bugs that no specification describes | Trace the behaviour to a released specification ID |
| Large pasted blocks, missing commit history | Repository history review |

Response:
1. **Stop.** The exposed person stops work in the affected area; log what was seen, when, and the scope. No blame in the log.
2. **Assess** with counsel: what was seen and which code the person touched after the exposure.
3. **Contain.** List affected commits from history since the exposure date.
4. **Remediate** as counsel decides: unexposed implementers rewrite the affected code from the specification, or counsel accepts it in writing.
5. **Prevent.** Fix the control that failed and record it.

## Procedure
1. **Frame.** Reference product and version, behaviour in scope, purpose, jurisdictions, and the reference's licence and terms. Counsel approves before step 2.
2. **Set up.** Name the teams and the gatekeeper; separate repositories, channels, and access; collect attestations; list implementers' tools.
3. **Register sources** with `source-provenance` as the specification team uses them.
4. **Specify** behaviour from observation and public documentation with `behavioral-specification`.
5. **Gate** each specification and answer; release with checksum and a log entry.
6. **Implement** from released specifications; tests come from the released test vectors. Measure coverage with `parity-matrix`.
7. **Monitor** contamination signals during the work; respond with the steps above.
8. **Release review.** Log complete; every behaviour traced to a released specification; attestations current; dependencies cleared by `license-compliance`; counsel's written release opinion.

## Output
Protocol document:

| Element | Decision | Owner role | Evidence |
|---|---|---|---|

Elements: reference and version, terms checked, scope, teams, gatekeeper, separation controls, tools policy, approved interface list, gate rules, contamination response, release criteria, counsel approval date. Then the provenance log, the release review checklist, and items for qualified counsel.

## Quality checklist
- [ ] Counsel approved the protocol before observation started; the reference's terms were checked.
- [ ] No implementer has had access to reference source, decompiled code, or confidential material; attestations are current.
- [ ] Every specification and answer passed the gate and has a log entry with a checksum.
- [ ] Every source has a register row in `source-provenance`.
- [ ] Every implemented behaviour traces to a released specification ID.
- [ ] Every exposure has a logged decision and remediation.

## Pitfalls
- An implementer who once read the reference source in a public repository or a leak.
- Specifications that paraphrase the reference's code structure instead of its behaviour.
- An AI assistant prompted with reference code, or asked to "write it like" the reference.
