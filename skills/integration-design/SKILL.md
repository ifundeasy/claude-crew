---
name: integration-design
description: Design how systems exchange data and commands — integration style, delivery guarantees, idempotency, retries, failure handling, data ownership. Use when connecting services or third parties, replacing point-to-point calls, or diagnosing fragile ones.
---

# Integration design

## Styles
| Style | Use when | Avoid when |
|---|---|---|
| Synchronous request/response (REST, gRPC) | The caller needs the answer now to continue | Long-running work; the callee is less available than the caller needs |
| Asynchronous events (publish/subscribe) | Several consumers react to a fact; producers must stay decoupled | The producer needs a result |
| Asynchronous commands (queue) | Work to be done once by one consumer; load levelling | Immediate confirmation is required |
| Batch or file | Large volumes, low frequency, partner constraints | Freshness under minutes is needed |
| Change data capture / streaming | Replicating a store's changes to others | Consumers need business events, not table changes |
| Shared database | Avoid between owners: it couples schemas and teams | Always prefer one of the above |

## Reliability patterns
| Problem | Pattern |
|---|---|
| Writing to the database and publishing must both happen | Transactional outbox |
| Messages can be delivered more than once | Idempotent consumer with a deduplication key |
| A dependency is slow or failing | Timeout + bounded retry with exponential backoff and jitter + circuit breaker |
| Poison messages | Dead-letter queue with alerting, inspection, and a replay runbook |
| Multi-service business transaction | Saga (orchestrated or choreographed) with compensating actions |
| Order matters | Ordering key or partition per entity; consumers tolerate gaps |
| Consumers cannot keep up | Backpressure, rate limiting, queue depth alerting |

Treat "exactly once" as at-least-once delivery plus idempotent processing.

## Procedure
1. **Map interactions.** Every flow between systems: from, to, purpose, volume, latency need, criticality.
2. **Choose a style per interaction** with a one-line reason.
3. **Contract.** Define it through `api-contract-design`, including the event schema and versioning.
4. **Delivery semantics.** Guarantee, idempotency key, ordering key, and duplicate handling.
5. **Timeouts and retries.** A timeout budget across the whole call chain; retry only idempotent operations; bounded attempts.
6. **Failure handling.** Dead-letter, compensation, circuit breaking, fallbacks, and the operator runbook for each.
7. **Data ownership and consistency.** The owner of each entity; the accepted staleness window for each copy.
8. **Security.** Mutual authentication, least-privilege credentials per integration, encryption in transit, payload minimisation.
9. **Observability.** Correlation IDs end to end, tracing, lag and dead-letter metrics with alerts.

## Output
| From → To | Purpose | Style | Contract | Guarantee / idempotency | Timeout / retry | Failure handling | Owner |
|---|---|---|---|---|---|---|---|

Then a Mermaid flow of the integration landscape and the open questions with options and one Recommendation.

## Quality checklist
- [ ] Every interaction has a style with a reason.
- [ ] Every asynchronous consumer is idempotent.
- [ ] Timeout budgets fit end to end.
- [ ] Every dead-letter path has an alert and a replay runbook.
- [ ] Data ownership is unambiguous.

## Pitfalls
- Synchronous call chains that multiply latency and lower availability.
- Retrying non-idempotent operations.
- Events that carry table rows instead of business facts.
