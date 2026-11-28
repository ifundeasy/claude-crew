---
name: behavioral-specification
description: Specify a reference product's observable behaviour for clean-room re-implementation — rules and Given/When/Then examples from public docs and authorised observation, traced, with no implementation hints. Use for clean-room, porting, or parity work.
---

# Behavioural specification

## Rules
- Behaviour only, seen from outside. Evidence is public documentation and observation of the running product on instances we are authorised to use, within the terms counsel approved (`clean-room-protocol`). Never source code, decompiled code, leaked or confidential material, hearsay about internals, or our own implementation.
- An observation is one recorded look at the reference: a documentation passage read, or an action performed on an authorised instance. Every observation has an ID and a register row with checksum (`source-provenance`); every statement cites at least one observation ID. A statement without one is marked **Unknown** or deleted.
- Observation beats documentation. When they disagree, specify the observed behaviour, record the documented one, and list the contradiction; whether to match it is a `parity-matrix` deviation decision.
- Own words. Paraphrase documentation, UI copy, and messages. A literal string, name, or code appears only when interoperability needs it and counsel's approved interface list contains it; cite the list entry.
- No implementation hints: no code, pseudo-code, algorithms, data structures, internal names, storage or caching guesses, or "probably implemented as". State what an outside observer sees; an inferred mechanism is not a statement.
- Own test data only: synthetic values we created. No customer data, personal data, or the reference's sample data.
- Pin the context. Every observation records edition, version or build, configuration, locale and time zone, account role, and date and time (local and UTC, `operating-principles` §9). A reference version change makes affected rules unverified until re-observed.
- Reproduce before relying: a rule rests on at least two agreeing observations from a fresh state, or is marked "observed once". Timing and non-deterministic behaviour report n, median, and range; an observed value is not a guaranteed limit unless documentation states it.

## Behaviour dimensions
| Dimension | Observe and state | Example statement (own words) |
|---|---|---|
| Inputs | Fields and parameters, types, formats, required or optional, accepted ranges and lengths, encodings, normalisation | "A name of 1 to 80 characters is accepted; surrounding spaces are removed before saving." |
| Outputs | Fields shown or returned, structure, ordering, formatting, rounding, units, encoding, pagination | "Amounts are shown with two decimals, rounded half up." |
| States | Lifecycle states, allowed transitions and their triggers, what each state permits | "An archived item can be restored but not edited." |
| Errors | Triggering condition, error class or status, which input is reported, partial effects, recovery | "A duplicate name is rejected; nothing is saved." |
| Limits | Sizes, counts, quotas, rate limits, page caps, truncation; behaviour at and just over each limit | "The 51st upload in an hour is refused until the hour ends." |
| Defaults | Values applied when input is absent; defaults by plan, locale, or role; precedence of settings | "Without a due date, none is set; no reminder is sent." |
| Timing | Latency (n, median, range), timeouts, expiry, delay before a change is visible, schedules | "An invitation expires after the documented period; observed n=3." |
| Side effects | Other records changed, notifications, emails, webhooks, audit entries, files produced, usage counted | "Deleting a project sends one webhook event per open task." |
| Permissions | What each role may see and do; what a denied actor sees | "A viewer sees the export action disabled." |

Choose probe inputs with `test-case-design` (equivalence partitions, boundary values, state transitions) and enumerate UI states to probe with `interaction-states`.

## Confidence
| Level | Meaning |
|---|---|
| Reproduced | Two or more agreeing observations from a fresh state on the pinned version |
| Observed once | One observation; reproduce before implementation relies on it |
| Documented only | Public documentation states it; not yet observed |
| Contradicted | Documentation and observation disagree; the observed behaviour is specified |
| Unknown | Neither documented nor observed; the resolving observation is named |

## Procedure
1. **Frame.** Capability area, reference product, edition, and version; surfaces in scope with their `parity-matrix` row IDs; authorised instances and account roles; counsel's observation conditions; the approved interface list version. Without counsel's approval or an authorised instance, stop and ask.
2. **Read public documentation** first. Register each page, grade it (`desk-research`), log each relevant passage as a documentation observation, and turn its claims into hypotheses.
3. **Plan observations.** For each hypothesis and dimension: probe inputs, preconditions, steps, and what to capture. Steps on an authorised instance are run by the orchestrator or an authorised person, never by guessing.
4. **Observe and log** one row per observation (Observation log). Raw captures (responses, exports, screen captures of our own data) stay on the specification side; checksum and register each.
5. **Write rules,** numbered `<AREA>-R<nn>`, one behaviour each, in own words, with observation IDs and confidence.
6. **Write examples** in Given/When/Then with concrete values from our test data (`acceptance-criteria`): main path, boundaries at and just over each limit, errors, permissions, and states. Each cites observation IDs; together they are the observed test vectors.
7. **Mark unknowns and contradictions:** the question, why it matters to an implementer, the cheapest observation that settles it, and whether it blocks implementation.
8. **Clean.** Remove implementation hints, internal names, copied text beyond the approved list, proprietary assets, and personal data. Check that every statement cites an observation.
9. **Submit to the gate.** The gatekeeper reviews, releases with a SHA-256, and logs it (`clean-room-protocol`). Answer implementers' written questions the same way: behaviour only, with observation IDs, through the gate.
10. **Maintain.** On each reference release, re-observe the affected rules, record the changes, and raise the specification version.

## Observation log
| Obs ID | Date and time (local, UTC) | Surface (docs, UI, API, CLI, file, integration) | Edition and version | Instance and account role | Configuration, locale, time zone | Action and input (our data) | Observed result (own words) | Source ID | Capture SHA-256 | Observer role |
|---|---|---|---|---|---|---|---|---|---|---|

IDs: `OBS-<AREA>-<nnn>`, never reused. The own-words columns travel with the specification; raw captures cross the gate only if the gatekeeper approves them.

## Output
Use [specification-template.md](specification-template.md): header and statement, scope, terms, rules, examples, states, errors, limits and defaults and timing, side effects, unknowns and contradictions, change history.

## Quality checklist
- [ ] Every rule and example cites at least one observation ID; every observation has a register row and its capture a checksum.
- [ ] Every dimension is specified, marked Unknown, or marked not applicable with a reason.
- [ ] Boundaries at and just over each limit, errors, permissions, and states have examples with concrete values from our test data.
- [ ] No code, pseudo-code, internal names, or mechanism guesses; no text, UI copy, or assets beyond the approved interface list.
- [ ] Contradictions are listed; timing statements give n, median, and range; confidence is stated per rule.
- [ ] Edition, version, and configuration are pinned; each unknown names the observation that would resolve it.

## Pitfalls
- Explaining an observation with what the product "probably does internally": it reads as design and steers implementers toward the reference's structure.
- Pasting the reference's error messages, labels, or help text because they are "just strings".
- Generalising one observation on one configuration into a rule, or one latency sample into a limit.
