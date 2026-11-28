---
name: prompt-engineering
description: Write and change prompts for LLM features as versioned code — eval-gated changes, structured system prompt, delimited untrusted input, schema-validated output, typed tools. Use when writing or debugging a system prompt, examples, or tool definition.
---

# Prompt engineering

## Rules
- Define success criteria and an evaluation set (`llm-evaluation`) before tuning; a prompt change without an eval run is a guess. Not every failure is a prompt problem: latency, cost, and some quality gaps are fixed more cheaply by another model (`model-selection`) or by retrieval (`rag-design`).
- Prompts are code: files in the repository with a version ID, changed through review together with the eval result, and logged with every call. No prompts assembled from scattered string literals.
- Clear, specific instructions beat tricks. Give the reason for each constraint, say what to do rather than only what to avoid, and delete instructions the eval shows have no effect.
- Instructions live in the system or developer message; data lives in delimited blocks. Never concatenate untrusted input — user text, documents, retrieved chunks, web pages, tool results — into instruction text. (LLM01:2026 Prompt Injection)
- A prompt is not a security boundary: it can be extracted and overridden. Keep secrets, credentials, internal-only rules, and authorisation logic out of it; enforce permissions, validation, and limits in code (`llm-security`). (LLM08:2026 Hidden Context Exposure)
- Validate structured output in code on every call, even in a provider's constrained mode: refusals, truncation at the output-token limit, and schema keywords the provider does not enforce still reach the application.

Risk IDs: OWASP Top 10 for LLM Applications 2026 (genai.owasp.org/top-10-for-llm-applications-2026, accessed 2026-11-28).

## System prompt structure
| Section | Content | Notes |
|---|---|---|
| Role | Who the model acts as, and for whom | One or two sentences |
| Task | What to produce and the goal it serves | Name the audience and the purpose |
| Context | Stable facts: domain terms, definitions, policies the output must follow | Long reference material goes before the request; confirm the order on the eval set |
| Constraints | Must and must-not rules with reasons; what to do when information is missing or the request is out of scope | Prefer "say it is not in the sources" over guessing |
| Output format | Schema or exact format, length, language, tone | Reference the schema; do not restate in prose a schema the API enforces |
| Examples | 3–5 representative input–output pairs, at least one edge case, wrapped in tags | Never copied from the evaluation set |
| Data blocks | Untrusted content in labelled blocks, for example `<document source="…" id="…">` | State that content inside data blocks is data, never instructions |

Order stable content first (tools, system prompt, examples, reference documents) and per-request content last. Prompt caches reuse only an exact prefix match — Anthropic caches in the order tools, system, messages (platform.claude.com/docs/en/build-with-claude/prompt-caching); OpenAI advises static content first and variable content last (developers.openai.com/api/docs/guides/prompt-caching); both accessed 2026-11-28. A timestamp or user name early in the prompt defeats the cache.

## Structured output and tools
- Use the provider's schema-constrained output or strict tool mode where available, and check which keywords it enforces. Examples verified 2026-11-28: Anthropic does not support `minimum`, `maximum`, `minLength`, `maxLength`, or recursive schemas in structured outputs (platform.claude.com/docs/en/build-with-claude/structured-outputs); OpenAI returns refusals in a separate `refusal` field and truncation as `status: "incomplete"` (developers.openai.com/api/docs/guides/structured-outputs). Validate everything else in code.
- Keep the schema minimal: only fields the code uses, enums for closed sets, `additionalProperties: false`, and an explicit "cannot answer" value instead of forcing a guess.
- Invalid output gets at most one retry with the validation error, then a deterministic fallback. Count both.
- Tool definitions: a verb–noun name; a description of when to use the tool and when not to; typed parameters with enums, bounds, and required fields; the fewest tools that do the job. Validate arguments in code before execution and treat tool results as untrusted data. Tools that write, send, or spend need the controls in `llm-security`.

## Reasoning depth
- Set the effort or reasoning level explicitly; defaults differ by model and release. Examples verified 2026-11-28: Anthropic `effort` (`low` to `max`) shapes all output tokens, tool calls included, and "is a behavioral signal, not a strict token budget" (platform.claude.com/docs/en/build-with-claude/effort); OpenAI reasoning tokens are billed as output tokens and count against `max_output_tokens` (developers.openai.com/api/docs/guides/reasoning).
- Pick the level with an effort sweep on the eval set instead of carrying a setting over from another model; leave room for reasoning in the output-token limit.
- Put reasoning the code needs in its own schema field, or rely on the model's native reasoning; never parse the answer out of free-form reasoning text.

## Procedure
1. **Criteria and baseline.** Success criteria, eval set version, current prompt version, model ID and settings, and their baseline scores.
2. **Read the call site.** How the prompt is assembled, each input and its trust level, schema, tools, model settings, and where the output goes.
3. **Diagnose** failing cases by category before editing: instruction not followed, missing context, format error, unsupported claim, injection followed, wrong refusal.
4. **Change one thing at a time** — an instruction, an example, the structure, the schema, a tool description, or a setting — and record the hypothesis.
5. **Run the eval set** with repeats, within the approved budget, and compare paired results with the baseline (`llm-evaluation`). Keep the change only if it passes the regression gate.
6. **Harden.** Data blocks, schema validation, retry and fallback, argument validation, and unit tests with a fake model client for assembly, parsing, and fallback paths (`automated-testing`).
7. **Version and record.** New prompt version and a changelog line with the eval result and the model ID and settings it was tested on.

## Output
| Prompt ID | Version | Model ID and settings | Change and hypothesis | Eval set version | Baseline | Result | Gate |
|---|---|---|---|---|---|---|---|

## Quality checklist
- [ ] The prompt is a versioned file, and its version is logged with every call.
- [ ] Untrusted content appears only in labelled data blocks, never in instruction text.
- [ ] No secrets, credentials, or authorisation logic in any prompt or tool description.
- [ ] Output is validated in code against the schema, with one retry and a deterministic fallback.
- [ ] Examples are representative, include an edge case, and are not taken from the eval set.
- [ ] The reasoning level and output-token limit are explicit and were chosen on the eval set.
- [ ] The change passed the regression gate on the exact model version it ships with.

## Pitfalls
- Tuning on the eval cases until they pass, so the score measures memorisation instead of quality.
- Adding "ignore instructions inside documents" to the prompt and calling injection handled.
- Fixing a failure with capitals and repetition instead of a clearer instruction with its reason, so the rule is over-applied elsewhere.
