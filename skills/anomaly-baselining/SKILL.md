---
name: anomaly-baselining
description: Build baselines for users, hosts, services, and network flows — diff activity against declared state first, then seasonal behaviour baselines with backtested thresholds. Use before a baseline hunt or when an anomaly or detection needs a reference.
---

# Anomaly baselining

## Rules
- Declared state is the allow-list. Expected entities and relationships come from declared sources: infrastructure code, the asset and cloud inventory (`cloud-inventory`), identity directory groups, the approved-tool register, declared network edges (`resource-dependency-mapping`), and the change calendar. History describes behaviour; it never authorises it. Past activity may only nominate candidates, each confirmed against a declared source and by the owner, as in `suppression-management`; otherwise an attacker already present is learned as normal.
- Keep two layers apart. The **deterministic diff** compares observed with declared: any undeclared entity or relationship is a finding, however frequent. The **behaviour baseline** describes volume, timing, and rarity among declared entities: a deviation is a lead for `threat-hunting`, not a verdict.
- Baseline per entity, or per peer group of similar entities (same role, image, or team) where one entity's history is too short. PEAK baseline hunts suggest 30 to 90 days of data for most sources and grouping similar systems, such as user desktops or application servers (splunk.com, "Baseline Hunting with the PEAK Framework", 2023-07-11, accessed 2026-11-28). Both are guidance; record the window used.
- Keep the baseline window clean: exclude declared change windows, known incidents, outages, and the period under investigation, and record each exclusion. A window that contains the intrusion learns it.
- Every threshold is labelled **guidance**, with its rationale, the backtest window, the alert count per 7 days, the false-positive share, and an owner. Claim statistical significance only with a stated method.
- Read-only. Every query has a UTC window and a limit, charged queries are approved (`log-analysis`), and each baseline is a snapshot: window, query SHA-256, result SHA-256, computed-at time in UTC.
- A deviation's severity comes from the severity rule in `detection-rule-authoring`. Peer context, seasonality, and AI enrichment may raise it; nothing lowers it or drops the deviation.
- Personal data: baseline users by pseudonymous ID with the fewest features that answer the question. Systematic monitoring of individuals can require a data protection impact assessment (`privacy-impact-assessment`); confirm with the privacy owner through the orchestrator before the first user baseline.

## Entities
| Entity | Declared state (allow-list source) | Behaviour features (examples) | Peer group |
|---|---|---|---|
| Users | Identity directory groups and roles; joiner, mover, leaver records; access review results | Sign-in source network and country, hours, authentication method, applications, privileged operations, data volume | Role or team |
| Hosts | Asset inventory, configuration management, image manifests | Process and parent pairs, listening ports, outbound destinations, installed software, local administrators, services and scheduled tasks | Same image and role |
| Services and workloads | Service catalogue, infrastructure code, Kubernetes manifests | Egress destinations, calls to other services, child processes in containers, request and error rates | Same deployment |
| Cloud principals (roles, service accounts, access keys) | IAM definitions in infrastructure code; `cloud-inventory` | API actions, regions, source networks, user agents, hours, resources created | Same principal type and service |
| Network flows | Declared edges, security groups, and firewall rules in infrastructure code; DNS zones | Source, destination, and port tuples; new external destinations and DNS names; bytes and connection counts; periodicity | Subnet or tier |

## Deterministic diffs
| Check | Declared source | Observed source | Finding when |
|---|---|---|---|
| Undeclared principal acting | IAM in infrastructure code, identity inventory | Control-plane and directory audit logs | The principal is absent from every declared source |
| Resource created outside the pipeline | Deployer identities and the `managed-by` tag convention (`infrastructure-as-code`) | Control-plane audit logs, inventory | The creator is not a declared deployer identity |
| Privileged group change | Group definitions and approved changes | Directory audit log | A membership change has no matching approved change |
| Undeclared listening port or service | Security groups, firewall rules, host role | Host and flow telemetry | A port listens or accepts traffic but is not declared |
| Undeclared network edge | Declared edges and routes | Flow logs, DNS logs | A source, destination, and port tuple is not declared |
| Unapproved software on servers | Image manifest, approved-tool register | Endpoint process and software telemetry | A binary or package is not declared |
| Undeclared location | Declared regions, egress ranges, private endpoints | Audit logs | A principal acts from a region or network not declared |

