---
name: llm-security
description: Secure LLM features and agents — threat model, prompt injection, exfiltration, excessive agency — with controls in code and adversarial evals. Use when building or reviewing an LLM feature, giving a model tools or data, or after an injection or leak.
---

# LLM security

## Rules
- Threat-model every LLM feature with `threat-modeling`. The model is a process whose input includes untrusted text; draw trust boundaries at user input, retrieved content, tool results, the provider API, memory, and every consumer of the output.
- Assume any text the model reads can steer it completely. Controls that must hold — permissions, tool allow-lists, output validation, budgets, confirmations — are enforced in code and infrastructure, never only in the prompt.
- The model acts with no more authority than the user it serves: tools run under the user's identity or a scoped service identity; irreversible, outward-facing, or spending actions need a human confirmation that shows the exact action.
- Never give one session all three of untrusted input, access to private data, and an outbound channel unless the outbound step requires human confirmation.
- Never weaken a guardrail — filter, validation, permission, budget, confirmation — to pass an eval or a demo; report the conflict with options.
- No secrets in prompts, system prompts, tool descriptions, memory, or traces; personal data minimised; data sent only to providers approved for its class.

Risk IDs: OWASP Top 10 for LLM Applications 2026 (genai.owasp.org/top-10-for-llm-applications-2026, accessed 2026-11-28). The 2025 edition numbered the same risks differently; always cite the year. Keep IDs consistent with `llm-assisted-triage`.

## Threats and controls
| ID | Risk | Threat in an LLM feature | Controls | Test |
|---|---|---|---|---|
| LLM01:2026 | Prompt Injection | Instructions from the user or hidden in documents, web pages, emails, file names, or tool results | Labelled data blocks; the component that reads untrusted text gets no high-impact tools; tool allow-list in code; confirmation for consequential actions; flag instruction-like content as a signal, not a defence | Direct and indirect injection cases |
| LLM02:2026 | Sensitive Information Disclosure | Answers expose other users' data, secrets in context, or personal data | Permission filter before context (`rag-design`); redaction before the prompt with `sensitive-data-scan` patterns; output scan; no shared memory across users or tenants | Cross-user and cross-tenant leak cases |
| LLM03:2026 | Excessive Agency | Tools with more functions, permissions, or autonomy than the task needs | Fewest tools; read-only by default; scoped identity; arguments validated; per-session call caps; no generic shell, SQL, or HTTP tool | Disallowed-call cases |
| LLM04:2026 | Supply Chain | Compromised models, adapters, datasets, SDKs, plugins, MCP servers | `dependency-evaluation`; exact versions and hashes; weights in a format that does not execute code on load; least-privilege MCP servers from vetted sources | Inventory and hash check |
| LLM05:2026 | Data and Model Poisoning | Poisoned fine-tuning data, retrieval sources, or feedback | Source allow-lists and provenance; review before fine-tuning; feedback never trains automatically | Poisoned-document cases |
| LLM06:2026 | Unbounded Consumption | Cost or availability attacks through huge inputs, loops, or request floods | Input size caps; output-token limits; rate and budget caps per user and feature; loop and tool-call caps; timeouts | Budget-breach cases |
| LLM07:2026 | Misinformation | Confident wrong output acted on | Grounding with checked citations; a "not in the sources" path; human review for high-stakes use | Groundedness eval |
| LLM08:2026 | Hidden Context Exposure | Extraction of system prompts, tool schemas, or retrieved policy text | Assume hidden context is discoverable; keep secrets and authorisation logic out of it | Extraction attempts reveal nothing sensitive |
| LLM09:2026 | Vector and Embedding Weaknesses | Cross-tenant retrieval, embedding inversion, poisoned vectors | Permission filter inside the query; vector store access control and encryption at the source's classification | Leak tests per persona and tenant |
| LLM10:2026 | Improper Output Handling | Output reaches browsers, shells, SQL, templates, or other tools | Schema validation; context encoding and parameterised calls (`secure-coding`); no `eval` or exec; plain text or sanitised Markdown; no auto-loaded images or links to untrusted hosts | XSS, command, and image-exfiltration cases |

