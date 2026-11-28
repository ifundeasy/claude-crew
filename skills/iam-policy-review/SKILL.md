---
name: iam-policy-review
description: Review IAM policies on AWS, GCP, Azure, and Kubernetes for least privilege — wildcards, escalation paths, cross-account trust, unused permissions — and propose a minimal policy diff. Use when roles, policies, or bindings change, or in access audits.
---

# IAM policy review

## Rules
- User and account recertification (people, service, and third-party accounts): `access-review`.
- Read-only: read policies from code, or with read-only `get`, `list`, and `describe` calls under the identity the orchestrator provides. Never test a permission by using it; never attach, detach, or edit a policy.
- Evaluate the effective access, not one document: identity policies, resource policies, trust policies, permission boundaries, and organisation guardrails (service and resource control policies, organisation policies, Azure Policy, admission control). Count a guardrail only after reading it.
- Least privilege: every allowed action has a consumer that needs it, on the narrowest resource, with conditions where the platform supports them.
- Analysis that costs money needs the orchestrator's approval: on AWS, IAM Access Analyzer unused-access findings and custom policy checks are charged, while policy validation, policy generation, and external-access findings are free (aws.amazon.com/iam/access-analyzer/pricing, accessed 2026-11-28).
- Severity: [severity-scale.md](../security-architecture-review/severity-scale.md).

## Checks
| Check | Finding when | Fix |
|---|---|---|
| Wildcard actions | `*` or `service:*` in an allow; `NotAction` in an allow | List the actions actually used |
| Wildcard resources | `*` where the action supports resource-level scoping; `NotResource` in an allow | Name the resources; scope by tag condition where names are not known in advance |
| Conditions | Missing where supported: `aws:SourceArn`, `aws:SourceAccount`, or `aws:SourceOrgID` for service principals; `aws:PrincipalOrgID` for organisation-wide sharing; `aws:SecureTransport` on data access; MFA for human administrative actions | Add the condition; equivalents on other platforms |
| Escalation | Any permission in the escalation table on resources wider than the identity's own | Remove it, scope it to named roles, or add a permission boundary |
| Cross-account trust | Trust in another account's root without conditions; a third party's role without `sts:ExternalId`; `Principal: "*"` | Pin the principal ARN; use the external ID the third party issues; add conditions |
| Federated trust | OIDC trust without audience and a pinned subject; a subject wildcard wider than one repository's protected branch or environment | For GitHub Actions to AWS: `token.actions.githubusercontent.com:aud` equals `sts.amazonaws.com` and `token.actions.githubusercontent.com:sub` equals `repo:<org>/<repo>:environment:<env>` or a protected ref (docs.github.com, OIDC in AWS, accessed 2026-11-28) |
| Unused permissions | Not used within the evidence window | Remove; keep only with a documented periodic need |
| Long-lived credentials | Access keys, service-account keys, or client secrets where federation exists | Federation or workload identity (`secrets-management`) |
| Separation of duties | One identity both administers and uses a key, or both deploys and approves | Split the identities |
| Standing human privilege | Humans with permanent administrative roles | Just-in-time elevation with approval and logging |

The confused-deputy conditions and the external-ID pattern follow AWS, "The confused deputy problem" (docs.aws.amazon.com/IAM/latest/UserGuide/confused-deputy.html, accessed 2026-11-28).

