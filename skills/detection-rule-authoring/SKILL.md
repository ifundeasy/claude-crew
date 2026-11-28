---
name: detection-rule-authoring
description: Write or change a detection rule as tested content — a spec with deterministic severity and ATT&CK mapping, Sigma and platform logic, tests, a noise budget, a runbook. Use when a threat or gap needs detection, or a rule is noisy or missed an attack.
---

# Detection rule authoring

## Rules
- Specification first. No logic without a written intent, data source, severity rule, ATT&CK mapping, and test plan; fill [rule-spec-template.md](rule-spec-template.md).
- One rule, one intent: one behaviour on one data source family. A sequence across sources is a correlation rule that names its base rules.
- Vendor-neutral logic first. Write Sigma (rules specification 2.1.0, 2025-08-02, github.com/SigmaHQ/sigma-specification, accessed 2026-11-28) where the logic fits one log source or a Sigma correlation; then the platform form. Where Sigma cannot express it (stateful, statistical, or cross-source joins), write pseudologic in the specification and the platform form only.
- Map to the current ATT&CK release: v20.1, current since 2026-10-13 (attack.mitre.org/resources/versions, accessed 2026-11-28); re-check at authoring time and record the version. Record tactic, technique, and sub-technique IDs in the specification; Sigma's tags appendix 2.1.0 predates ATT&CK v19 and still lists `defense-evasion`, which v19 split into Stealth (TA0005) and Defense Impairment (TA0112) (attack.mitre.org/resources/updates/updates-april-2026, accessed 2026-11-28).
- Severity comes from the deterministic rule below, written into the specification. Enrichment, automation, and AI-assisted triage may add findings or raise severity; they never lower it or drop a finding. Lowering a rule's severity is a specification change with review. AI-assisted triage design: `llm-assisted-triage`.
- Exclusions inside the logic reference declared inventories (asset inventory, infrastructure code, identity directory groups, approved-tool lists), never values copied from past activity. Environment-specific or temporary exclusions go through `suppression-management`.
- Every rule ships with at least one true-positive and one false-positive test that pass against the platform form, and an alert runbook (`runbook-writing`, alert variant). Without them it stays `experimental`.
- Test events are synthetic or masked: no real secrets, personal data, or live malware. Never run attack tooling to produce events; request emulation through the orchestrator (`detection-testing`).
- Never deploy, enable, disable, or delete a rule on a platform. Hand the reviewed files to the orchestrator.

## Severity rule
Score two inputs; record each with a one-line reason.

| Input | 3 | 2 | 1 |
|---|---|---|---|
| I — impact if a true positive (I table of [severity-scale.md](../security-architecture-review/severity-scale.md)) | Administrative control; secrets, keys, or bulk sensitive data; tampering with audit logs or detection | One user's or one service's data or privileges; partial loss of logging | A foothold or reconnaissance with no privilege or data reach yet |
| C — confidence of the logic | Invariant behaviour or exact known-bad indicator with no legitimate use in the declared estate (canary credential used) | Behaviour with legitimate uses, excluded only by declared inventory | Weak or contextual signal, useful mainly in correlation |

| I + C | Severity | Sigma `level` |
|---|---|---|
| 6 | Critical | `critical` |
| 5 | High | `high` |
| 4 | Medium | `medium` |
| 3 | Low | `low` |
| 2 | Informational | `informational` |

Raise-only modifiers are declared in the specification as field conditions, each raising one level up to Critical: target in the tier-0 or production inventory, actor in a privileged identity group, or another Medium-or-higher alert on the same entity within a stated window. Sigma `level` holds the base severity; modifiers live in the platform form or enrichment and are tested.

## Test cases
| Type | Proves | Minimum |
|---|---|---|
| Positive (true positive) | Fires on the documented procedure | One per procedure and platform variant in scope |
| Negative (false positive) | Stays silent on legitimate look-alikes from declared tools and admin work | One per false-positive note |
| Edge | Holds under variation | Case, path, quoting, encoding, and argument-order variants; missing or null fields; threshold ± 1; window boundaries; late events; truncated or multi-value fields |
| Severity | Computes the stated level | Base case plus one per modifier; none lowers severity |

