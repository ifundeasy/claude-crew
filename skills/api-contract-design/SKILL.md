---
name: api-contract-design
description: Design or change an API or event contract contract-first (REST, gRPC, GraphQL, async events) with errors, pagination, versioning, and a breaking-change check. Use when adding or changing an endpoint, message, or schema others depend on.
---

# API contract design

## Rules
- Contract first: the specification is written and reviewed before implementation.
- Backward compatible by default. A breaking change needs a new version or an agreed deprecation window.
- Consistency with the existing API's conventions beats preference. Read the existing specification first.
- Reaching parity with a reference product (`reverse-engineering`): our API and schema stay original. Mirror capabilities, not shapes: no copied paths, resource or field names, error codes, payload structure, or schema layout. Mapping from the reference's data to ours lives inside the import feature (`migration-planning`).
- A compatibility layer that answers in the reference's interface is built only when a live integration depends on it, recorded with `decision-record` (the integration, its evidence, the interface names from counsel's approved list in `clean-room-protocol`, and a removal condition), and kept as an adapter at the edge, never as our core contract.

## Procedure
1. **Consumers and use cases.** Who calls it, for what, how often; latency and volume expectations.
2. **Model.** REST: resources as nouns with standard methods. Events: past-tense facts (`order.paid`) with an owner domain.
3. **Schemas.** Types, required vs optional, formats:
   - Timestamps in ISO 8601 UTC.
   - Money as an integer of minor units or a decimal string, always with an ISO 4217 currency code; never floating point.
   - IDs as opaque strings.
   - Enumerations documented as extensible; consumers must tolerate unknown values.
4. **Errors.** One error envelope across the API (for example RFC 9457 problem details), stable machine-readable codes, correct status codes, no internal details.
5. **Collections.** Pagination from the start (cursor-based for large or changing sets), filters, sort, and a maximum page size.
6. **Idempotency and concurrency.** Idempotency keys for non-idempotent creates and payments; ETag with If-Match or a version field for updates. Event consumers must tolerate duplicates and out-of-order delivery.
7. **Security.** Authentication method; authorisation per operation and resource; scopes; rate limits; size and length limits; sensitive fields marked and minimised.
8. **Versioning and evolution.** State the strategy (path, header, or schema evolution) and keep changes additive within a version.
9. **Breaking-change check** against the current specification with [breaking-changes.md](breaking-changes.md).
10. **Deprecation plan** for any break: announcement, dual-run period, usage telemetry on the old version, removal date, consumer sign-off.
11. **Examples** for success and the main error cases.
12. **Write the specification** and validate it with the project's linter if one exists (read-only run).

## Output
1. The specification change (file diff).
2. Change summary:

   | Operation / message | Change | Backward compatible? | Consumer impact |
   |---|---|---|---|

3. Open questions with options and one Recommendation.

## Quality checklist
- [ ] Existing conventions followed; deviations justified.
- [ ] Every operation has authorisation, errors, and limits defined.
- [ ] Collections are paginated; money and time formats are safe.
- [ ] The breaking-change check is recorded.
- [ ] Examples exist for success and main errors.
- [ ] Parity work: the contract mirrors capabilities, not the reference's shapes; any compatibility layer has a decision record and a removal condition.

## Pitfalls
- Exposing the database structure as the API.
- A boolean that later needs a third state.
- Adding pagination after release — that is a breaking change.
- Copying a reference product's API shape "so users feel at home", which imports its design debt and its derivation risk.
