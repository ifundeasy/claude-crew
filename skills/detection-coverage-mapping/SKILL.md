---
name: detection-coverage-mapping
description: Map detection rules and telemetry to MITRE ATT&CK, rate each technique from evidence, rank gaps by threat priority, and publish a Navigator layer. Use when asked what is detected, planning detection work, or after an incident or ATT&CK release.
---

# Detection coverage mapping

## Rules
- Use the current ATT&CK release and record it: v20.1, current since 2026-10-13 (attack.mitre.org/resources/versions, accessed 2026-11-28). Releases have come each April and October; re-check before every mapping.
- After each release, re-map revoked and deprecated objects. Example: v19 split Defense Evasion into Stealth (TA0005) and Defense Impairment (TA0112), and Impair Defenses is "revoked by Disable or Modify Tools" (T1685) (attack.mitre.org/resources/updates/updates-april-2026, accessed 2026-11-28); a layer still showing the old IDs overstates or hides coverage.
- Since v18, ATT&CK data sources are deprecated and technique detections are replaced by detection strategies (`DET####`) with analytics (`AN####`) over data components (`DC####`) (attack.mitre.org/resources/updates/updates-october-2025, accessed 2026-11-28). Map telemetry to data components, and compare rules with the matching detection strategy where one exists.
- Coverage is evidence, not intent. An untested rule, a rule in shadow mode, a rule with failing tests, a rule whose data source is not flowing, or a rule hidden by a wholesale suppression counts as **none**.
- Rate per technique or sub-technique per platform in scope, not per tactic. One procedure detected does not make a technique covered.
- Rule-tag heatmaps (for example `sigma analyze attack count <OUT> <RULES>`, github.com/SigmaHQ/sigma-cli, accessed 2026-11-28) count tagged rules, not tested coverage; use them only as a draft inventory.
- Some techniques cannot be detected with the telemetry available; record "not detectable with current telemetry" and the data component that would be needed, never a rule that cannot fire.
- Read-only: rate from repository content, test results, and ingestion evidence; query a live platform only with read-only access the orchestrator provides, and never change it.

## Ratings
| Rating | Criteria | Navigator score |
|---|---|---|
| None | No rule, or only rules that are untested, `experimental`, in shadow mode, failing, disabled, wholly suppressed, or blind (data not flowing) | 0 |
| Partial | A `stable` rule with passing true-positive tests covers some in-scope procedures, platforms, or sub-techniques, or its data arrives from only part of the in-scope assets | 1 |
| Tested | `stable` rules with passing true-positive tests on the platform form, run within the current review cycle, cover every in-scope procedure and platform, and the data component arrives from every in-scope asset within its latency target | 2 |
| Not applicable | The platform or technique is out of scope, with the reason | unscored |

Validation by live emulation in a test environment strengthens "Tested"; record its date and the exercise (`detection-testing` for battle tests per rule, `purple-team-exercise` for exercises).

## Telemetry
| Data component (ID, name) | Source and log channel | In-scope assets (inventory) | Assets sending | Share | Fields present | Retention | Latency |
|---|---|---|---|---|---|---|---|

Assets sending comes from ingestion evidence, compared against the declared inventory; a source onboarded on paper but silent is not telemetry. Rows come from the source inventory in `log-source-onboarding`.

## Gap priority
Score each gap; the sum sets the priority. Record each score's reason.

| Input | 3 | 2 | 1 |
|---|---|---|---|
| Threat | In a Critical or High threat-model abuse case (`threat-modeling`), or seen in the organisation's incidents | Used by threat actors that intelligence links to the sector or technology | Other |
| Exposure | Internet-facing, identity-provider, or tier-0 platform | Internal production | Other |

| Sum | Priority |
|---|---|
| 5–6 | P1 |
| 4 | P2 |
| 2–3 | P3 |

## Procedure
1. **Scope.** ATT&CK domain and version, platforms in the estate from the inventory, threat model and incident history, and the review cycle.
2. **Inventory rules** from their specifications: ID, status, technique IDs, platforms, last passing true-positive test date. Validate every ID against the current release; list revoked and deprecated IDs with their replacements.
3. **Inventory telemetry** per data component with the share of in-scope assets sending.
4. **Rate** each technique per platform from the ratings table, citing rule IDs and test dates.
5. **Rank gaps** with the priority table.
6. **Plan** each P1 and P2 gap with options — new rule (`detection-rule-authoring`), a hunt (`threat-hunting`) where telemetry flows but no rule exists, data onboarding (`log-source-onboarding`), compensating control, or accept — each with effort in person-days and an owner, and one **Recommendation**. Gaps accepted go to `risk-assessment` with the risk owner.
7. **Publish** the coverage table and a Navigator layer: format `layer` "4.5", `navigator` at least "4.9.0", `attack` set to the version used; one technique object per `techniqueID` (`T####` or `T####.###`) with `score` from the ratings and a `comment` listing rule IDs and test dates (github.com/mitre-attack/attack-navigator, layers/spec/v4.5, accessed 2026-11-28).
8. **Repeat** each review cycle, after each ATT&CK release, and after each incident or threat-model change; show the change since the last map.

## Output
| Tactic (ID) | Technique (ID, name) | Platform | Rules (ID, status) | Data components | Last TP test | Rating | Gap priority | Planned action |
|---|---|---|---|---|---|---|---|---|

Then: counts per rating and per tactic, the change since the last map, the gap plan with options and one Recommendation, revoked or deprecated IDs re-mapped, and the Navigator layer path.

## Quality checklist
- [ ] The ATT&CK version is recorded, and every ID is valid in it.
- [ ] Every Tested or Partial rating cites a stable rule with a passing true-positive test in this cycle and flowing data.
- [ ] Untested, shadow, failing, suppressed, and blind rules are rated None.
- [ ] Telemetry shares come from ingestion evidence against the inventory.
- [ ] Gaps are ranked with the priority table; P1 and P2 gaps have options and one Recommendation.
- [ ] The Navigator layer uses format 4.5 and matches the table.

## Pitfalls
- Reporting a heatmap of rule tags as coverage, counting rules nobody has seen fire.
- Rating a technique Tested because one tool's procedure is detected, while common variants are not.
- Keeping pre-v19 Defense Evasion and Impair Defenses IDs, so new Defense Impairment techniques show as unmapped gaps or old rules as covered.
