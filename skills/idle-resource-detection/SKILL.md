---
name: idle-resource-detection
description: Detect unused cloud resources read-only — unattached disks, idle load balancers, old snapshots, underused instances — with metric evidence, cost, owner, and removal risk, as staged proposals. Use when looking for cloud waste or preparing a cleanup.
---

# Idle resource detection

## Rules
- Idle is a hypothesis until the owner confirms it. Nothing is stopped, detached, released, or deleted by this skill; every proposal goes to the orchestrator, and the change is made in code by the devops platform engineer where the resource is managed by code.
- State the window. Provider defaults are short: AWS Compute Optimizer analyses 14 days by default (93 with paid enhanced infrastructure metrics); Azure Advisor 7 days, configurable to 90; Google Cloud flags a disk, image, or IP address idle after 15 days unattached (provider documentation, accessed 2026-11-28). **Proposed:** at least 30 days, extended to 90 days or past a quarter-end for batch, reporting, and seasonal workloads, unless the owner agrees otherwise.
- Evidence per resource: the API call that shows state and attachment, and for utilisation the metric, statistic, period, window, and value, each with its UTC timestamp.
- Provider recommendations are leads, not proof. Azure Advisor savings use retail rates and ignore reservations and savings plans, so they can overstate (learn.microsoft.com, Advisor cost recommendations, accessed 2026-11-28).
- Metric reads can cost money: CloudWatch `GetMetricData` is always charged, outside the free API request allowance (aws.amazon.com/cloudwatch/pricing); Cloud Monitoring charges read calls per time series returned beyond 1 million per billing account per month, from 2025-10-02 (cloud.google.com/products/observability/pricing); Azure Monitor platform metric queries are free for the first 1,000,000 calls per month, then charged (azure.microsoft.com/pricing/details/monitor); all accessed 2026-11-28. Run the free state checks first, then read metrics only for candidates, batched, with the request count approved.
- Use the tagging convention in `infrastructure-as-code` to find owners; a missing owner tag is itself a finding.

## Signals
| Resource | Idle signal | Evidence (AWS / Google Cloud / Azure examples) | Removal risk |
|---|---|---|---|
| Block volume or disk | Unattached for the whole window | `aws ec2 describe-volumes --filters Name=status,Values=available`; `gcloud compute disks list --filter="-users:*"`; Resource Graph `microsoft.compute/disks` where `properties.diskState =~ 'Unattached'` | Detached for a migration or recovery; data loss without a snapshot |
| Stopped instance | Stopped for the window while disks and addresses still bill | State and stop time (AWS `StateTransitionReason`), attached volumes and addresses; an Azure VM stopped but not deallocated still bills compute | Cold standby, licence-bound host, quarterly job |
| Load balancer | No healthy targets, or near-zero requests or flows over the window | `aws elbv2 describe-target-health`; `RequestCount` (application) or `ActiveFlowCount` (network); backend health on Google Cloud and Azure | Failover target behind DNS |
| IP address | Allocated, not associated | `aws ec2 describe-addresses` with no `AssociationId` (public IPv4 bills 0.005 USD per hour in use or idle, aws.amazon.com/vpc/pricing, accessed 2026-11-28); `gcloud compute addresses list --filter="status=RESERVED"`; Azure public IP with no `ipConfiguration` or NAT gateway | Allow-listed by partners or firewalls; a released address cannot be recovered |
| Snapshot or image | Older than the retention policy, source deleted, not referenced | `aws ec2 describe-snapshots --owner-ids self`, `describe-images --owners self`; launch templates, scaling groups, and backup plans that reference them | Backup under retention or legal hold; image used by a scaling group |
| Bucket or container | No objects, or no requests over the window | Daily storage metrics (S3 `BucketSizeBytes`, `NumberOfObjects`, which count noncurrent versions, delete markers, and incomplete multipart uploads) and request metrics, not object listing, which is charged per request | Static site, log sink, legal hold; a deleted global bucket name can be claimed by someone else |
| Instance or VM, low utilisation | CPU and network low over the window | p95 and maximum CPU, network out, memory where an agent reports it; Azure Advisor's shutdown rule (P95 of maximum CPU < 3% and outbound network < 2% over 7 days) is a provider heuristic, not a standard | Hot standby, burst-only workload, licence |
| Database | No connections over the window | Connection count, read and write IOPS | Disaster-recovery replica, month-end reporting |
| Other | NAT gateway or endpoint with no traffic, empty node pool, unused network interface | Bytes processed, node count, attachment | Shared by another account or VPC |

## Protective signals
Do not propose removal; ask the owner first when any applies: tags or names such as `dr`, `standby`, `backup`, `retain`, `legal-hold`; deletion protection on; resource in a disaster-recovery region or replication pair; referenced by a backup plan, DNS record, launch template, or infrastructure code (`managed-by`); created within the window; owner unknown.

## Confidence
| Level | Criteria |
|---|---|
| High | Unattached, unassociated, or zero traffic for the whole window; no references found; no protective signal |
| Medium | Low but non-zero use, a window shorter than agreed, or references not fully checked |
| Low | Only a provider recommendation, a possible seasonal pattern, or any protective signal |

## Procedure
1. **Scope** accounts, regions, resource types, window, and thresholds; label unagreed thresholds **Proposed:**.
2. **Inventory** from `cloud-inventory`.
3. **State pass** with free calls: attachment, association, state, age, references.
4. **Metric pass** for candidates only, batched within the approved request count.
5. **Reference check** with `resource-dependency-mapping`: DNS, load balancers, launch templates, backup plans, infrastructure code, other accounts.
6. **Cost** per candidate from billing (actual) or live prices (**Estimate:** with source, region, date).
7. **Confidence and risk** per candidate.
8. **Owner confirmation list** by owner, with the evidence each needs to decide.
9. **Staged proposal** per confirmed candidate: reversible step first (stop, detach, snapshot, move to a colder tier), a waiting period the owner agrees, then removal by an approved change; state the irreversible part.

## Output
| # | Resource (provider, account, region, id) | Type | Signal | Evidence (call or metric, window, time (local, UTC)) | Monthly cost | Confidence | Owner | Removal risk | Staged proposal | Irreversible part |
|---|---|---|---|---|---|---|---|---|---|---|

Then: totals by confidence and owner, items awaiting owner confirmation, coverage gaps, and open items with options and one Recommendation.

## Quality checklist
- [ ] Every candidate has state evidence and, for utilisation, the metric, statistic, window, and timestamp.
- [ ] The window covers a full business cycle or the shortfall is stated.
- [ ] Protective signals and references were checked for every candidate.
- [ ] Charged metric reads stayed within the approved request count.
- [ ] Every proposal has an owner, a reversible first step, and its irreversible part named.

## Pitfalls
- Removing the disaster-recovery standby or the quarter-end batch host because a 14-day window looked idle.
- Counting a snapshot's full size as saving: incremental snapshots share blocks, so deleting one can free far less.
- Releasing an allow-listed IP address or deleting a bucket whose name others can then claim.