## Escalation paths (not exhaustive)
| Platform | Permissions | Why it escalates |
|---|---|---|
| AWS | `iam:PassRole` with `lambda:CreateFunction`, `ec2:RunInstances`, `cloudformation:CreateStack`, `glue:CreateDevEndpoint`, or similar | Runs code as a more privileged role |
| AWS | `iam:CreatePolicyVersion`, `iam:SetDefaultPolicyVersion`, `iam:AttachUserPolicy`, `iam:AttachGroupPolicy`, `iam:AttachRolePolicy`, `iam:PutUserPolicy`, `iam:PutGroupPolicy`, `iam:PutRolePolicy`, `iam:AddUserToGroup` | Grants itself more permissions |
| AWS | `iam:UpdateAssumeRolePolicy`, `iam:CreateAccessKey`, `iam:CreateLoginProfile`, `iam:UpdateLoginProfile`, `lambda:UpdateFunctionCode` | Takes over another identity or the code that runs as it |
| Google Cloud | `iam.serviceAccounts.actAs` (Service Account User) plus permission to create a resource | Attaches a more privileged service account to a resource it controls |
| Google Cloud | `iam.serviceAccounts.getAccessToken` (Service Account Token Creator) | Impersonates the service account |
| Google Cloud | `setIamPolicy` on a project, folder, organisation, or service account | Grants itself any role there |
| Azure | `Microsoft.Authorization/roleAssignments/write` (Owner, User Access Administrator, Role Based Access Control Administrator) | Can assign itself or others Owner |
| Kubernetes | Create Pods or workload resources in a namespace; `get`, `list`, or `watch` on Secrets; the `escalate`, `bind`, and `impersonate` verbs; `nodes/proxy`; certificate signing request approval; token requests; control of admission webhooks | Mounts the namespace's Secrets and runs as any of its service accounts; privileged Pods reach the node |

Sources, accessed 2026-11-28: Rhino Security Labs, "AWS IAM Privilege Escalation – Methods and Mitigation" (2018); Google Cloud, "Service account permissions" and "Service account impersonation"; Microsoft Learn, "Steps to assign an Azure role"; kubernetes.io, "Role Based Access Control Good Practices".

## Usage evidence
| Platform | Source | Limits |
|---|---|---|
| AWS | IAM Access Analyzer unused-access findings (unused roles, access keys, passwords, and service- and action-level permissions); last-accessed data; CloudTrail; policy generation from CloudTrail | Unused access is charged; action-level coverage is limited to the services AWS lists |
| Google Cloud | Role recommendations (up to 90 days of usage) | IAM only, not ACLs or Kubernetes RBAC; no insights for conditional bindings (docs.cloud.google.com, role recommendations, accessed 2026-11-28) |
| Azure | Activity log of the identity's operations over the window | Check current Microsoft tooling for permission-usage analysis before relying on one |
| Kubernetes | API server audit logs | Only what the audit policy records |

The window covers the workload's full cycle (month-end, quarter-end, disaster-recovery tests); state its start and end dates. Absence in a short window is weak evidence.

## Procedure
1. **Collect** every policy that applies to the identities and resources in scope, as text with its source (`path:line`, or the read-only call and UTC time).
2. **Intended use.** What each consumer must do, from code, design, and runbooks.
3. **Check** every row of the checks table and every escalation path.
4. **Trust.** Who can assume, impersonate, or act as each identity, and under which conditions.
5. **Usage.** Compare granted with used over the window.
6. **Propose the minimal policy** as a diff to the code that defines it: used actions, named resources, conditions, and denies only where a guardrail is missing. Validate it with the platform's free validator (AWS: `aws accessanalyzer validate-policy`); run `check-no-new-access` against the current policy only with approval, since it is charged.
7. **Findings** scored on the scale. The minimal policy goes to the owner through the orchestrator; the verdict on the change itself comes from `change-security-review`.

## Output
| # | Severity (R, I) | Identity or policy | Statement or binding | Finding | Escalation path or usage evidence | Fix |
|---|---|---|---|---|---|---|

Then: usage evidence (window, source, granted versus used counts); trust summary (who can assume, under which conditions); the proposed minimal policy as a code diff; validation results.

## Quality checklist
- [ ] Identity, resource, trust, boundary, and guardrail policies were all read for each identity in scope.
- [ ] Every wildcard and every escalation-table permission is a finding or has a stated reason.
- [ ] Every trust relationship pins its principals with conditions.
- [ ] Usage evidence states its source and window.
- [ ] The minimal policy is a validated code diff, not a description.

## Pitfalls
- Reviewing the identity policy and missing the resource or trust policy that grants the same access.
- Removing a permission unused in a 30-day window that a quarterly job needs.
- Treating `iam:PassRole` on `*` as harmless because the identity "only deploys functions".
