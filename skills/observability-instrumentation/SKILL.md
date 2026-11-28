---
name: observability-instrumentation
description: Instrument code for production insight — structured logs, RED and USE metrics, distributed traces, correlation IDs, OpenTelemetry conventions. Use when adding or changing a service, endpoint, job, consumer, or external call, or after a blind spot.
---

# Observability instrumentation

## Rules
- Model calls with token and cost tracking: `llm-observability`.
- Instrument to answer questions: is it working, how fast, for whom does it fail, and why. Every signal has a purpose.
- Use the project's existing telemetry library and naming first. For new instrumentation prefer the OpenTelemetry API and its semantic conventions over custom names.
- OpenTelemetry status, verified 2026-11-28 (https://opentelemetry.io/docs/specs/status/): tracing API, SDK, and protocol stable; metrics API and protocol stable, SDK mixed; logs bridge API, SDK, and protocol stable; baggage stable; profiles in development. Semantic conventions are at 1.45.0, with HTTP and database span conventions stable (https://opentelemetry.io/docs/specs/semconv/). SDK maturity differs by language — check https://opentelemetry.io/status/ before relying on a signal.
- Never record secrets, credentials, tokens, session IDs, full request or response bodies, or personal data beyond what the purpose requires.
- Unbounded values (user ID, request ID, raw URL, query text, error message) go in logs and span attributes, never in metric attributes.
- Telemetry must not break or slow the request: export is asynchronous and bounded, and instrumentation errors are counted, not thrown.

## Signals
| Signal | Use for | Rules |
|---|---|---|
| Logs | Discrete events with context: errors, state changes, decisions, security events | Structured key-value or JSON; stable event names; one event per record; trace and span IDs attached |
| Metrics | Aggregates over time for dashboards, alerts, and SLOs | Bounded attributes; durations as histograms in seconds (`s`); units per UCUM; counters for counts |
| Traces | One request's path across components; latency breakdown; error location | A span per inbound request, outbound call, publish, consume, and significant internal step |

## Log levels
| Level | Meaning | Example |
|---|---|---|
| ERROR | The operation failed and needs attention | Payment capture failed after retries |
| WARN | Unexpected but handled; matters if it repeats | Retrying after a timeout |
| INFO | Significant business or lifecycle event | Order placed; service started with configuration version |
| DEBUG | Diagnostic detail, off in production by default | Cache miss for a key pattern |

Log an error once, at the boundary that handles it, with its cause chain; do not log and rethrow at every layer.

## Metrics: RED and USE
| Method | Applies to | Metrics |
|---|---|---|
| RED | Endpoints, consumers, jobs, outbound calls | Rate (requests per second), Errors (failures per second or ratio), Duration (histogram) |
| USE | Connection pools, queues, worker threads, CPU, memory, disks | Utilisation, Saturation (queue length, wait time), Errors |

Use semantic-convention names where they exist; for example, the HTTP server duration metric is `http.server.request.duration` (histogram, unit `s`, stable). Look up each name in the conventions rather than recalling it.

## Traces and context propagation
- Propagate W3C Trace Context (`traceparent`, `tracestate`; W3C Recommendation, 2021-11-23) on every outbound HTTP call and in message headers; extract it on every inbound request and message.
- Name spans by operation with low cardinality: `GET /orders/{id}` from the route template, not the raw path.
- On failure, set the span status to error, record the exception, and set `error.type`. Set the required semantic attributes — for HTTP server spans `http.request.method`, `url.path`, `url.scheme`, plus `http.route` and `http.response.status_code` when known.
- Carry context into async work (jobs, consumers, thread pools); continue the producer's trace or link to it.
- Sampling is a platform decision (head or tail); do not drop error traces with local logic.

## Correlation IDs
- Use the trace ID as the correlation ID where tracing exists; otherwise accept a request ID from a trusted edge or generate one at entry.
- Attach it to every log record through context, not by manual passing; return it in error responses; forward it in published messages.
- Validate inbound IDs for format and length; they are untrusted input.

## Cardinality
- Each metric's series count is the product of its attributes' distinct values. Keep every metric attribute to a known, bounded set (method, route template, status class, outcome).
- Ask the platform owner for the series limit; do not assume one.

## Procedure
1. List the questions an on-call engineer must answer about this change.
2. Read the existing logger, meter, and tracer setup and the naming in force.
3. Add spans, RED or USE metrics, and log events at the boundaries; propagate context across every hop.
4. Check every new field against the never-record list and the cardinality rule.
5. Test with an in-memory exporter or log capture: key spans, attributes, and metrics exist, context propagates, and sensitive fields are absent.
6. Document new signals and propose SLIs (`slo-definition`), alerts (`alerting-design`), or dashboard panels to their owners through the orchestrator.

## Output
| Signal | Name | Type or level | Unit | Attributes | Purpose |
|---|---|---|---|---|---|

## Quality checklist
- [ ] Every new entry point and outbound call has a span, RED metrics, and error logging.
- [ ] Trace context propagates across HTTP, messaging, and async boundaries.
- [ ] Logs are structured and carry trace or correlation IDs.
- [ ] No metric attribute is unbounded.
- [ ] Nothing sensitive is logged, traced, or used as a metric attribute, verified by a test.
- [ ] Names follow the project's conventions or the OpenTelemetry semantic conventions, checked live.

## Pitfalls
- Logging the same error at every layer, multiplying noise and cost.
- Raw paths or user IDs as metric attributes, exploding cardinality.
- Instrumenting only the happy path, so failures are invisible.
