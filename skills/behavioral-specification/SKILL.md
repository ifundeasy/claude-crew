---
name: behavioral-specification
description: Specify a reference product's observable behaviour for clean-room re-implementation — rules and Given/When/Then examples from public docs and authorised observation, traced, with no implementation hints. Use for clean-room, porting, or parity work.
---

# Behavioural specification

## Rules
- Behaviour only, seen from outside. Evidence comes from the source ladder below, within the tier `clean-room-protocol` sets: under the default strict tier, public documentation and observation of the running product on instances we are authorised to use, within the terms counsel approved. Never decompiled code, leaked or confidential material, hearsay about internals, our own implementation, source-available or enterprise parts of the reference (route R3, `reverse-engineering`), or reference source outside an approved tier.
- Access order is not truth precedence. Read sources in ladder order, least exposure first, and climb only when the lower rungs cannot answer the question. When sources disagree, observation wins over documentation and over repository content: specify the observed behaviour, record the other, and list the contradiction; whether to match it is a `parity-matrix` deviation decision.
- An observation is one recorded look at the reference: a documentation passage read, a measurement, or an action performed on an authorised instance. Every observation has an ID and a register row with checksum (`source-provenance`); every statement cites at least one observation ID. A statement without one is marked **Unknown** or deleted.
- Own words. Paraphrase documentation; a short quote appears only cited, and only where counsel's approved list allows it. UI copy, labels, and human-readable error messages are cited by location (surface, screen, state, message position), never quoted and never reused as our copy. A literal name or code appears only when interoperability needs it and counsel's approved interface list contains it; cite the list entry.
- No implementation hints: no code, pseudo-code, algorithms, data structures, internal names, constants, regular expressions, queries, storage or caching guesses, or "probably implemented as". State what an outside observer sees; an inferred mechanism is not a statement.
- Comparison only: a reference figure (limit, timeout, size, threshold) that only non-public material carries, such as an implementation diff under an approved tier, is recorded as "reference value, comparison only". The rule names the role that sets our value; our test asserts ours.
- Own test data only: synthetic values we created. No customer data, personal data, or the reference's sample data. Observation accounts are dedicated accounts registered truthfully in the organisation's name, no more than the terms allow, under conditions counsel cleared; their credentials never appear in a specification.
- Authorised instances are ones we own or license: our own tenant or a self-hosted instance under the reference's licence. Never a partner's, customer's, or parent organisation's tenant.
- Pin the context. Every observation records edition, version or build, configuration, locale and time zone, account role, and date and time (local and UTC, `operating-principles` §9). A reference version change makes affected rules unverified until re-observed; a new observation that contradicts a rule supersedes it in a new specification version, never by silent edit.
- Reproduce before relying: a rule rests on at least two agreeing observations from a fresh state, or is marked "observed once". Timing and non-deterministic behaviour report n, median, and range; an observed value is not a guaranteed limit unless documentation states it.

## Source ladder
Access order, least exposure first. The tier (`clean-room-protocol`) decides how high the specification side may climb; route R3 parts stay closed at every rung.

| Rung | Source | Strict tier (default) | Ordered source reading tier | Output may carry |
|---|---|---|---|---|
| 1 | Public documentation, help centre, published standards | Yes | Yes | Behaviour in own words |
| 2 | Published interface descriptions (API description, schemas, type definitions) whose licence counsel cleared for this use | Yes | Yes | Interface names on the approved list |
| 3 | Public release notes, changelogs, status and deprecation notices | Yes | Yes | Behaviour and version changes |
| 4 | Observation and measurement of an authorised instance | Yes | Yes | Behaviour, measured values |
| 5 | Commit subjects and bodies; UI text catalogue (cited by location) | No | Yes, logged | Behaviour; strings by location only |
| 6 | Reference tests, read in a diff | No | Yes, logged | Behaviour sentences; figures as comparison only |
| 7 | Reference implementation, read in a diff; the current tree only where the approval names it | No | Yes, logged | Behaviour sentences; figures as comparison only |

Logged = a register row per read with version or commit, path, and kind (test or implementation). A question the running product answers is never taken to rung 5 or above; a UI component file is never read for something the rendered screen shows.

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
| Presentation (UI) | Layout, size, position, spacing, typography, colour, motion, per breakpoint and theme (UI measurement) | "At 375 CSS px the action bar sits below the list, full width." |

Choose probe inputs with `test-case-design` (equivalence partitions, boundary values, state transitions) and enumerate UI states to probe with `interaction-states`.

## UI measurement
Measure the rendered reference instead of describing it; the measurement record feeds `screen-specification`.

| Item | Method |
|---|---|
| Viewports | At least one narrow phone, one tablet, and one desktop width (guidance: 375, 768, 1280 CSS px), plus the product's own breakpoints |
| Themes and density | Light and dark where offered; device pixel ratio 1 and 2 |
| Values | Computed values in the browser (size, position, spacing, font, colour, radius, shadow, motion duration and easing), never class names, DOM identifiers, or stylesheet text |
| Fixtures | Fixed synthetic data, fixed placements, fixed clock, locale, and time zone, so a re-measurement compares like with like |
| Repeats | n per value; report median and range where values vary |
| Rare states | Produce them by rewriting the responses inside our own test browser (request interception), only where counsel's observation conditions allow it. Never send crafted traffic to the reference server or alter its data beyond normal use. Mark every such row **simulated** |