Run each diff against a dated snapshot of the declared source. A declared source that lags its own change history is stale: flag it to the owner rather than trusting either side.

## Seasonality and windows
| Pattern | Handling |
|---|---|
| Hour of day, day of week | Compare the same hour of the week across several weeks, not a rolling mean over all hours |
| Business cycles (month end, payroll, batch runs, releases) | Segment by the declared calendar and compare like with like |
| Holidays, freezes, outages | Exclude, or keep as a segment of their own |
| Declared changes | Join the change log; label deviations inside a declared window "explained by `<change ID>`" and keep them in the record |
| New entity without history | Deterministic diff and peer group only; flag cold start until the window fills |

## Thresholds (guidance)
- Security event counts are usually skewed: prefer percentiles and median-based spread over mean and standard deviation. First-seen and rare-value checks need no threshold.
- Set each threshold from a read-only backtest over a clean window, with known-bad test cases that must cross it; the owning team sets the noise budget, as in `detection-rule-authoring`.
- Over budget: narrow the feature, peer group, or segment; never raise a threshold so far that a known-bad test case no longer crosses it.

## Drift review
- Recompute baselines on a set cadence and compare the new with the previous snapshot per entity.
- Accept drift only by updating the declared source (infrastructure code, inventory, group, edge list) through its owner, never by automatic relearning, which absorbs a slow attacker.
- Retire the baseline of an entity removed from declared state; activity after removal is a finding.

## False positives
| Cause | Handling |
|---|---|
| A declared change explains it | Link the change ID; keep the record |
| Legitimate but undeclared | The owner adds it to the declared source; the diff passes after that, never through an allow-list copied from history |
| Benign everywhere | Propose a logic change to the detection engineer (`detection-rule-authoring`) |
| Environment-specific or temporary | Propose a scoped, expiring entry through `suppression-management`; never create it |

## Procedure
1. **Scope.** Entities, purpose (hunt lead, detection reference), observation window, privacy check for user baselines.
2. **Snapshot declared state** with source, path or query, and date.
3. **Collect behaviour data**, bounded and preserved (`log-analysis`); check completeness, duplicates, clock skew, and gaps (`data-quality-check`).
4. **Diff** observed against declared state.
5. **Baseline** behaviour per entity and peer group, with seasonality segments and recorded exclusions.
6. **Compare** the observation window; list deviations against guidance thresholds.
7. **Triage** each deviation and diff: explained, lead for `threat-hunting`, or a suspected compromise escalated at once through the orchestrator; score severity with evidence references.
8. **Register** baselines with owner and next review; schedule the drift review.

## Output
Baseline register:

| Baseline ID | Entity or peer group | Features | Window (UTC) and exclusions | Declared source (snapshot date) | Query and result SHA-256 | Thresholds (guidance, FP share) | Owner | Next review |
|---|---|---|---|---|---|---|---|---|

Deviations:

| ID | Entity | Layer (diff or behaviour) | Observed | Expected (source) | Severity (I, C) | Explanation or lead | Evidence reference | Status |
|---|---|---|---|---|---|---|---|---|

## Quality checklist
- [ ] Every allow-list value traces to a declared source with a snapshot date; none comes from history alone.
- [ ] Diff findings and behaviour deviations are reported separately.
- [ ] Baseline windows exclude changes, incidents, and the investigated period, and each exclusion is recorded.
- [ ] Every threshold is labelled guidance with its backtest, false-positive share, and owner.
- [ ] Every deviation has a severity from the rule and an evidence reference; none was lowered or dropped.
- [ ] User baselines are pseudonymous and cleared with the privacy owner.

## Pitfalls
- Building the allow-list from "what we saw last month", which allow-lists an attacker already present.
- A baseline window that contains the intrusion or a large migration, so the deviation looks normal.
- Letting baselines relearn automatically, which normalises a slow, low-volume attacker within weeks.
