---
name: change-security-review
description: Give an independent GO or NO-GO security verdict bound to one exact change artifact's hash — a Terraform or OpenTofu plan, IAM or bucket policy, firewall change, detection rule, or install script. Use before such a change is applied, merged, or run.
---

# Change security review

## Rules
- One verdict, one artifact. Its identity is the SHA-256 you compute on the exact file reviewed (plan file, policy document, rule file, script), plus commit and path when it lives in a repository. A GO never transfers to a re-plan, another root, environment, or commit, or an edited file. It also ends when the plan goes stale or the stated change window closes.
- Independent: never review a change you authored or shaped.
- Read-only. Never apply, run, merge, or try out the artifact, and never call a mutating API. The apply is the orchestrator's, from the reviewed file only.
- Saved plans and `terraform show -json` output hold sensitive values in cleartext (`infrastructure-as-code`). Read them only where the handover put them (`.cache/` or the protected artifact store); never save, paste, or attach them elsewhere. Quote resource addresses and attribute names, never sensitive values.
- If a secret value appears anyway, stop, do not copy it, record the address and attribute as a Critical finding, and report it for rotation through the orchestrator.
- Fail closed: an artifact you cannot verify or fully read is NO-GO (Not assessed).
- Severity and verdict: [severity-scale.md](../security-architecture-review/severity-scale.md).

## Non-negotiable rules
A failed rule is NO-GO whatever the score, and is fixed, not accepted. Calibrate the list to the organisation's own rules when they exist and record which list was used.

| # | Rule |
|---|---|
| N1 | No secret value in code, variable defaults, outputs not marked sensitive, user data or startup scripts, rule files, scripts, or pipeline files |
| N2 | No administrative or data-store port (for example SSH, RDP, database, cluster API, management console) reachable from `0.0.0.0/0` or `::/0` |
| N3 | No public read or write on storage that holds non-public data |
| N4 | No allow of all actions on all resources, and no role, key, or resource policy that trusts any principal (`*`) without conditions pinning account, organisation, or source |
| N5 | Federated trust (OIDC, SAML) pins issuer, audience, and subject; for CI, the repository plus a protected branch or environment |
| N6 | No path for a workload or pipeline identity to escalate to administrative control (`iam-policy-review`) |
| N7 | Audit logging is not disabled, and log retention does not drop below the stated requirement |
| N8 | Encryption in transit and at rest is not disabled for data stores, backups, state, or logs, and certificate verification is not turned off |
| N9 | No detection rule is disabled or suppressed without a named owner, a reason, a scoped match, and an expiry date |
| N10 | No script runs remote code without a pinned version and a checksum or signature check |

## Artifacts and checks
| Artifact | Read with | Checks |
|---|---|---|
| Saved IaC plan, handed over by `infrastructure-as-code` (plan path, SHA-256, root, environment, commit, tool version) | `terraform show -no-color <planfile>` (or `tofu show`) in the root at the handover commit; `show -json` only through the projections below | Add, change, and destroy counts against intent; every IAM, key, policy, network, encryption, logging, and data-store change; replaces and destroys of security resources |
| IAM policy, role, trust policy, role binding | File, or plan projection | `iam-policy-review` on the same artifact |
| KMS or key-vault key and key policy | File, or plan projection | Key administrators separate from key users; no all-actions grant to broad principals; disable and deletion limited to administrators; rotation on where supported; use limited to named services and principals by conditions; detailed checks in `key-management` |
| Bucket or object-store policy | File, or plan projection | Public access block on; requests without TLS denied; principals limited to the account or organisation; service principals pinned with source conditions; intended encryption key; versioning or object lock where retention requires |
| Firewall, security group, load balancer, DNS, or other exposure change | File, or plan projection | Each new ingress has source, port, protocol, and reason; nothing administrative from the internet; egress limited where the design says; new public endpoints have TLS, authentication, rate limits, and logging; no DNS record left pointing at a released resource; path, owner, and port checks in `network-exposure-review` |
| Detection rule or suppression | Rule file diff | Rule: deterministic severity, tested trigger, owner, runbook. Suppression: narrowest match (rule plus entity), reason, owner, expiry; never disables a rule wholesale; removed coverage is replaced. Rule content: `detection-rule-authoring`; suppression fields and register: `suppression-management` |
| Install or bootstrap script | File read; never executed | Source and version pinned; checksum or signature verified before use; HTTPS only; no secrets; root only where needed, with the reason; every change it makes (packages, users, services, firewall, scheduled jobs) listed; idempotent; removal path stated |

Plan projections print addresses, actions, and single named attributes only, and refuse any attribute with a sensitive part. Never project user data, environment variables, or connection settings; unmarked secrets there appear in cleartext.

```bash
# What changes: actions and addresses only
terraform show -json "$PLAN" | jq -r '.resource_changes[] | select(.change.actions != ["no-op"]) | "\(.change.actions | join(",")) \(.address)"'
# One attribute of one resource; use before and before_sensitive the same way for the old value
terraform show -json "$PLAN" | jq --arg a "$ADDR" --arg k policy '.resource_changes[] | select(.address == $a) | .change | if ([.after_sensitive | objects | .[$k] | .. | select(. == true)] | length) > 0 then "(contains sensitive values)" else .after[$k] end'
```

## Procedure
1. **Identify.** Record type, path, commit, environment, author role, and the handover SHA-256. Compute it yourself (`sha256sum`, or `shasum -a 256` on macOS). A missing or different hash ends the review: NO-GO, identity not verified.
2. **Independence.** Confirm you did not author or shape the artifact.
3. **Intent.** Read the brief or change request. For a plan, compare the counts with the intent; an unexplained change is a finding. JSON output needs a plan "created without `-refresh=false`" (developer.hashicorp.com, `show` command, JSON output, accessed 2026-11-28); if the projections are needed and the plan used that flag, ask for a new plan.
4. **Read safely** as above. Never run `plan`, `apply`, `refresh`, `import`, or state commands, and never execute a script under review.
5. **Non-negotiables.** Mark N1–N10 pass, fail, or not applicable, each with evidence.
6. **Type checks** from the table; IAM detail through `iam-policy-review`.
7. **Score** each finding on the scale.
8. **Verdict** bound to the hash, with follow-ups, to the orchestrator.

## Output
```text
Verdict: GO | NO-GO — <one-line reason>
Artifact: <type> <path>  sha256:<64 hex>  commit <sha>  root/environment <name>
Reviewed: YYYY-MM-DD by security architect; author <role>
Covers: this exact artifact only. A re-plan, edit, or different file needs a new review.
```

| Rule | Result (pass, fail, n/a) | Evidence |
|---|---|---|

| # | Severity (R, I) | Location (address or path:line) | Finding | Consequence | Fix |
|---|---|---|---|---|---|

Then: follow-ups for Medium findings (finding, owner, due date) and anything Not assessed with what is needed to assess it.

## Quality checklist
- [ ] The reviewer computed the SHA-256, and it matches the handover.
- [ ] Every non-negotiable rule is marked with evidence.
- [ ] Every security-relevant change in the artifact is covered by a check.
- [ ] No sensitive value appears in the review or in any file it produced.
- [ ] The verdict names the hash and follows the scale's rules.

## Pitfalls
- Reviewing a pasted plan summary instead of the hashed file, so what runs is not what was reviewed.
- Reusing a GO after a re-plan "with the same changes"; the new file has a new hash and can differ.
- Writing `show -json` output to a file or the report, leaking the sensitive values it holds.
