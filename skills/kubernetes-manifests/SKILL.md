---
name: kubernetes-manifests
description: Write Kubernetes manifests, Helm charts, and Kustomize overlays that are safe to run — resources, probes, security context, network policies, rollout — validated offline. Use when creating or changing workloads, policies, charts, or overlays.
---

# Kubernetes manifests

## Rules
- Validate offline first: `helm lint`, `helm template`, `kustomize build`, schema validation pinned to the cluster version (for example kubeconform), and policy checks. `kubectl diff` and `--dry-run=server` contact the cluster, need the same RBAC permission as the real write, and run admission webhooks; use them only with approval for a named context (kubernetes.io, "API concepts: dry-run", accessed 2026-11-28).
- Agents never run `kubectl apply`, `create`, `edit`, `delete`, `scale`, or `rollout`, or `helm install`, `upgrade`, `rollback`, or `uninstall`. Helm 4 (released November 2025) renamed `--atomic` to `--rollback-on-failure`; Helm 3 security fixes end 2027-02-10 (helm.sh/blog/helm-v3-end-of-life, accessed 2026-11-28). Write handover commands for the Helm version in use.
- Check the cluster's version and removed APIs before choosing an API version; supported minors on 2026-11-28 are 1.35, 1.36, and 1.37 (kubernetes.io/releases).
- Reference every image (containers, init containers, sidecars, Jobs, CronJobs, chart defaults) as exact version plus digest: `<registry>/<name>:<x.y.z>@sha256:<digest>`. With both, "Only the digest will be used for pulling"; the tag stays for readers and the renovation bot. Never `latest`, a bare major tag, or no tag. If `imagePullPolicy` is omitted it becomes `Always` for `:latest` or no tag and `IfNotPresent` for other tags or a digest, set at creation and not updated when the tag changes later (kubernetes.io, "Images", accessed 2026-11-28).
- No secret values in manifests, values files, or chart defaults; reference Secrets synced from an external store (`secrets-management`).

## Pod Security Standards
| Level | Meaning | Use for |
|---|---|---|
| Privileged | Unrestricted | System and infrastructure workloads, in their own namespaces |
| Baseline | Blocks known privilege escalations; allows the default Pod configuration | Minimum for application namespaces |
| Restricted | Current Pod hardening best practice | Target for application workloads |

Namespace labels `pod-security.kubernetes.io/<enforce|audit|warn>: <level>`, optionally `<mode>-version: <v1.x|latest>`; Pod Security Admission is stable since v1.25. Roll out with `warn` and `audit` before `enforce` (kubernetes.io, "Pod Security Admission", accessed 2026-11-28).

Restricted requires: `runAsNonRoot: true` and `runAsUser` not 0; `allowPrivilegeEscalation: false`; `capabilities.drop` including `ALL`, with only `NET_BIND_SERVICE` added back; `seccompProfile.type` `RuntimeDefault` or `Localhost`; volumes limited to configMap, csi, downwardAPI, emptyDir, ephemeral, persistentVolumeClaim, projected, and secret (kubernetes.io, "Pod Security Standards", accessed 2026-11-28). It does not require `readOnlyRootFilesystem: true`; set it anyway, with `emptyDir` for writable paths.

## Image pins in charts and overlays
- Helm: give each image `repository`, `tag`, and `digest` values; the template renders `repository:tag@digest` when a digest is set. The chart's default tag is an exact version, never `latest` or empty.
- Kustomize: set both `newTag` and `digest` in the `images` list; Kustomize v5.8.1 (kubectl v1.36.2) renders them as `name:tag@sha256:…` (tested 2026-11-28). The reference page documents `digest` only on its own (kubectl.docs.kubernetes.io, "images", accessed 2026-11-28), so confirm the rendered output with the check below.
- Look up digests with `docker buildx imagetools inspect <image>:<tag>` and keep them current with a bot (`container-build`). Renovate's `kubernetes` manager "has no `managerFilePatterns` default patterns", so it matches nothing until configured with the manifest paths (docs.renovatebot.com, "Kubernetes", accessed 2026-11-28). Dependabot's `docker` ecosystem "can update Docker image tags in Kubernetes manifests", one entry per directory, and its `helm` ecosystem updates images referenced in charts (docs.github.com, "Supported ecosystems and repositories", accessed 2026-11-28).
- Check the rendered output, not the templates: `helm template … | grep -nE '^\s*(- )?image:' | grep -vE ':[^@/]+@sha256:[0-9a-f]{64}'` lists every image without a version and digest; add the same rule to the policy checks.

