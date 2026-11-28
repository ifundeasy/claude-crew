---
name: cloud-inventory
description: Collect a read-only cloud inventory per provider, account, and region — one normalised schema, environment classification, tagging coverage, and billing reconciliation. Use when asked what runs in a cloud estate or who owns it, or before cost work.
---

# Cloud inventory

## Rules
- Read-only: list, describe, get, search, and query calls only, under a view-only identity from the orchestrator. Enabling an inventory feature (an AWS Resource Explorer aggregator index, AWS Config recording, a Cloud Asset Inventory export, a billing export) is a change: request it, do not do it.
- Prefer one cross-service inventory service per provider; fall back to per-service describe calls only for types it misses.
- Select fields with projections and never collect secret-bearing fields: instance user data and startup scripts, function and container environment variables, app settings, connection strings. Example: AWS Lambda `ListFunctions` returns `Environment.Variables` for every function (docs.aws.amazon.com, Lambda API reference, accessed 2026-11-28); project it out with `--query`.
- Paginate, filter, and pace. AWS EC2 throttles per account and Region with token buckets; unfiltered, unpaginated `DescribeInstances`, `DescribeVolumes`, and `DescribeSnapshots` use a smaller bucket than paginated or filtered requests; throttled calls fail with `RequestLimitExceeded` (docs.aws.amazon.com, "Request throttling for the Amazon EC2 API", accessed 2026-11-28). Azure Resource Manager returns HTTP 429 with `Retry-After`; Azure Resource Graph returns at most 1,000 rows per page and reports quota in `x-ms-user-quota-remaining` (learn.microsoft.com, accessed 2026-11-28). Quotas are shared with the account's own automation.
- Date every snapshot: collection start and end in UTC per account and region; reports show them as local time with its UTC offset and the UTC value beside it (`operating-principles` §9). An inventory is true only at that time.
- Log every call: command, account, region, UTC time, pages, rows, errors. Access denied or a disabled region is a coverage gap, never "no resources".

## Sources per provider
| Need | AWS | Google Cloud | Azure |
|---|---|---|---|
| Cross-service search | Resource Explorer `aws resource-explorer-2 search`; no charge to search; enabled by default since 2025-10-06; cross-Region search needs an aggregator index | Cloud Asset Inventory `gcloud asset search-all-resources --scope=organizations/<id>` (also folders, projects; page size ≤ 500; `--read-mask` selects fields) | Resource Graph `az graph query -q "Resources \| project id, name, type, location, tags"` across subscriptions |
| Tags | Resource Groups Tagging API `GetResources` returns only tagged or previously tagged resources; find untagged ones with Resource Explorer `tag:none` | Labels (per resource, filter billing) and tags (Resource Manager, inherited, usable in policy and cost allocation) | `tags` column in Resource Graph; tags are not inherited from resource groups by default |
| Accounts | Organizations `ListAccounts` | `gcloud projects list`, folders | `az account list`, management groups |
| Per-service fallback | `aws ec2 describe-instances`, `aws rds describe-db-instances` | `gcloud compute instances list` | `az vm list` |

Sources: docs.aws.amazon.com (Resource Explorer user guide; Tagging API `GetResources`), docs.cloud.google.com (Cloud Asset Inventory "Search resources"; Resource Manager tags overview), accessed 2026-11-28.

## Common schema
One row per resource; keep the provider's raw type and ID alongside the normalised values.

| Field | Content | AWS | Google Cloud | Azure |
|---|---|---|---|---|
| `provider` | `aws`, `gcp`, `azure` | | | |
| `account` | Billing-relevant container | Account ID | Project ID | Subscription ID |
| `region` | Region, or `global`; zone in `zone` | `eu-west-1` | `europe-west1` | `westeurope` |
| `type` | Raw type plus `class` (compute, block storage, object storage, database, load balancer, network, IP address, snapshot or image, function, queue, other) | `ec2:instance` | `compute.googleapis.com/Instance` | `microsoft.compute/virtualmachines` |
| `id` | Provider-unique ID, the join key to billing | ARN | Full resource name | Resource ID |
| `name` | Name or `Name` tag | | | |
| `tags` | All key-value pairs; keys lower-cased, originals kept | Tags | Labels and tags | Tags |
| `owner`, `environment`, `cost_centre`, `service`, `platform` | Classified values | | | |
| `classified_by` | `tag`, `account`, `name`, `dependency`, `unknown`, with confidence | | | |
| `created` | Creation time in UTC, or first-seen time labelled as such | | | |
| `state` | Running, stopped, available or unattached, deleting | | | |
| `collected_at`, `source` | UTC time and the API call | | | |

