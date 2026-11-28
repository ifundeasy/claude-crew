---
name: infra-review
description: Review infrastructure changes read-only — IaC plans, Dockerfiles, Kubernetes, Helm, and CI/CD — for destroys, drift, exposure, over-broad IAM, and secrets, with a verdict. Use before an infra change is applied or to audit infrastructure code.
---

# Infrastructure review

## Rules
- Read-only: read files, rendered manifests, and saved plans, and run checks in check mode. Never apply, deploy, or run anything that changes state.
- Plan output is sensitive. Quote resource addresses and attribute names, never the values of sensitive attributes.
- Every finding cites `path:line` or the resource address, states the consequence, and gives a concrete fix. An unverified concern is a question, not a finding.
- Severities and verdicts follow `code-change-review` (Blocker, Major, Minor, Nit).
- IAM, key, network-exposure, and trust-boundary changes also go to security review (`change-security-review`) through the orchestrator; this review does not replace it.

## Checks
| Area | Check | Usual severity |
|---|---|---|
| Plan | Every destroy and replace is intended and named in the brief; the forcing attribute is understood; no unexplained changes | Blocker for an unintended destroy or replace of a stateful resource |
| Stateful resources | Deletion protection and `prevent_destroy` on databases, volumes, buckets, keys, DNS zones; backups configured | Major |
| Secrets | No values in code, variable defaults, values files, manifests, Dockerfiles, build arguments, pipeline files, or unmarked outputs (`secret-scanning`) | Blocker |
| Exposure | No `0.0.0.0/0` or `::/0` on administrative ports; no public bucket, database, or load balancer unless intended and documented; TLS enforced; full review with `network-exposure-review` | Blocker or Major |
| IAM | No `*` actions or resources without conditions; no long-lived keys; OIDC trust pinned to repository and ref or environment | Blocker or Major |
| Encryption | At rest and in transit for data stores, state, backups, and logs | Major |
| Pinning | Images by exact version plus digest in every file type (Dockerfile stages, `COPY --from`, compose, manifests, chart values, IaC, CI job and service containers); providers and modules exact; actions by commit SHA; tools exact; lock files updated | Major, including an exact version without a digest |
| Workloads | Requests and limits, probes, Restricted security context, network policy, PDB (`kubernetes-manifests`) | Major or Minor |
| Images | Non-root, minimal base, no secrets in layers, scanned (`container-build`); findings triaged with `dependency-vulnerability-triage` | Major |
| Pipelines | Read-only default token; no secrets for untrusted triggers; deploy behind a protected environment (`ci-cd-pipeline`) | Blocker or Major |
| Files | No state, plan, kubeconfig, or `.env` committed; ignore rules cover them | Blocker |
| Tags and labels | Owner, service, environment, and cost-centre tags; recommended Kubernetes labels | Minor |
| Observability | Logs, metrics, and alarms enabled for new resources | Minor |

## Procedure
1. **Intent.** Read the brief or change request and the target environments.
2. **Diff.** `git diff <base>...HEAD` on infrastructure paths; list the roots, charts, images, and pipelines touched.
3. **Static checks** in check mode with pinned tools: format, validate, linters, policy and misconfiguration scanners, and a redacting secret scan of the diff. Record tool, version, and result.
4. **Plan.** With a saved plan provided, `terraform show -no-color <planfile>`: counts, then each destroy and replace with its forcing attribute.
5. **Drift.** With a refresh-only plan provided, list resources changed outside code; each gets options: import into code, revert, or accept and document.
6. **Findings** highest severity first, then the verdict listing every blocking item.

## Output
**Verdict:** <approve | approve with nits | request changes> — <one-line reason>

| # | Severity | Location | Finding | Consequence | Fix |
|---|---|---|---|---|---|

Then: plan summary (add, change, destroy; replaces listed), checks run with versions and results, drift items with options, items sent to security review.

## Quality checklist
- [ ] Every destroy and replace in the plan is accounted for.
- [ ] The diff was scanned for secrets, and no value appears in the review.
- [ ] Exposure, IAM, and encryption checks were done for every new or changed resource.
- [ ] Every finding has a location, consequence, and fix.
- [ ] The verdict lists every blocking item.

## Pitfalls
- Reviewing the code diff but not the plan, missing a forced replacement.
- Approving drift silently, so the next apply reverts a manual fix.
- Copying plan or `show -json` output with sensitive values into the review.
