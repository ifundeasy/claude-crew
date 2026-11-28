---
name: security-scanning-pipeline
description: Run scheduled security scanners as a pipeline — posture, image, IaC, Kubernetes, and host scans with read-only access, deduplicated findings, triage, and an expiring false-positive register. Use when setting up scanners or when results are noisy.
---

# Security scanning pipeline

## Rules
- Read-only, short-lived credentials: one scan identity per account, subscription, project, or cluster, assumed at run time, with no write permission and an external ID or OIDC trust where the provider supports it. Example: Prowler on AWS needs `SecurityAudit`, `job-function/ViewOnlyAccess`, and its read-only `prowler-additions-policy.json`, and recommends an assumed role with an External ID over long-lived keys (docs.prowler.com, AWS authentication, accessed 2026-11-28). The orchestrator creates the role through `infrastructure-as-code` and supplies it by name.
- Scanners never remediate. A fix goes to the owner of the code or resource.
- Scanners run next to cloud credentials, so they are a supply-chain risk. On 2026-03-19 a malicious Trivy v0.69.4 was published and 76 of 77 `trivy-action` tags were force-pushed to malicious commits (CVE-2026-33634, GHSA-69fq-xp46-6x23, github.com/aquasecurity/trivy, accessed 2026-11-28). Pin scanner images by exact version and digest and CI actions by full commit SHA, prefer releases at least two weeks old unless a security fix needs a newer one, and adopt or upgrade a scanner only after `dependency-evaluation`.
- Results are sensitive: they map weaknesses, resource identifiers, and sometimes secret-detection hits. Store them encrypted with access limited to owners and the security team; never paste raw output into tickets or chat.
- Severity from a scanner is a reference input; the pipeline never lowers it or drops a finding. Decisions belong to the triage owner.
- Every ignore lives in the register below with an expiry; tool-native ignore files are generated from it, never edited by hand.
- Test jobs locally against fixtures (sample IaC directories, local images); run cloud scans only with the scope and credentials the orchestrator approves, and with an expected request count where reads are charged.

## Scanner classes
| Class | Examples | Target | Credentials | Triage hand-off |
|---|---|---|---|---|
| Cloud posture | Prowler (outputs CSV, JSON-OCSF, JSON-ASFF for AWS, HTML; docs.prowler.com, accessed 2026-11-28) | Accounts, subscriptions, projects, all enabled regions | Read-only scan role | Cloud security engineer: `cloud-security-baseline`, `iam-policy-review`, `network-exposure-review` |
| Container image | Trivy, Grype | Image digests in registries and running workloads | Registry read | Appsec engineer: `dependency-vulnerability-triage` |
| Infrastructure as code | Trivy config, Checkov, Prowler IaC | Repositories at a commit | Repository read | DevOps platform engineer: `infra-review`, fix in code |
| Kubernetes | Trivy Kubernetes, kube-bench | Clusters, manifests | Read-only cluster role | `kubernetes-manifests`, `security-hardening` |
| Host configuration and packages | Wazuh SCA and vulnerability detection | Enrolled hosts | Agent | Systems engineer for changes; package CVEs to `dependency-vulnerability-triage` |
| Secrets found by any scanner | Any of the above | Wherever found | n/a | `secret-scanning`: rotate first, at once |

## Scheduling and rate limits
- Cadence comes from policy per tier; scan on every change in CI and on a schedule as well, because new advisories and drift appear without a code change. Scan every enabled region, not only the busy ones.
- Stagger jobs per account and region; set a timeout and a concurrency limit per job; retry throttling (HTTP 429 and provider throttling errors) with exponential backoff and jitter; record retries.
- Vulnerability databases: Trivy pulls from `mirror.gcr.io/aquasec`, then `ghcr.io/aquasecurity`, falling back on 429 and 5xx; `--db-repository` overrides both (trivy.dev, DB configuration, accessed 2026-11-28). Mirror the database once per schedule for all jobs and record its date in every result; `--skip-db-update` only with a database whose age is recorded.
- A run is complete only when every target in its scope finished without error; record per-target status.

## Result storage and history
- Raw output per run, append-only: scanner name, version and digest, database date, target and its digest or commit, scope, start and end in UTC, exit status, and SHA-256 of the file.
- Normalised findings in one schema: OCSF 1.10.0 Vulnerability Finding [2002] and Compliance Finding [2003] (schema.ocsf.io, accessed 2026-11-28), or SARIF 2.1.0 (OASIS Standard incorporating Errata 01, 2023-08-28; docs.oasis-open.org/sarif, accessed 2026-11-28) for code and IaC results. Record the schema version.
- Retention of results follows `data-retention`; history must cover at least the longest remediation deadline so fix times can be measured.