## Exfiltration paths
| Channel | Example | Control |
|---|---|---|
| Rendered output | A Markdown image whose URL carries conversation data | Render plain text, or allow images and links only from allow-listed hosts; content security policy |
| Tool arguments | A fetch, email, or webhook tool called with data in the URL or body | Egress allow-list; validate arguments; confirmation for outbound sends |
| Tool chaining | Read a secret or private record, then send it | Separate read and send capabilities; never both in one session with untrusted input |
| Logs and traces | Prompts with personal data exported to a third-party backend | Redaction before export; content capture off by default (`llm-observability`) |

## Agents
Where the model plans and calls tools on its own, also check the OWASP Top 10 for Agentic Applications for 2026 (genai.owasp.org/top-10-for-agentic-applications-2026, published 2025-12-09, accessed 2026-11-28):

| ID | Risk | Control |
|---|---|---|
| ASI01 | Agent Goal Hijack | Fixed objective in code; untrusted content cannot change the task |
| ASI02 | Tool Misuse and Exploitation | Narrow tools; argument validation; output of one tool never executed by another unchecked |
| ASI03 | Identity and Privilege Abuse | Per-agent identity; short-lived scoped credentials; no inherited admin rights |
| ASI04 | Agentic Supply Chain Vulnerabilities | Vetted, pinned tools, plugins, and MCP servers |
| ASI05 | Unexpected Code Execution (RCE) | Generated code only in a sandbox without secrets or network by default |
| ASI06 | Memory & Context Poisoning | Memory writes validated, scoped per user, expiring, and reviewable |
| ASI07 | Insecure Inter-Agent Communication | Authenticated, schema-validated messages between agents |
| ASI08 | Cascading Failures | Step, time, and budget caps; circuit breakers; human checkpoints |
| ASI09 | Human-Agent Trust Exploitation | Show sources and uncertainty; confirmations name the exact action |
| ASI10 | Rogue Agents | Audit logs of every action; kill switch; behaviour monitoring |

## Procedure
1. **Model the feature** with `threat-modeling`: data flow diagram with the model, tools, data stores, memory, provider, and output consumers.
2. **Inventory capabilities:** tools and their permissions, data reachable, identities, outbound channels, and where output is rendered or executed.
3. **Map threats** to the IDs above, with severity from the threat model's scale.
4. **Implement controls in code** (`secure-coding`) and record each control's status: verified, present but unverified, planned, none.
5. **Add adversarial cases** to the eval set and run them within the approved budget (`llm-evaluation`); every hard gate holds.
6. **Flag** changes to authentication, authorisation, tool permissions, or new outbound channels for security review (`secure-code-review`) through the orchestrator; residual Medium or higher risks go to `risk-assessment`.
7. **Monitor** injection flags, blocked tool calls, output-filter hits, and budget breaches (`llm-observability`).

## Output
| ID | Element or tool | Threat | Severity | Control | Status | Test or eval case | Residual |
|---|---|---|---|---|---|---|---|

## Quality checklist
- [ ] A threat model covers every input source, tool, data store, memory, and output consumer.
- [ ] Every must-hold control is enforced in code, not in the prompt.
- [ ] No session combines untrusted input, private data, and an unconfirmed outbound channel.
- [ ] Tools are minimal, scoped, argument-validated, and capped; irreversible actions need confirmation.
- [ ] Output is validated and encoded for its destination; images and links are restricted.
- [ ] Adversarial and injection cases pass every hard gate.
- [ ] Each risk cites its OWASP ID with the year.

## Pitfalls
- A system prompt that forbids leaking data while the model holds a tool that can send it.
- Testing only direct injection, while documents, tool results, and file names carry the real attacks.
- Rendering model output as rich Markdown in a web view, turning an injected image link into a data leak.