## Confidence
| Level | Meaning |
|---|---|
| Reproduced | Two or more agreeing observations from a fresh state on the pinned version |
| Observed once | One observation; reproduce before implementation relies on it |
| Simulated | Produced by rewriting responses in our own browser; shows presentation, not server behaviour |
| Documented only | Public documentation states it; not yet observed |
| Contradicted | Sources disagree; the observed behaviour is specified |
| Unknown | Neither documented nor observed; the resolving observation is named |

## Procedure
1. **Frame.** Capability area, reference product, edition, and version; route and tier; surfaces in scope with their `parity-matrix` row IDs; authorised instances and account roles; counsel's observation conditions; the approved interface list version. Without counsel's approval or an authorised instance, stop and ask.
2. **Read public sources** first (rungs 1–3). Register each page, grade it (`desk-research`), log each relevant passage as a documentation observation, and turn its claims into hypotheses.
3. **Plan observations.** For each hypothesis and dimension: probe inputs, preconditions, steps, measurements, and what to capture. Steps on an authorised instance are run by the orchestrator or an authorised person, never by guessing.
4. **Observe, measure, and log** one row per observation (Observation log). Raw captures (responses, exports, screen captures of our own data) stay on the specification side; checksum and register each.
5. **Climb the ladder** only for questions rungs 1–4 cannot answer, only within the tier, logging every read above rung 4.
6. **Write rules,** numbered `<AREA>-R<nn>`, one behaviour each, in own words, with observation IDs and confidence.
7. **Write examples** in Given/When/Then with concrete values from our test data (`acceptance-criteria`): main path, boundaries at and just over each limit, errors, permissions, and states. Each cites observation IDs; together they are the observed test vectors.
8. **Mark unknowns and contradictions:** the question, why it matters to an implementer, the cheapest observation that settles it, and whether it blocks implementation.
9. **Clean.** Remove implementation hints, internal names, quoted UI copy or messages, copied text beyond the approved list, proprietary assets, and personal data. Check that every statement cites an observation. Write the clean-room statement: the rungs and source IDs actually used, the tier, any read exception, and honest notes.
10. **Submit to the gate.** The gatekeeper reviews, releases with a SHA-256, and logs it (`clean-room-protocol`). Answer implementers' written questions the same way: behaviour only, with observation IDs, through the gate.
11. **Maintain.** On each reference release, re-observe the affected rules, record the changes, and raise the specification version.

## Observation log
| Obs ID | Date and time (local, UTC) | Rung | Surface (docs, UI, API, CLI, file, integration) | Edition and version | Instance and account role | Configuration, locale, time zone, viewport, theme | Action and input (our data) | Observed result (own words) | Simulated | Source ID | Capture SHA-256 | Observer role |
|---|---|---|---|---|---|---|---|---|---|---|---|---|

IDs: `OBS-<AREA>-<nnn>`, never reused. The own-words columns travel with the specification; raw captures cross the gate only if the gatekeeper approves them.

## Output
Use [specification-template.md](specification-template.md): header with the clean-room statement, scope, terms, rules, examples, states, errors, limits and defaults and timing, side effects, UI measurement record, unknowns and contradictions, change history.

## Quality checklist
- [ ] Every rule and example cites at least one observation ID; every observation has a register row and its capture a checksum.
- [ ] Sources were used in ladder order within the tier; every read above rung 4 is logged; no R3 part was read.
- [ ] Every dimension is specified, marked Unknown, or marked not applicable with a reason.
- [ ] Boundaries at and just over each limit, errors, permissions, and states have examples with concrete values from our test data.
- [ ] No code, pseudo-code, internal names, constants, or mechanism guesses; no quoted UI copy or messages; no text or assets beyond the approved interface list.
- [ ] Figures only non-public material carries are marked comparison only, with the role that sets our value.
- [ ] UI measurements state viewport, theme, pixel ratio, and fixture; simulated rows are marked.
- [ ] Contradictions are listed; timing statements give n, median, and range; confidence is stated per rule.
- [ ] Edition, version, and configuration are pinned; each unknown names the observation that would resolve it; the clean-room statement names the inputs actually used.

## Pitfalls
- Explaining an observation with what the product "probably does internally": it reads as design and steers implementers toward the reference's structure.
- Pasting the reference's error messages, labels, or help text because they are "just strings".
- Generalising one observation on one configuration into a rule, or one latency sample into a limit.
- Reading a component file for a size the rendered screen shows, or recording class names instead of computed values.
- Forcing a rare state by sending crafted requests to the reference's server.
- Copying a reference figure into our requirements instead of marking it comparison only.
