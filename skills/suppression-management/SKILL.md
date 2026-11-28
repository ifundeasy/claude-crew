---
name: suppression-management
description: Manage allow-list, suppression, and silence entries for detection rules as one register — reason, narrowest scope, owner, separate approver, enforced expiry. Use when a rule is noisy, an alert needs muting for a change, or suppressions need review.
---

# Suppression management

## Rules
- One register for every kind of exclusion: allow-list entries (known-good entities excluded from a rule's logic), suppressions (matching alerts hidden for a period), alerting-layer silences, and inhibitions that can mute security alerts. Each is an entry with the fields below, or it does not exist.
- Allow-list values come from declared sources: infrastructure code, the asset inventory, identity directory groups, the approved-tool and scanner register. Reference the source (a lookup generated from it) rather than copying values. Historical activity may only nominate candidates, each confirmed against a declared source and by the entity's owner; otherwise an attacker already present gets allow-listed.
- Narrowest scope: one rule ID, one entity, the specific field values, and a time window where the cause is temporary. Never a wildcard rule, a wildcard entity, or "all rules for this host"; that disables detection and is a rule change with review.
- A benign pattern that holds everywhere belongs in the rule's logic (`detection-rule-authoring`, a new version with tests); suppressions are for environment-specific or temporary cases.
- Every entry has an absolute expiry date (`YYYY-MM-DD`, UTC). Renewal is a new request with a new approval; nothing renews automatically. The maximum lifetime per type is set by policy and recorded in the register header.
- Approval by a named role other than the requester and the author. Security-relevant entries need an independent `change-security-review` (rule N9: owner, reason, scoped match, expiry).
- Suppress notification, not evidence: matched events are still stored and tagged with the entry ID where the platform allows, so hunts and coverage reviews see them.
- Automation and AI-assisted triage (`llm-assisted-triage`) never create, extend, or widen an entry.
- No secret values; identify entities by host name, resource ID, or service account rather than personal data where possible.
- Prepare entries in the working tree; the orchestrator activates, and expiry removes, them. Never delete or disable an entry or a rule yourself; propose removal.

## Register entry
| Field | Content |
|---|---|
| ID | `SUP-<YYYYMMDD>-<n>`, never reused |
| Type | allow-list, suppression, silence, inhibition |
| Rule | Rule ID and version it applies to; never `*` |
| Scope | Entity and field values matched, and time window if any |
| Reason | The benign cause, with evidence (ticket, change, inventory record) |
| Source | Declared inventory or infrastructure reference for allow-lists; change ticket for windows |
| Requester, owner, approver | Roles; approver differs from requester |
| Created, expires | `YYYY-MM-DD`; expiry within the policy maximum for the type |
| Review | Next review date; hit count at the last review |
| Coverage impact | What the entry hides; the compensating control if any |
| Status | proposed, approved, active, expired, rejected |

## Vendor-neutral and platform forms
| Form | Use | Expiry |
|---|---|---|
| Sigma filter (filters specification 2.1.0: `filter.rules` naming rule IDs, `selection`, `condition`; github.com/SigmaHQ/sigma-specification, accessed 2026-11-28) | Allow-list in rule logic, portable across platforms | Not in the format: enforce from the register |
| Platform exception or lookup | Allow-list generated from an inventory | From the register, or the platform's own field where it has one |
| Alertmanager silence | Timed mute of notifications | Required `endsAt`, with `matchers`, `startsAt`, `createdBy`, `comment` (alertmanager `api/v2/openapi.yaml`, accessed 2026-11-28); `amtool silence add` defaults to `--duration 1h` |

## Enforcement and review
- A scheduled check (CI job or platform task) fails when an entry lacks a field, has a wildcard rule or entity, an approver equal to the requester, an expiry beyond the policy maximum, or an expiry in the past while still active; it also lists entries expiring within the next review period. Example over a JSON register with ISO dates: `jq -r --arg today "$(date -u +%F)" '.entries[] | select(.status == "active" and .expires < $today) | .id' suppressions.json`.
- On expiry the entry stops matching and the alert fires again; the owner renews through a new approval or lets it lapse.
- Review cadence, set by policy: per entry, still needed, still narrowest, hit count since last review, source still valid (asset still in inventory). An entry with zero hits for a full cycle is proposed for removal.
- Audit trail: the register's version history plus the platform's audit log record who requested, approved, activated, renewed, and expired each entry, and when.

## Procedure
1. **Receive** the request: rule, alerts, claimed benign cause, requester.
2. **Verify the cause** from evidence: the alert payloads, the declared source, the owner's confirmation through the orchestrator; never from "it happens every day".
3. **Choose the form:** fix the rule logic if the pattern holds everywhere; otherwise allow-list from inventory, or a timed suppression or silence for a window.
4. **Scope** to the narrowest match and state what it hides.
5. **Write the entry** with all fields and the expiry; add a test fixture showing the excluded event does not alert and a near-miss still does.
6. **Hand over** the diff with SHA-256 for approval and review; activation is the orchestrator's.
7. **Review** the register on its cadence; propose renewals and removals with hit counts.

## Output
| ID | Type | Rule | Scope | Reason | Source | Owner | Approver | Expires | Hits since review | Status |
|---|---|---|---|---|---|---|---|---|---|---|

## Quality checklist
- [ ] Every entry has reason, narrowest scope, owner, approver other than the requester, and an absolute expiry.
- [ ] Allow-list values trace to a declared inventory or infrastructure source, not past activity.
- [ ] No entry matches all rules, all entities, or disables a rule.
- [ ] A test proves the excluded case is silent and a near-miss still fires.
- [ ] Expiry is enforced by a scheduled check; suppressed matches remain searchable.

## Pitfalls
- "Temporary" suppressions without expiry that outlive the change window by years.
- Allow-listing a host by name when only one process on it is benign, hiding everything else on that host.
- Building an allow-list from a month of traffic that already contained the intruder's activity.
