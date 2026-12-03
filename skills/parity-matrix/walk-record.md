# Side-by-side walk record — <area>

Read this when walking an F2 area or any UI area before a parity claim (`parity-matrix` Procedure step 6, `acceptance-verification` Parity walk). The walker performs the same tasks on the reference (authorised instance) and on our build, with the same fixtures, and records differences. In a clean-room project the walker is on the specification side or independent of the implementation team; findings reach implementers in own words through the gate, never with reference screenshots or copied text.

| Field | Value |
|---|---|
| Walk ID and date | `WALK-<AREA>-<nn>`, YYYY-MM-DD |
| Reference: edition, version, instance | |
| Our build and environment | Commit or build ID |
| Contract basis | Screen specifications and parity rows walked |
| Method | Tasks walked; viewports (CSS px), themes, pixel ratios; fixture and clock; browser and version; captures stored at (specification side) |
| Walker role | Not on the implementation team |

## 1. Findings
| ID | Severity | Area and task | Observed difference (own words) | Contract row or specification ID | Owner role | Fix | Status |
|---|---|---|---|---|---|---|---|

Severity (guidance): **major** = the task is blocked or cannot be completed as specified, data is lost, or an accessibility check at WCAG 2.2 AA fails; **minor** = the task completes with extra effort or a visible inconsistency; **cosmetic** = a visual difference within the row's fidelity class; **contract** = the specification is missing, wrong, or silent, so the fix goes to the specification side first.

## 2. Matches and approved deviations
| Area and task | Result (matches / approved deviation ID) | Notes |
|---|---|---|

A difference that is not in the deviation register is a finding, never a match.

## 3. Not captured
| Area and task | Reason (state not reachable, instance limit, simulated only) | Next step and owner role |
|---|---|---|

## 4. Verdict
**PASS** (no open major or contract findings; minor and cosmetic findings have owners and target dates) · **FAIL** (any open major or contract finding) · **INCOMPLETE** (rows not captured that the claim needs).

## 5. Re-walk
| Re-walk date | Our build | Findings closed | Findings still open | New findings | Verdict |
|---|---|---|---|---|---|

Re-walk after the fixes land, on the build that will ship, until the verdict is PASS or the remaining findings become recorded deviations.
