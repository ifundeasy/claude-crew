---
name: alert-routing
description: Design or change how alerts reach people — severity-based routing, paging, escalation, dedup and grouping that never drop alerts, and verified delivery. Use when adding a rule or receiver, or when alerts are missed, duplicated, misrouted, or late.
---

# Alert routing

## Rules
- Route on the severity the rule computed (`detection-rule-authoring`) and the owner in its specification. Routing never re-scores: it may escalate, never downgrade, drop, or close an alert. Automation and AI-assisted triage may add context or escalate only.
- Every alert reaches exactly one owning team rota by role, carries its runbook link and dedup key, and has a fallback route for unmatched alerts: unmatched security alerts page the security on-call, unmatched service alerts page the owning service on-call (or a platform on-call when no owner matches). Service and SLO alerts take symptom choice, burn-rate thresholds, and page versus ticket from `alerting-design`; this matrix then routes them.
- Critical and High page a human at any hour. Quiet hours, maintenance windows, mute intervals, and digests apply only to Medium and below. In Prometheus Alertmanager a muted route "will not send any notifications" (prometheus.io/docs/alerting/latest/configuration, accessed 2026-11-28), so no paging route carries `mute_time_intervals` or `active_time_intervals`.
- A security alert closes only with a human disposition (true positive, benign true positive, false positive); dispositions feed the rule's noise budget. Auto-resolve applies to state alerts (a service is down), never to security events.
- Delivery is verified end to end, continuously; an unverified route counts as broken.
- Authenticate every hop: TLS with certificate verification, receiver authentication (mutual TLS, token, or basic auth), and signed payloads where the receiver acts on them. Integration keys and signing secrets are referenced by secret-store name, never written in configuration or output (`secrets-management`).
- Alert payloads carry the minimum: entity identifiers, rule, severity, time, and a link to the event; no secret values and as little personal data as the responder needs.
- Prepare routing changes in the working tree; the orchestrator applies them after review.

## Routing matrix
| Severity | Channel | Paging | Acknowledge target | Escalation | Quiet hours |
|---|---|---|---|---|---|
| Critical | Page primary on-call; open incident channel | Yes, 24×7 | `<policy>` | Secondary, then incident commander, then security incident response (`incident-response`) | Never |
| High | Page primary on-call | Yes, 24×7 | `<policy>` | Secondary, then team lead | Never |
| Medium | Team queue and ticket | Business hours | `<policy>` | Team lead after the target lapses | Allowed |
| Low | Ticket or daily digest | No | Next review | None | Allowed |
| Informational | Searchable store, hunting input | No | None | None | n/a |

Fill each `<policy>` from the organisation's response policy and record its source; no standard sets these numbers.

## Deduplication, grouping, and inhibition
- Dedup key: rule ID plus primary entity (host, identity, resource), plus a time bucket where repeated events are distinct incidents. A repeat updates the open alert's count and last-seen time instead of paging again.
- Group by rule and entity or service. A group's severity is the highest in it. Alertmanager defaults are `group_wait` 30s, `group_interval` 5m, `repeat_interval` 4h (prometheus.io, configuration, accessed 2026-11-28); set them per route and record why.
- Storm control: above a stated rate from one rule, collapse into one storm alert with the count at the highest member severity; never discard members.
- Inhibition mutes a target alert while a source alert fires on equal labels. An inhibition that can mute a security alert is a suppression: register it with `suppression-management`.

## Escalation, acknowledgement, and ownership
- At least two escalation levels per paging route, by rota, each with a time threshold; the last level is a role that is always staffed.
- Acknowledgement means a named responder owns the alert; it does not resolve it. An unacknowledged page escalates at its threshold.
- Re-route, rather than close, an alert that reached the wrong team, and fix the route.

## Delivery verification
| Check | How | Failure means |
|---|---|---|
| Heartbeat | An always-firing alert on every receiver path; an external dead man's switch pages when it stops ("an alert meant to ensure that the entire alerting pipeline is functional", runbooks.prometheus-operator.dev, Watchdog, accessed 2026-11-28) | The pipeline is down; page through an independent path |
| Sequence numbers | Each source numbers its alerts; the receiver checks for gaps and duplicates | Lost or replayed alerts |
| Synthetic test alert | One per severity route after every routing change and on a schedule | That route or receiver is broken |
| Delivery errors | Notification failure metrics and logs of the router alert on their own path | Silent drops |
| High availability | Alertmanager: send to every replica, not through a load balancer (prometheus.io/docs/alerting/latest/alertmanager, accessed 2026-11-28) | Alerts lost on failover |

## Authenticated delivery
| Hop | Control |
|---|---|
| Detection platform to router | TLS with verification; per-source credential by reference |
| Router to receiver | `http_config` with `authorization`, `basic_auth`, `oauth2`, or `tls_config` in Alertmanager; one per receiver |
| Webhook into ticketing or automation | Standard Webhooks headers `webhook-id`, `webhook-timestamp`, `webhook-signature`; HMAC-SHA256 or Ed25519; reject timestamps outside a stated tolerance; `webhook-id` as idempotency key (github.com/standard-webhooks/standard-webhooks, accessed 2026-11-28) |

## Procedure
1. **Inventory** rules with severity, owner, and runbook; receivers, rotas, channels, and current routes, from the repository and the orchestrator.
2. **Fill the matrix** and the acknowledgement targets from policy.
3. **Write the route tree**: most specific first, one owning team per alert, the unmatched fallback last.
4. **Set** dedup keys, grouping, storm control, and inhibitions; register inhibitions that touch security alerts.
5. **Define escalation** per paging route with thresholds and rotas.
6. **Add delivery checks**: heartbeat, sequence-gap detection, synthetic alerts, delivery-error alerts.
7. **Validate locally** with the router's own checker and record the matched receiver for every rule; for Alertmanager, `amtool check-config <FILE>` and, per rule's labels, `amtool config routes test --config.file=<FILE> --verify.receivers=<RECEIVER> severity=<S> team=<T>` (exit code 1 on mismatch; github.com/prometheus/alertmanager README, accessed 2026-11-28).
8. **Hand over** the diff with SHA-256, test output, a synthetic alert per route for after the change, and rollback (previous configuration file). Verify end-to-end route cases per severity with `detection-testing`.

## Output
| Rule or label set | Severity | Route | Receiver | Paging | Acknowledge target | Escalation | Dedup key | Verified by (test, date) |
|---|---|---|---|---|---|---|---|---|

## Quality checklist
- [ ] Every rule matches exactly one owning route; unmatched alerts page the fallback.
- [ ] No Critical or High route has quiet hours, mute intervals, or digest delivery.
- [ ] Routing never lowers severity, drops, or auto-closes a security alert.
- [ ] Heartbeat, sequence-gap, and synthetic-alert checks exist for every receiver path.
- [ ] Every hop is authenticated; no secret value appears in configuration or output.
- [ ] Inhibitions that can mute security alerts are in the suppression register.

## Pitfalls
- A maintenance mute on a shared route that also carries Critical security alerts.
- Grouping on too few labels, so a new host's alert joins an acknowledged group and nobody looks.
- Testing routes only by configuration checks, never by an alert reaching a phone.