## Deduplication and state
- Fingerprint, tool-independent: finding kind + check or advisory ID, with aliases merged (CVE, GHSA, OSV) + target identity (resource ID, image digest plus package and installed version, or repository path plus resource address). SARIF calls this a "stable value that can be used by a result management system to uniquely identify a result over time".
- Across tools, merge on the fingerprint and keep every tool's evidence. DefectDojo, for example, offers `unique_id_from_tool`, `hash_code`, and `unique_id_from_tool_or_hash_code`, scoped per asset by default (docs.defectdojo.com, accessed 2026-11-28).
- States per run: new, open, fixed, reopened. Fixed only when a complete run of the same scope no longer reports it; a failed region or target is not a fix.
- A sudden drop in findings is a pipeline alert until explained, like a silent log source.

## Triage hand-off
Each new or reopened finding goes to the owning role with: fingerprint, first and last seen (local and UTC, `operating-principles` §9), scanner and version, database date, target, evidence excerpt without secret values, scanner severity, owner from inventory tags or code owners, and the due date from policy. Severity and the fix-or-accept decision are the triage owner's, scored on [severity-scale.md](../security-architecture-review/severity-scale.md) or in `dependency-vulnerability-triage`.

## False-positive register
| Field | Content |
|---|---|
| ID | `SCN-<YYYYMMDD>-<n>`, never reused |
| Type | false positive, not affected (VEX justification), accepted risk, compensating control |
| Scope | Exact fingerprint; never a whole check, package, or account |
| Reason and evidence | Why, with the proof (configuration, reachability result, ticket) |
| Requester, owner, approver | Roles; approver differs from requester; accepted risks need the risk owner (`risk-assessment`) |
| Created, expires | `YYYY-MM-DD`; within the policy maximum for the type |
| Status | proposed, approved, active, expired, rejected |

Tool mechanisms differ, so expiry is enforced from the register:

| Tool | Ignore mechanism | Expiry |
|---|---|---|
| Trivy | `.trivyignore.yaml` (experimental, needs `--ignorefile`) with `statement`; plain `.trivyignore` lines such as `CVE-… exp:YYYY-MM-DD`; VEX for vulnerabilities | `expired_at` or `exp:` (trivy.dev, Filtering, accessed 2026-11-28) |
| Checkov | Inline `checkov:skip=<check_id>:<comment>`; `--skip-check` removes a check from output entirely | None (checkov.io, accessed 2026-11-28) |
| Prowler | Mutelist YAML by account, check, region, resource, tags; muted findings keep their status and are flagged (`status_id` Suppressed in JSON-OCSF) | None (docs.prowler.com, Mutelist, accessed 2026-11-28) |

A scheduled check fails on entries with missing fields, wildcard scope, approver equal to requester, or past expiry while active, and regenerates the ignore files; an expired entry makes the finding reappear as open.

## Cost control
- Scan an image digest once per database update, not once per deployment; scan IaC per changed root; posture per account on schedule.
- Cache and mirror databases; use ephemeral runners with timeouts; compress raw output and tier it by age.
- Charged reads (some cloud APIs, data-plane scans, registry egress) need approval with an expected count; measure cost per run with `cloud-cost-analysis` and report labour in person-days.
- Not a lever: skipping regions, accounts, or checks to save money; that is a coverage decision for the control owner.

## Procedure
1. **Scope** from the inventory: accounts, regions, registries, repositories, clusters, hosts; owners; cadence and deadlines from policy.
2. **Select** scanners with `dependency-evaluation`; pin versions and digests.
3. **Credentials:** request one read-only scan identity per scope through the orchestrator; reference by name (`secrets-management`).
4. **Jobs** in CI or scheduled workloads (`ci-cd-pipeline`): staggering, timeouts, retries, completeness markers; tested locally on fixtures.
5. **Store and normalise**; fingerprint and deduplicate; compute states.
6. **Route** new and reopened findings to their owners; generate ignore files from the register.
7. **Monitor** the pipeline: job success, completeness per target, database age, duration, finding-count trend.
8. **Hand over** job definitions with SHA-256, the scan identity's permission scope, test output, schedule, and rollback (previous job definition).

## Output
| Job | Scanner (version, digest) | Scope | Credential (name, permissions) | Schedule | Last complete run (local, UTC) | DB date | New / open / fixed / reopened | Ignored (active, expiring) | Cost per run |
|---|---|---|---|---|---|---|---|---|---|

Then the hand-off list per owner and the register changes for approval.

## Quality checklist
- [ ] Every scan identity is read-only and short-lived; no secret value appears in job files or output.
- [ ] Scanner images are pinned by exact version and digest, scanner actions by full commit SHA, and both were evaluated before adoption.
- [ ] Every result records scanner version, database date, scope, and completeness.
- [ ] Findings are deduplicated by fingerprint; fixed means absent from a complete run.
- [ ] Every ignore is in the register with scope, owner, approver, and expiry, and tool ignore files are generated from it.
- [ ] Every new finding has an owner and a hand-off; secrets go to rotation at once.

## Pitfalls
- Following a scanner action by tag, so a force-pushed tag runs a credential stealer next to the scan role.
- Marking findings fixed because a throttled or failed run returned nothing.
- A Checkov `--skip-check` or Prowler mutelist wildcard added for noise that hides a check everywhere, forever.
