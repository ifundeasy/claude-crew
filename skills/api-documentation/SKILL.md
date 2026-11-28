---
name: api-documentation
description: Write API reference and guides from the contract — spec-checked reference, drift report, error catalogue, and tested examples. Use when documenting a new or changed API, event, or SDK, when docs and behaviour disagree, or before publishing an API.
---

# API documentation

## Rules
- The contract is the source of truth. Reference is generated from the specification or checked against it on every change; never hand-maintain a copy that can drift.
- When docs, contract, and observed behaviour disagree, report the difference to the contract owner; do not choose one silently. Contract design and changes follow `api-contract-design`.
- Every example is runnable and was run: request and actual response captured from a non-production environment, trimmed, with secrets and personal data removed.
- Credentials in examples are placeholders (`$API_TOKEN`); hosts are the documented sandbox or a reserved example domain (`example.com`). Never real tokens, customer data, or internal hostnames.
- Every error the API can return is documented with status, machine-readable code, meaning, cause, fix, and whether to retry.
- Reference describes; guides instruct. Keep them on separate pages (`documentation-structure`).

## Contents
| Part | Type | Contains |
|---|---|---|
| Overview | Explanation | What the API is for; core concepts and resources; base URL per environment; versioning policy |
| Getting started | Tutorial | Obtain credentials, make the first authenticated call, read the response — the shortest working path |
| Authentication | Reference and how-to | Schemes, scopes per operation, token lifetime and refresh, authentication errors |
| Operations | Reference | Per operation (path and method, message, or RPC): summary, scope, parameters, request schema, responses per status, errors, limits, idempotency, example request and response |
| Conventions | Reference | Pagination, filtering, sorting, date and money formats, idempotency keys, concurrency control, rate limits and their headers |
| Errors | Reference | Error envelope (for example RFC 9457 problem details) and the error catalogue |
| Guides | How-to | Tasks combining several operations: "Refund a payment" |
| Changes and deprecations | Reference | Changes per version from `release-notes`; each deprecated item with its removal date and replacement |
| SDKs | Reference | Install, version compatibility, the same examples in each supported language |

## Error catalogue
| Status | Code | Meaning | Common cause | Fix | Retry |
|---|---|---|---|---|---|
| 409 | `idempotency_key_reused` | The key was already used with a different request body | Client reused a key for a new request | Generate a new key per distinct request | No |
| 429 | `rate_limited` | Request rate above the limit | Burst above the documented limit | Wait for the time in `Retry-After`, then retry | Yes, after the stated delay |

## Procedure
1. **Get the contract** at the version being documented, and the existing docs. Document against the specification version the file declares; as of 2026-11-28 the latest published OpenAPI version is 3.2.1 (spec.openapis.org/oas, accessed 2026-11-28).
2. **Drift check.** Compare operations, parameters, schemas, and error codes in the contract with the docs: missing, extra, different. Request the generator or validator run from the orchestrator where the project has one.
3. **Improve the contract first.** Descriptions, examples, and error responses belong in the specification where its format supports them, so generated reference carries them. Propose the text to the contract owner as a diff.
4. **Write the non-generated parts:** overview, getting started, authentication, conventions, guides, error catalogue.
5. **Examples.** At least the success case and the main error per operation, as `curl` and in each supported SDK. Ask the orchestrator to run every example against the sandbox and return requests and responses; check each response against the schema.
6. **Deprecations and versions.** Every deprecated item shows its removal date or version and its replacement; link the changelog.
7. **Edit** with `technical-editing`; request link and anchor check output.

## Output
1. Reference (generated, plus contract additions as a diff) and guide pages.
2. Drift report: item | in contract | in docs | difference | action | owner.
3. Example run log: example | environment | run date | result.
4. Contract defects for the contract owner, with options and one Recommendation.

## Quality checklist
- [ ] Reference is generated from or checked against the stated contract version; every drift item has an action and an owner.
- [ ] Every operation documents scope, parameters, responses, errors, limits, and an example.
- [ ] Every example ran against a non-production environment and its run date is recorded.
- [ ] Every error code has meaning, cause, fix, and retry guidance.
- [ ] No real credentials, customer data, or internal hostnames.
- [ ] Every deprecated item has a removal date and a replacement.

## Pitfalls
- Hand-written reference that drifts from the contract within one release.
- Examples for the happy path only, so integrators meet the errors in production.
- Documenting observed behaviour that contradicts the contract without telling the contract owner.
