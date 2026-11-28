# Behavioural specification — <capability area>

| Field | Value |
|---|---|
| Specification ID and version | `BS-<AREA>` v<major.minor> |
| Reference product, edition, version or build | |
| Surfaces and parity-matrix rows | UI / API / CLI / file format / integration; `<ROW-ID>`, … |
| Observation window | YYYY-MM-DD to YYYY-MM-DD |
| Authorised instances and account roles | |
| Approved interface list | Version, date, approver role |
| Sources register and observation log | Paths; ID prefix |
| Author | Specification team member ID |
| Statement | Behaviour only, written from public documentation and observation on authorised instances. No reference source, decompiled code, confidential material, or implementation code was consulted. |

## 1. Scope
- In scope:
- Out of scope:
- Assumptions (each with the observation that would confirm it):

## 2. Terms
| Term (own words) | Meaning | Interface name, if needed (approved list entry) |
|---|---|---|

## 3. Rules
| Rule ID | Dimension | Rule (own words) | Observation IDs | Confidence |
|---|---|---|---|---|
| `<AREA>-R01` | Inputs | | `OBS-<AREA>-001`, `OBS-<AREA>-004` | Reproduced |

## 4. Examples (observed test vectors)
```gherkin
# EX-<AREA>-01 | Rules: <AREA>-R01 | Observations: OBS-<AREA>-001, OBS-<AREA>-004
Scenario: <behaviour in own words>
  Given <precondition with concrete values from our test data>
  When <action on the surface>
  Then <observable outcome>
  And <further observable outcome or side effect>
```

## 5. States
```mermaid
stateDiagram-v2
  [*] --> Draft
  Draft --> Active: publish
  Active --> Archived: archive
  Archived --> Active: restore
```

| From | Event | To | Permitted actions in target state | Observation IDs |
|---|---|---|---|---|

## 6. Errors
| Condition | Observable response (class, status, code from the approved list) | Meaning of the message (paraphrased) | Partial effects | Recovery | Observation IDs |
|---|---|---|---|---|---|

## 7. Limits, defaults, and timing
| Item | Documented value (source ID) | Observed value | At the limit | Just over | Timing: n, median, range | Observation IDs |
|---|---|---|---|---|---|---|

## 8. Side effects
| Trigger | Effect | Where observed | Delay (n, median, range) | Observation IDs |
|---|---|---|---|---|

## 9. Unknowns and contradictions
| ID | Question or contradiction | Why it matters to implementers | Cheapest observation to resolve | Blocks implementation |
|---|---|---|---|---|

## 10. Change history
| Version | Date | Change | Reference version | Gate decision and SHA-256 (gatekeeper) |
|---|---|---|---|---|
