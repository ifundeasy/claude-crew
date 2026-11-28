---
name: model-selection
description: Choose, route, and upgrade LLMs on evidence — smaller-model and no-model options, verified criteria, cost per request, tested fallbacks, exact version pinning. Use when picking a model or provider, estimating spend, or after a release or retirement.
---

# Model selection

## Rules
- Model IDs, context and output limits, prices, rate limits, feature support, data terms, and retirement dates come from the provider's live documentation with URL and access date; never from recall or a third-party leaderboard.
- Decide on the feature's evaluation set (`llm-evaluation`), measured in a time-boxed `technical-spike`; public benchmarks only shortlist.
- Only providers whose data terms — retention, training use, processing region, zero-retention options, sub-processors — the security and privacy owners approved for the data class, through the orchestrator. Contract terms go to legal (`contract-review`); new SDKs or hosted services go through `dependency-evaluation`.
- Production pins exact model versions: an ID the provider documents as a fixed snapshot. Aliases that move to new releases are acceptable only in interactive tools and prototypes.
- A pinned ID can still change behaviour around fixed weights, and it will be retired: monitor drift (`llm-observability`), track retirement dates, and plan upgrades before them.
- An upgrade is a deliberate change: new ID behind a configuration switch, full eval set and gate, shadow or canary by the orchestrator, rollback by switching the ID back.
- Spend stays within the approved budget for tokens, requests, and money, per feature and per day, enforced in code.

## Version pinning by provider
Verified 2026-11-28; recheck before relying on it.

| Provider | What is pinned | Source |
|---|---|---|
| Anthropic | Every model ID is a pinned snapshot, including dateless IDs from the 4.6 generation on; older aliases such as `claude-haiku-4-5` point to the latest dated snapshot. Serving infrastructure can still change observable behaviour. | platform.claude.com/docs/en/about-claude/models/model-ids-and-versions |
| Google Gemini | "Most production apps should use a specific stable model"; `-latest` aliases move to new releases after notice; experimental models are typically not for production. | aistudio.google.com/docs/models |
| OpenAI | "The best way to ensure consistent prompting behavior and model output is to use pinned model versions", together with evals. | developers.openai.com/api/reference/overview |

## Criteria
| Criterion | What to check | Evidence |
|---|---|---|
| Quality | Scores per case class, adversarial and refusal cases included | Eval report |
| Latency | Time to first token and p95 total at expected concurrency and input size | Spike measurements |
| Cost | Per request and per month (below), low, expected, high | Cost model |
| Context and output | Largest realistic input (instructions, history, retrieval, tool results) and output, reasoning included, against the limits; quality on long inputs | Provider documentation; eval |
| Tool use and structured output | Strict schema or tool mode, keywords enforced, parallel tool calls | Provider documentation; eval |
| Effort or reasoning | Levels offered, default, effect on tokens and latency | Provider documentation; sweep |
| Data terms | Approval for the data class; region; retention | Approval reference |
| Availability | Regions, rate limits and quotas, SLA, batch interface, retirement date | Provider documentation; contract |
| Modalities and languages | Inputs and languages the feature needs | Eval |

Include a smaller, cheaper model and "no model" (rules, search, or a classic classifier) as candidates when they could meet the criteria.

## Cost per request
cost = uncached input tokens × input price + cache-write tokens × write price + cache-read tokens × read price + output tokens (reasoning included) × output price + tool, search, and embedding charges + retry and fallback share

Monthly cost = requests per month × mean cost per request; carry scenarios, egress, observability, and eval runs into `solution-cost-model`. Count reasoning as output: OpenAI bills reasoning tokens as output tokens (developers.openai.com/api/docs/guides/reasoning), and Anthropic counts thinking toward `max_tokens` (platform.claude.com/docs/en/build-with-claude/effort); both accessed 2026-11-28. Cache and batch prices differ by model; look them up live.

## Effort and reasoning
- Choose the lowest level that passes the gate, by a sweep on the eval set; never carry a level over from another model.
- Set it explicitly. Hold it constant within a cached conversation where changing it invalidates the prompt cache (Anthropic documents this for top-level `effort`, same page).

## Routing and fallbacks
| Pattern | Use when | Rule |
|---|---|---|
| Single model | One task class | Simplest; start here |
| Route by task class | Classes differ in difficulty or cost | Route by a deterministic rule (task type, input size) or a classifier evaluated as its own task; each route has its own pinned model and gate |
| Cascade | Most requests are easy | Cheap model first; escalate on failed validation or low confidence defined in code; track the escalation rate |
| Fallback | Availability matters | Pinned fallback that passed the same gate, from an approved provider; timeouts and a circuit breaker; log which model answered |

Never fall back silently to an unevaluated model or an unapproved provider.

## Procedure
1. **Requirements.** Task classes, quality bar, latency target, volume, data class, budget, and constraints.
2. **Shortlist** 2–4 candidates from live documentation, including a smaller model and "no model".
3. **Spike.** Run the eval set on each candidate at two or three effort levels within the approved budget.
4. **Cost model** per request and per month, with prices, sources, and dates.
5. **Decide** with the weighted criteria table and one Recommendation; record significant choices in a `decision-record`.
6. **Implement** pinned IDs in configuration, settings, routing, fallback, timeouts, and budget caps in code.
7. **Plan the lifecycle:** retirement dates, drift monitoring, and the upgrade path.

## Output
| Criterion (weight) | Candidate A (ID, effort) | Candidate B | Candidate C |
|---|---|---|---|

Then: recommendation with pinned ID and settings, cost per request and per month, routing and fallback, provider approval reference, retirement date, and sources with dates.

## Quality checklist
- [ ] Every model fact has a live source and an access date.
- [ ] Candidates were compared on the feature's eval set, including adversarial cases.
- [ ] Production configuration uses exact pinned IDs; aliases appear only in interactive tools.
- [ ] Every routed or fallback model passed the gate and belongs to an approved provider.
- [ ] Cost per request counts cached, uncached, reasoning, tool, and retry tokens.
- [ ] Effort is explicit and chosen by a sweep.
- [ ] Retirement dates and the upgrade path are recorded.

## Pitfalls
- Picking the model with the best public benchmark score and skipping the feature's own evals.
- An alias in production configuration that moves to a new model with no eval run.
- A fallback to another provider that was never evaluated or approved for the data class.
