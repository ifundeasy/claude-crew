---
name: llm-observability
description: Make LLM features observable without leaking content — traces of model, retrieval, tool, and agent steps, prompt versions, redacted capture, token cost and budgets, quality, and drift. Use when adding LLM features or investigating cost or quality.
---

# LLM observability

## Rules
- Use the project's telemetry stack; for new instrumentation prefer the OpenTelemetry GenAI semantic conventions. Verified 2026-11-28: they moved to github.com/open-telemetry/semantic-conventions-genai and their status is Development — names have changed between releases. Look up each name, record the convention version you emit, and keep the names in one module so a rename is one change.
- Content capture is off by default. The conventions make `gen_ai.input.messages`, `gen_ai.output.messages`, and `gen_ai.system_instructions` opt-in and warn that they are likely to contain sensitive and personal data. Turn capture on only with the data owner's approval, with redaction before export, sampling, restricted access, and a retention limit.
- Never record secrets. Redact with tested patterns (`sensitive-data-scan`) before the exporter, pseudonymise user identifiers, and keep unbounded values out of metric attributes (`observability-instrumentation`).
- Content-bearing traces get the shortest retention the data owner approves; metadata (model, tokens, latency, outcome) may be kept longer. Deletion requests also reach traces and any eval cases built from them (`data-retention`).
- Telemetry never blocks or fails the request, and never sends content to a backend the data class is not approved for.

## Per call
| Field | Example name (Development) | Notes |
|---|---|---|
| Operation | `gen_ai.operation.name` | Chat, embeddings, tool execution, agent invocation |
| Provider | `gen_ai.provider.name` | |
| Requested and responding model | `gen_ai.request.model`, `gen_ai.response.model` | A mismatch reveals alias resolution or a silent fallback |
| Tokens | `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens`, `gen_ai.usage.cache_read.input_tokens`, `gen_ai.usage.cache_write.input_tokens` | Input tokens include cached tokens; reasoning tokens bill as output where the provider says so |
| Finish reasons | `gen_ai.response.finish_reasons` | Truncation, tool use, refusal |
| Versions and route | Project-namespaced attributes: feature, prompt version, schema version, route | Bounded values only |
| Outcome | Validation result, retries, fallback used, guardrail and injection flags | Counted as metrics too |
| Latency | Span duration; time to first token for streamed responses | |
| Cost | Computed from tokens × a versioned price table in configuration, with the price date | Never hard-coded |
| Content | `gen_ai.input.messages`, `gen_ai.output.messages` | Opt-in only, redacted, sampled |

Name inference spans `{gen_ai.operation.name} {gen_ai.request.model}` as the conventions specify. Nest one span per model call, retrieval, tool execution, and agent step under the request span, and propagate trace context into tools and queues.

## Tokens, cost, and budgets
- Aggregate tokens and cost per feature, route, model, and user group (tenant or plan, a bounded set) per day; report cache-hit share and cost per successful outcome, not only per call.
- Alert the budget owner at fractions of the approved budget they choose (for example 50%, 80%, and 100%; guidance); at the cap, the code degrades as designed (smaller model, queue, or disable), never silently overspends.

## Quality signals
| Signal | Source | Read as |
|---|---|---|
| Schema-validation failures, retries, fallbacks | Code | Prompt or model regression |
| Refusals and "not in the sources" answers | Finish reasons; output fields | Over-refusal or retrieval gaps |
| Injection flags, blocked tool calls, output-filter hits | Guardrails | Attack attempts or false positives (`llm-security`) |
| Citation validity rate | Citation check | Grounding regression |
| User feedback: ratings, edits, retries, escalations to a human | Product events | Perceived quality |
| Sampled online judge scores | Calibrated judge on a sample, within an approved budget | Quality trend (`llm-evaluation`) |

## Drift
| Drift | Detect by | Response |
|---|---|---|
| Input | Length, language, and topic distribution against the release baseline | Add cases to the eval set |
| Output | Length, refusal, format-failure, and fallback rates | Investigate; rerun the eval set |
| Quality | Judge sample scores and feedback trend | Rerun the eval set; compare with baseline |
| Provider | Same pinned ID, changed metrics — serving infrastructure can change around fixed weights (platform.claude.com/docs/en/about-claude/models/model-ids-and-versions, accessed 2026-11-28) | Scheduled eval reruns within budget; report to the owner |

## Procedure
1. **Questions.** What on-call, the feature owner, and the budget owner must answer: is it working, how fast, how much, how good, and for whom it fails.
2. **Read** the telemetry setup, the convention version in use, the data class, and the approved backends and retention.
3. **Instrument** spans and metrics per call, retrieval, tool, and step with the fields above; content capture off.
4. **Redact and test** with an in-memory exporter: required fields present, no secrets or raw content, context propagated.
5. **Budgets and alerts** with the budget owner; dashboards for cost, latency, and quality signals proposed to their owners.
6. **Drift baseline** from the release eval run; schedule reruns within the approved budget.

## Output
| Signal | Name | Type | Unit | Attributes | Content | Retention | Purpose |
|---|---|---|---|---|---|---|---|

## Quality checklist
- [ ] Every model call, retrieval, and tool execution has a span with model, versions, tokens, latency, and outcome.
- [ ] Content capture is off by default, or approved with redaction, sampling, restricted access, and a retention limit.
- [ ] No secrets, raw personal data, or unbounded values in metric attributes, verified by a test.
- [ ] Token and cost tracking per feature and user group, with budget alerts owned by the budget owner.
- [ ] Quality signals and drift checks have a baseline and an owner.
- [ ] Every convention name was checked live, and the version emitted is recorded.

## Pitfalls
- Logging full prompts and outputs by default, turning the trace store into the largest personal-data store in the system.
- Tracking cost only in the provider's monthly invoice, so a runaway loop shows up weeks later.
- Treating a pinned model ID as frozen behaviour and dropping scheduled eval reruns.
