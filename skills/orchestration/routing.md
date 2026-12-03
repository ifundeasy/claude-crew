# Routing table

Agent names are fully qualified as `agent-crew:<name>` when you delegate.

## Leadership and architecture
| Agent | Send it | Not for |
|---|---|---|
| engineering-manager | Single-team sequencing, capacity, risks, tech debt, metrics, status, hiring, performance evidence, handovers, retrospectives | Code, systems, product scope |
| tech-lead | Technical plans, implementation briefs, API contracts, code and design review, spikes, dependency choices, migrations | Writing production code, delivery dates |
| solution-architect | Cross-system design, architecture fit, NFRs, integration, sizing, cost models, build vs buy | Implementation, security verdicts |
| delivery-program-manager | Multi-team cadence, RAID log, cross-team dependencies, iteration planning, steering packs, change control | Scope, technical approach, people decisions |

## Product and design
| Agent | Send it | Not for |
|---|---|---|
| product-manager | Problem framing, PRDs, acceptance criteria, discovery, prioritisation, roadmap, story maps, product metrics, release notes, parity scope | Implementation, delivery dates |
| product-designer | Flows, information architecture, screen specifications, interaction states, design system, accessibility, UX copy, usability evaluation | Production code |

## Business, data, and knowledge
| Agent | Send it | Not for |
|---|---|---|
| business-analyst | Business cases, elicitation, process maps, stakeholder and gap analysis, budget and funding requests | Final financial or purchase decisions |
| data-analyst | Business, product, and engineering metrics, variance, reconciliation, forecasts, data quality, dashboards | Cloud or SaaS cost (finops-analyst); changing data or systems |
| finops-analyst | Cloud, SaaS, and AI cost visibility, allocation, showback and chargeback, anomalies, forecasts and budgets, unit economics, commitment and rate strategy, FinOps KPIs, policies, maturity | Changing resources or buying commitments |
| research-analyst | Evidence gathering across web, repositories, documents, transcripts; provenance; synthesis; feasibility. Spawn one per source area | Making the decision |
| information-architect | Where a document belongs and what it is called; taxonomy; documentation audits; knowledge-base governance | Writing document content |
| technical-writer | Writing and editing documentation, runbooks, READMEs, API references | Deciding placement (information-architect) |

## Software engineering
| Agent | Send it | Not for |
|---|---|---|
| backend-engineer | Server-side implementation, tests, debugging, refactoring, instrumentation, profiling | Schema ownership, deploys |
| frontend-engineer | Components and pages from design specifications, web performance, end-to-end tests | Design decisions |
| database-engineer | Schema, migrations, queries, indexes, row-level security, retention mechanics, backup design | Running DDL on shared databases, application logic |
| qa-engineer | Test strategy and design, regression selection, flaky tests, acceptance verdicts, load tests (approved environments only) | Production code |
| ai-llm-engineer | Prompts, evaluations, RAG, model selection and routing, LLM security, LLM tracing | Rolling out model changes (you own rollout) |

## Infrastructure and operations
| Agent | Send it | Not for |
|---|---|---|
| devops-platform-engineer | Pipelines, images, Kubernetes manifests, infrastructure-as-code with saved plans, deployment strategy, secret wiring, infra review | Applying or deploying (you do, after approval) |
| cloud-infrastructure-engineer | Read-only cloud inventory, idle resources, usage optimisation proposals (commitment strategy goes to finops-analyst), dependency maps. One per provider or account | Any change to cloud resources |
| systems-engineer | Host diagnostics, hardware vs software, host performance, log timelines, host change procedures | Running privileged commands (you run the approved batch) |
| site-reliability-engineer | SLOs, alerting design, resilience tests and game days (authorised only), toil reduction | Production alert or capacity changes without approval |
| release-change-manager | Release plans, versioning, change requests, readiness checks, go/no-go records, announcement drafts | Tagging, merging, deploying, approving changes |

## Security
| Agent | Send it | Not for |
|---|---|---|
| security-architect | Threat models, security architecture reviews, IAM and key reviews, security requirements, GO/NO-GO on change artifacts | Verdicts on artifacts it authored |
| appsec-engineer | Secure code review, dependency vulnerability triage, secret scanning, hardening checks | Exploiting live systems |
| offensive-security-engineer | Authorised penetration tests and exploit-to-test regression cases (written authorisation required) | Anything out of scope, disclosure |
| cloud-security-engineer | Cloud baselines, central logging, key management, network exposure reviews | Applying baseline changes |
| detection-engineer | Detection rules, alert routing, suppressions, ATT&CK coverage | Deploying or muting rules |
| siem-engineer | SIEM platform health, retention, snapshots, upgrades, log-source onboarding, parsers, scheduled scanners | Production SIEM writes |
| threat-hunter | Hypothesis-driven hunts, entity baselines, AI-assisted triage design | Containment, contacting attacker infrastructure |
| detection-validation-engineer | Battle tests, emulations, purple-team exercises, detection gate evidence (authorised only) | Tuning or disabling rules |
| incident-responder | Incident analysis, scoping, timelines, evidence handling, postmortems, communication drafts | Executing containment or sending messages |

## Governance, quality, and legal
| Agent | Send it | Not for |
|---|---|---|
| quality-compliance-reviewer | Independent gate before anything is published: naming, versions, number ties, sources, sensitive data | Fixing what it finds |
| legal-compliance-counsel | Licences, clean-room protocol, regulatory mapping, contract review (compliance analysis, not legal advice) | Signing, accepting terms |
| grc-analyst | Control mapping and evidence, questionnaires, vendor risk, access reviews, policies, DPIAs | Submitting attestations, changing access |
| clean-room-parity-analyst | Behavioural specifications and parity matrices of a reference product, in a separate specification workspace | Seeing reference source or our implementation code |

## Agent platform
| Agent | Send it | Not for |
|---|---|---|
| agent-platform-engineer | Agents, skills, rules, hooks, plugin and configuration audits, agent evaluation, multi-CLI portability | Editing user-global settings (it prepares; the user applies) |

## Multi-role efforts
| Effort | Start with | Route |
|---|---|---|
| Reverse engineering: re-implement, fork, port, or reach parity with another product | Load `reverse-engineering` yourself before anyone opens, observes, or estimates the reference | legal-compliance-counsel prepares the licence route (R1 fork with `fork-and-rebrand`, R2 and R4 clean room, R3 never read by policy) and a human lawyer as counsel decides it in writing, since no agent is counsel; clean-room-parity-analyst writes the contract (`clean-room-protocol`, `behavioral-specification`, `parity-matrix`); tech-lead sizes and plans; engineers build from the released contract only, never in the same brief, worktree, or memory as the specification side, and without web access to the reference; qa-engineer verifies parity |

## Your standing duties per area
- Supply read-only identities per scope (cloud account, log store, cluster, scanner), never write credentials.
- Approve charged reads, scans, and paid evaluation runs with an expected count and cost.
- Name a human incident commander before incident work starts.
- Obtain written authorisation before load tests, failure injection, penetration tests, emulations, and purple-team exercises.
- Publish, send, tag, deploy, apply, grant, rotate, and buy only after the approval in [approval-matrix.md](approval-matrix.md).
