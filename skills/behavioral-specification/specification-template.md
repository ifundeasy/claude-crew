# Behavioural specification — <capability area>

| Field | Value |
|---|---|
| Specification ID and version | `BS-<AREA>` v<major.minor> |
| Reference product, edition, version or build | |
| Surfaces and parity-matrix rows | UI / API / CLI / file format / integration; `<ROW-ID>`, … |
| Observation window | YYYY-MM-DD to YYYY-MM-DD |
| Authorised instances and account roles | |
| Route and source tier | R1–R4 (`reverse-engineering`); strict or ordered source reading (approval reference) |
| Approved interface list | Version, date, approver role |
| Sources register and observation log | Paths; ID prefix |
| Author | Specification team member ID |
| Clean-room statement | Behaviour only. Inputs actually used: ladder rungs <list> and source IDs <list>; tier <strict / ordered source reading>; read exceptions <none / decision ID>. Not consulted: decompiled code, confidential material, source-available or enterprise parts, our implementation<, reference source (strict tier)>. Notes: <rungs that gave nothing, areas observed once, figures marked comparison only, simulated rows> |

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
| Condition | Observable response (class, status, code from the approved list) | Message location (never quoted) | Meaning of the message (paraphrased) | Partial effects | Recovery | Observation IDs |
|---|---|---|---|---|---|---|

## 7. Limits, defaults, and timing
| Item | Documented value (source ID) | Observed value | Comparison-only value and who sets ours | At the limit | Just over | Timing: n, median, range | Observation IDs |
|---|---|---|---|---|---|---|---|

## 8. Side effects
| Trigger | Effect | Where observed | Delay (n, median, range) | Observation IDs |
|---|---|---|---|---|

## 9. UI measurement record
Method: browser and version, how computed values were read, fixture, clock, locale, time zone, repeats.

| Surface and state | Viewport (CSS px) | Theme | Pixel ratio | Element (own words) | Measured values (size, position, spacing, type, colour, motion) | n, median, range | Simulated | Observation IDs |
|---|---|---|---|---|---|---|---|---|

## 10. Unknowns and contradictions
| ID | Question or contradiction | Why it matters to implementers | Cheapest observation to resolve | Blocks implementation |
|---|---|---|---|---|

## 11. Change history
| Version | Date | Change | Reference version | Gate decision and SHA-256 (gatekeeper) |
|---|---|---|---|---|
