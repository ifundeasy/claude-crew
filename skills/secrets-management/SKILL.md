---
name: secrets-management
description: Keep secrets out of code, images, logs, and CI and deliver them safely — a central store, workload identity and OIDC, runtime injection, rotation, scanning, leak response. Use when changing how workloads get credentials, rotating, or handling a leak.
---

# Secrets management

## Rules
- Agents never read, print, copy, or move secret values. They work with names, paths, versions, and metadata (owner, created, last rotated, expiry) and hand every operation on a value (create, rotate, revoke) to the orchestrator for the secret owner.
- Never in source, committed configuration, Dockerfiles, image layers, build arguments, variable defaults, Helm values, manifests, CI logs, URLs, tickets, or chat.
- Prefer no static secret: workload identity and OIDC federation first, then dynamic per-use credentials, then a stored static secret with expiry (OWASP Secrets Management Cheat Sheet, accessed 2026-11-28).
- Prefer mounted files over environment variables; OWASP does not recommend environment variables "unless the other methods are not possible", since they leak through crash dumps, child processes, and debug endpoints.
- Kubernetes Secrets are stored unencrypted in etcd by default, and anyone who can create a Pod in a namespace can read every Secret in it. Enable encryption at rest, least-privilege RBAC, and an external store (kubernetes.io, "Secrets", accessed 2026-11-28).
- Every secret has an owner, a scope, an expiry or rotation interval, and a rotation procedure that has run at least once.

## Mechanisms
| Mechanism | Examples | Use for | Caveat |
|---|---|---|---|
| Workload identity, OIDC | Cloud IAM roles for pods and functions; CI OIDC to cloud roles | Cloud APIs from workloads and pipelines | Trust policy must pin the subject (repository, ref, service account) |
| Cloud secret manager | AWS Secrets Manager, Google Secret Manager, Azure Key Vault | Third-party keys, database passwords | Regional; per-call cost; check native rotation support for the secret type |
| Parameter store | AWS Systems Manager Parameter Store `SecureString` | Configuration with a few secrets | Check rotation support before relying on it |
| Self-hosted vault | HashiCorp Vault, OpenBao | Dynamic database and cloud credentials, multi-cloud | You run availability, unseal, backup, and audit |
| CI secret store | Repository or environment secrets | Only what the pipeline itself needs (`ci-cd-pipeline`) | Scope to an environment; forks receive none |
| Kubernetes delivery | External Secrets Operator, Secrets Store CSI Driver, SOPS- or sealed-encrypted files in git | Syncing from the store to pods | Synced Secrets still live in etcd |

## Rotation
1. The owner creates a new version; both old and new stay valid (overlap).
2. Consumers pick up the new version: redeploy, restart, or dynamic reload.
3. Access logs confirm nothing still uses the old version.
4. Revoke the old version; record the date and the next due date.

## Detection
Scanning surfaces, triage, and the history clean-up plan: `secret-scanning`.
A leaked or exposed secret is a potential security incident: `incident-response`.
- Pre-commit hook and CI secret scan on every push (for example gitleaks or the host's scanner), plus repository push protection.
- Configure scanners to redact values; a report states file, line, and secret type only.
- Scan images and build logs, not only source.

## Leak response
| Step | Action | Who |
|---|---|---|
| 1. Contain | Revoke or rotate the credential first; cleaning history comes after and may be unnecessary (docs.github.com, "Removing sensitive data from a repository", accessed 2026-11-28) | Secret owner, through the orchestrator |
| 2. Assess | Where it was exposed (commit, fork, log, image, artifact), since when, who could read it; the provider's access logs for use since exposure | Security |
| 3. Clean | Remove from code, logs, artifacts, and images; rewrite history only if decided, knowing clones, forks, cached views, and pull-request refs keep it | Orchestrator, with approval |
| 4. Prevent | Fix the path that leaked; add or tune scanning and push protection | DevOps |
| 5. Report | Treat as a potential security incident; record what was exposed by name, never by value | Orchestrator |

## Procedure
1. **Inventory** secrets by name: consumer, store and path, owner, scope, injection method, last rotation, expiry. Find hard-coded ones with a redacting scan.
2. **Target** per secret, in order of preference: none (identity), dynamic, stored static with expiry.
3. **Wire** references in pipelines, infrastructure code, and manifests by name and path only, with placeholders in examples.
4. **Access**: one identity per consumer, read access to its own paths only, audit logging on.
5. **Rotation**: a procedure and interval per secret, written as a runbook (`runbook-writing`).
6. **Hand over** value operations and access-policy changes to the orchestrator; flag trust-boundary changes for security review (`security-architecture-review`).

## Output
| Secret (name) | Consumer | Store and path | Access identity and permission | Injection | Rotation (interval, last, tested) | Owner | Gap |
|---|---|---|---|---|---|---|---|

## Quality checklist
- [ ] No secret value appears in any file, log, report, or command output produced.
- [ ] Every secret has an owner, scope, expiry or rotation interval, and a tested rotation procedure.
- [ ] Long-lived keys are replaced by identity federation where the platform supports it.
- [ ] Each consumer reads only its own secrets; access is audited.
- [ ] Secret scanning runs before commit, in CI, and as push protection.

## Pitfalls
- Rewriting git history before rotating, leaving a live credential in every clone and fork.
- One shared credential across services and environments, so one leak opens everything.
- Secrets in environment variables printed by a debug endpoint or a crash report.