## Classification
Apply in order; the first rule that yields a value wins; record the rule and confidence.

| Order | Rule | Confidence | Example |
|---|---|---|---|
| 1 | Required tags per the tag policy; the convention lives in `infrastructure-as-code` (owner team, service, environment, cost centre, `managed-by`, data classification) | High | `environment=prod` |
| 2 | Account, project, or subscription dedicated to one environment or owner, per the account map | High | Account `payments-prod` |
| 3 | Naming convention | Medium | `prd-checkout-api-01` |
| 4 | Dependencies: attached to, behind, or in the subnet of a classified resource (`resource-dependency-mapping`) | Medium or low | Volume attached to a production instance |
| 5 | Unknown | — | Owner to confirm |

Platform comes from type and provider-managed tags, for example the `kubernetes.io/cluster/<name>` tag on EKS resources, the `goog-k8s-cluster-name` label on GKE nodes, and the `MC_` node resource group of AKS. Invalid tag values count as missing.

## Tagging coverage
- Measure per required key: resources with a valid value ÷ taggable resources, by count and by cost (cost from the billing join). Cost is the headline, as in `cloud-cost-analysis`.
- List untaggable types separately; list the largest gaps by account and type, each with an owner.

## Reconcile with billing
1. Use a billing export with resource-level detail for the last full month; FOCUS columns `Resource ID`, `Sub Account ID`, `Region ID`, and `Tags` (FOCUS 1.4, focus.finops.org, accessed 2026-11-28).
2. Join on resource ID and sort into three buckets: matched; inventory only (free type, or outside the billing scope); billing only (deleted since, uncollected region or account, or access denied). Explain each bucket.
3. Report the matched share of resource-level cost; tie totals with `data-reconciliation`.

## Procedure
1. **Scope.** Provider, accounts, all enabled regions, resource types, identity name; confirm read-only; record CLI and SDK versions.
2. **Plan calls.** List each API with its expected request count; any call charged per request needs approval first.
3. **Collect** per account and region, one at a time, with pagination and backoff; save raw JSON in `.cache/<YYYYMMDD>_<topic>/` with UTC timestamps.
4. **Normalise** into the schema; deduplicate by `id`.
5. **Classify**, then measure **coverage**.
6. **Reconcile** with billing.
7. **Report** with gaps.

## Output
1. Scope line: provider, accounts, regions, identity (name only), collection start and end (local and UTC), calls and request counts, gaps.
2. Inventory file path, then a summary:

   | Account | Region | Class | Count | Running | Stopped | Unattached | Tag coverage (count / cost) | Monthly cost |
   |---|---|---|---|---|---|---|---|---|

3. Coverage per required key with top gaps and owners.
4. Reconciliation: matched, inventory only, billing only — counts, cost, explanation.
5. Open items with options and one Recommendation.

## Quality checklist
- [ ] Every enabled region and every account in scope was collected, or the gap is listed with its cause.
- [ ] No secret-bearing field was collected; projections are saved with the scripts.
- [ ] Every row has `id`, `collected_at`, and `source`; classification records its rule and confidence.
- [ ] Coverage is shown by count and by cost; every gap has an owner.
- [ ] Inventory and billing are reconciled, and each unmatched bucket is explained.

## Pitfalls
- Collecting only the default region; the resources in forgotten regions are the ones nobody owns.
- Using the Tagging API as the inventory: `GetResources` omits never-tagged resources, so coverage looks perfect.
- Reading an `AccessDenied` or an empty page as "nothing there".
