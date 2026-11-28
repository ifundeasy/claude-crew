---
name: infrastructure-as-code
description: Write or restructure Terraform or OpenTofu infrastructure as code — modules, one state per environment, remote state, pinned providers, reviewed saved plans, drift checks. Use when writing or reviewing IaC, importing resources, or splitting state.
---

# Infrastructure as code

## Rules
- Every change goes code review → saved plan → plan review → apply of that exact plan. Agents stop at the saved plan; the apply is an orchestrator action by an approved operator in the change window. `terraform apply <planfile>` runs without prompting, so the reviewed plan file is the approval (developer.hashicorp.com, `apply` command, accessed 2026-11-28).
- Never use `-auto-approve`, and never apply without a saved, reviewed plan.
- A saved plan holds sensitive values in cleartext; "treat any saved plan files as potentially-sensitive artifacts" (developer.hashicorp.com, `plan` command, accessed 2026-11-28). `terraform show -json` includes sensitive values too; the `*_sensitive` fields only flag them. Keep plans in `.cache/` or the CI's protected artifact store with short retention; never in git, tickets, or chat.
- State is as sensitive as the secrets in it: remote backend, locking, encryption at rest, versioning, and access limited to the apply identity; never committed, copied, or printed. OpenTofu (1.7 and later) can encrypt state and plan files client-side (opentofu.org/docs/language/state/encryption, accessed 2026-11-28); with Terraform, rely on the backend's encryption.
- Pin `required_version`, providers, and modules. Commit `.terraform.lock.hcl`; it locks providers only, so pin modules by exact version or commit (developer.hashicorp.com, "Dependency lock file", accessed 2026-11-28).
- Container images referenced from IaC (container and task definitions, serverless container services, `docker_*` and `kubernetes_*` resources, `helm_release` values) are pinned as exact version plus digest, the same as in a Dockerfile (`container-build`). Pass them as validated variables (Image pins, below), never as `latest`, a bare major tag, or no tag.
- One state per blast radius: split by environment, then by lifecycle and owner (network, data stores, IAM, compute). A plan for application resources must not be able to destroy a production database.
- No state surgery by agents. Use `moved`, `import` (Terraform 1.5 and later), and `removed` blocks so the change appears in a reviewed plan; `state mv`, `state rm`, CLI `import`, and `force-unlock` against shared state are orchestrator actions.
- Stateful resources (databases, volumes, buckets, keys, DNS zones) carry `lifecycle { prevent_destroy = true }` and the provider's deletion protection.

## Layout
| Layer | Contains | State |
|---|---|---|
| Bootstrap | State storage, lock, encryption key, CI OIDC trust | Own state; changed rarely by an administrator |
| Modules | Reusable, versioned; no backend or provider configuration; validated inputs; documented outputs | None |
| Live roots | Thin, one per environment and component: module calls, backend, provider, variables | One state each |
| Policies | Policy-as-code rules run on code and plans (for example OPA or Conftest, Checkov, Sentinel) | None |

Backend example, S3: native lock file `use_lockfile = true` (DynamoDB-based locking is deprecated), `encrypt` or `kms_key_id`, and bucket versioning on (developer.hashicorp.com, "Backend type: s3", accessed 2026-11-28).

## Image pins
```hcl
variable "app_image" {
  type        = string
  description = "Container image as <name>:<exact version>@sha256:<digest>."
  validation {
    condition     = can(regex("^[^@]+:[^@:/]+@sha256:[0-9a-f]{64}$", var.app_image)) && !can(regex(":latest@", var.app_image))
    error_message = "Pin the image as <name>:<exact version>@sha256:<digest>; latest, untagged, and digest-less references are rejected."
  }
}
```
The pattern cannot tell an exact version from a bare major tag (`:1@sha256:…`); review catches that. Look up digests with `docker buildx imagetools inspect <image>:<tag>`. Renovate's Terraform manager updates image references in `docker_*` and `kubernetes_*` resources (docs.renovatebot.com, "Terraform" manager, accessed 2026-11-28); image strings it does not parse, such as those in a JSON container definition or a `.tfvars` value, need a regex custom manager whose `matchStrings` capture `currentValue` and `currentDigest` (docs.renovatebot.com, "Regex" manager, accessed 2026-11-28). Dependabot's Terraform support lists modules and providers only (docs.github.com, "Supported ecosystems and repositories", accessed 2026-11-28); for image strings use Renovate, or update the pins by a reviewed pull request.