Each test asserts fire or no fire, severity, entity fields, and dedup key. Derive boundaries with `test-case-design`; keep fixtures deterministic (fixed timestamps, no network) per `automated-testing`.

## Performance and noise budget
- Schedule interval S and lookback L ≥ S + the measured maximum ingestion delay of the source, so late events are not missed; overlapping windows rely on the dedup key so one event alerts once.
- Filter on indexed fields first; avoid leading wildcards and regular expressions on high-volume fields and unbounded joins. Record runtime and data scanned on a representative window against the platform's limits.
- Noise budget: maximum alerts per 7 days and maximum false-positive share at the rule's severity, set by the owning team and recorded in the specification.
- Estimate noise with a read-only backtest over a bounded window (`log-analysis`; charged queries need approval). Over budget: narrow the logic or add a scoped, expiring suppression; never lower severity.

## Lifecycle and versioning
| Status (Sigma value) | Meaning | Promote when |
|---|---|---|
| `experimental` | Written; local tests pass | Review GO and orchestrator deploys in shadow mode (recorded, not paged) |
| `test` | Running in shadow mode; noise measured | Within noise budget for the stated observation window; runbook tested; latency measured (battle tests, `detection-testing`) |
| `stable` | Live, routed by severity | Reviewed every cycle and after each ATT&CK release |
| `deprecated` | Replaced or retired | Replacement and coverage impact recorded; removal is the orchestrator's |

Keep the ID stable. Version as major (what fires changes), minor (coverage or exclusion added), patch (metadata). Use Sigma `related` (`derived`, `obsolete`, `merged`, `renamed`, `similar`) between rules, and update `modified` (`YYYY-MM-DD`).

## Procedure
1. **Frame.** The threat, incident, or gap; technique IDs in the current ATT&CK release; search existing rules by technique ID to extend rather than duplicate.
2. **Confirm data.** The data source sends the fields the logic needs, with known latency and retention, from schema and sample events. If not, stop and flag it for `log-source-onboarding`.
3. **Specify** with the template: intent, severity inputs and modifiers, false-positive notes (`Unknown` or `Unlikely` when none, per the SigmaHQ rule convention), owner, noise budget.
4. **Write the tests** first and watch them fail against an empty rule.
5. **Write the logic** in Sigma; run `sigma check`; convert with pinned backend and pipeline (`sigma convert -t <backend> -p <pipeline> <rule>`) and read the output query; hand-write the platform form where conversion falls short. Never enable `--enable-template-vars` or `--allow-external-sources` on third-party rules; sigma-cli warns the first "can be dangerous and allow arbitrary code execution" (github.com/SigmaHQ/sigma-cli, `check.py`, accessed 2026-11-28).
6. **Run** all tests against the platform form; backtest for noise where read-only access is provided.
7. **Respond.** Write the alert runbook and set the routing key (`alert-routing`).
8. **Hand over:** files with SHA-256, test output with tool versions, noise estimate, rollout (shadow, then live), and rollback (redeploy the previous version), for independent review (`change-security-review`) through the orchestrator.

## Output
The specification from the template, the Sigma and platform rule files, test fixtures, and the runbook, then:

| Rule ID | Version | ATT&CK (version, IDs) | Base severity (I, C) | Modifiers | Tests (TP / FP / edge / severity, pass) | Noise estimate vs budget | Runbook | Files (SHA-256) |
|---|---|---|---|---|---|---|---|---|

## Quality checklist
- [ ] Every specification field is filled; ATT&CK IDs are valid in the recorded release.
- [ ] Severity follows I + C and raise-only modifiers; each has a test.
- [ ] True-positive, false-positive, and edge tests pass against the platform form, not only Sigma.
- [ ] Exclusions reference declared inventories; none is copied from past activity.
- [ ] Lookback covers ingestion delay; noise estimate is within budget or the tuning is stated.
- [ ] Runbook linked, owner named, no secret or personal data in rules or fixtures.

## Pitfalls
- Testing only the Sigma rule, while the converted query drops a field or modifier the backend does not support.
- Excluding "everything seen last month", which allow-lists an attacker already present.
- A lookback equal to the schedule, silently missing events that arrive late.