## Workload checks
| Area | Set | Why |
|---|---|---|
| Resources | CPU and memory requests from measured usage; a memory limit; CPU limits per platform policy | Scheduling and eviction; CPU limits throttle |
| Probes | Startup probe for slow starts; readiness checks what the pod needs to serve; liveness checks only the process itself | A liveness probe on dependencies restarts healthy pods and cascades (kubernetes.io, "Liveness, readiness, and startup probes", accessed 2026-11-28) |
| Identity | Dedicated ServiceAccount; `automountServiceAccountToken: false` unless the pod calls the API | Token theft from any compromised pod |
| Network | Default-deny ingress and egress per namespace, then explicit allows including DNS egress | Pods are non-isolated until a policy selects them; policies need a network plugin that enforces them, or they do nothing |
| Availability | At least 2 replicas for serving workloads; a PodDisruptionBudget that still allows one eviction; topology spread across nodes and zones | PDBs cover voluntary disruptions only; one allowing zero evictions blocks node drains |
| Rollout | `maxSurge` and `maxUnavailable` (default 25% each), `minReadySeconds` (default 0), `progressDeadlineSeconds` (default 600), `revisionHistoryLimit` (default 10) | Kubernetes only reports `ProgressDeadlineExceeded`; it does not roll back (`deployment-strategy`) |
| Shutdown | `terminationGracePeriodSeconds` longer than the drain time; SIGTERM handled; a `preStop` delay when load balancer deregistration lags | In-flight requests dropped |
| Config | ConfigMaps for non-secret configuration; a checksum annotation or hashed name so a change triggers a rollout | Pods running stale configuration |
| Labels | `app.kubernetes.io/name`, `instance`, `version`, `component`, `part-of`, `managed-by`; owner and cost labels per convention | Selection, ownership, cost |

Deployment defaults: kubernetes.io, "Deployments", accessed 2026-11-28.

## Procedure
1. **Read** the existing manifests, charts, overlays, and values per environment; the cluster version, admission policies, and namespace labels (memory or orchestrator); and measured resource usage.
2. **Write** per the tables; keep environment differences in values or overlays, not copies.
3. **Render and validate** offline; run policy checks on the rendered output; save it in `.cache/`.
4. **Diff** against the cluster only with approval: `kubectl diff --context <CONTEXT> -f <rendered>`; save the output.
5. **Hand over** the apply or upgrade command, verification (`kubectl rollout status`, readiness, error rate), rollback (previous chart revision or manifest commit), and change window.

## Output
| Workload | Image (digest) | Requests / limits | Probes | Security context (PSS level met) | NetworkPolicy | PDB | Rollout parameters | Validation |
|---|---|---|---|---|---|---|---|---|

## Quality checklist
- [ ] Every container has requests, a memory limit, and appropriate probes; liveness does not depend on other services.
- [ ] Workloads meet the Restricted profile or the exception is documented with a reason.
- [ ] Each namespace has default-deny policies and explicit allows, including DNS.
- [ ] Serving workloads have at least 2 replicas, a PDB allowing one eviction, and topology spread.
- [ ] Every image in the rendered output has an exact version and digest, and a renovation bot is configured for these paths; no secret values in manifests or values files.
- [ ] Rendered output passes schema and policy checks for the cluster version.

## Pitfalls
- Changing a Deployment's `spec.selector`: it is immutable, so the apply fails or needs a recreate.
- A PodDisruptionBudget with `minAvailable` equal to the replica count, blocking every node drain.
- Network policies written for a cluster whose network plugin does not enforce them.
- A chart whose `tag` defaults to `latest`, or an init container or sidecar image left floating while the main container is pinned.