Tags on every taggable resource, applied through provider default tags where available and enforced by policy: owner team, service, environment, cost centre, `managed-by`, data classification. Names follow the project's convention.

## Commands
| Step | Command (`tofu` equivalent exists) | Credentials |
|---|---|---|
| Format | `terraform fmt -check -recursive` | None |
| Initialise | `terraform init -backend=false` | None |
| Validate | `terraform validate` | None |
| Lint and policy | Linter and policy tools on code, pinned versions | None |
| Plan | `terraform plan -out=.cache/<YYYYMMDD>_<topic>/<root>.tfplan` | Read-only, from the orchestrator |
| Inspect | `terraform show -no-color <planfile>` | None |
| Drift | `terraform plan -refresh-only -detailed-exitcode` (0 no change, 1 error, 2 changes) | Read-only |

A read-only role may be refused the state lock; ask for a role that can lock, and never fall back to `-lock=false` ("dangerous if others might concurrently run commands") without approval. Planning still runs data sources, including `external` and `http`, with the credentials given; read them before planning. A plan goes stale when state changes after it was made; Terraform then refuses it ("Saved plan is stale") and a new plan needs review.

## Plan review
1. Count add, change, and destroy; compare with the brief's intent.
2. List every destroy and replace (`-/+`, `+/-`) with the attribute that forces it.
3. Flag changes to IAM, network exposure, encryption, keys, and data stores for security review (`change-security-review`) through the orchestrator.
4. Treat every unexpected change as drift or a defect; explain it before handover.

## Procedure
1. **Read** the roots and modules touched, backend and provider configuration, lock file, policies, and the CI apply job; note which state holds what and what shares it.
2. **Change** the module or root; keep modules generic and roots thin.
3. **Check** with format, initialise, validate, lint, and policy.
4. **Plan** with the read-only credentials provided, or hand over the plan command when none are.
5. **Review** the plan as above; run `infra-review` on the diff.
6. **Hand over** per root: plan file path and SHA-256, summary, command, prerequisites (backup, window, approvals), verification, rollback. Apply only the file whose SHA-256 the GO names. Rollback is a new reviewed plan from the previous commit; say which changes it cannot undo (destroyed data, replaced resources with new IDs, rotated keys).

## Output
| Root | Plan file (SHA-256) | Add / change / destroy | Replaces and destroys | Apply command | Prerequisites | Verification | Rollback and irreversible parts |
|---|---|---|---|---|---|---|---|

## Quality checklist
- [ ] Format, validate, lint, and policy checks pass; tool and provider versions recorded.
- [ ] Providers and modules pinned; lock file committed; `required_version` set.
- [ ] Every container image the code references has an exact version and digest, enforced by variable validation, and a renovation path is configured.
- [ ] State remote, locked, encrypted, versioned; no state, plan, or credentials in the repository.
- [ ] Every destroy and replace is intended, explained, and protected where stateful.
- [ ] Required tags present on every taggable resource.
- [ ] Handover has a plan checksum, command without `-auto-approve`, verification, and rollback.

## Pitfalls
- Applying a plan made from another commit, or re-planning at apply time, so what runs is not what was reviewed.
- One large state where an application change can replace a database.
- Pasting plan output or JSON into a ticket, leaking sensitive values.
- An image variable defaulting to `latest`: every apply can roll out a different image with no code change to review.
