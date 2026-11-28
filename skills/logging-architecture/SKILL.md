---
name: logging-architecture
description: Design or review central security logging for a cloud estate — log archive, org-wide audit, flow, and DNS logs, immutability, retention, access separation, delivery monitoring. Use when creating or auditing audit logging or changing log routing.
---

# Logging architecture

## Rules
- Read-only assessment. Enabling a log source, changing a sink or trail, or setting retention is a change: draft it for `infrastructure-as-code`, never do it.
- Locking is irreversible: S3 Object Lock compliance mode cannot be shortened or removed by any user, including root; a locked Google Cloud log bucket cannot be unlocked or deleted; Cloud Storage Bucket Lock cannot be removed or reduced; an Azure locked time-based retention policy can be extended, never decreased. Lock only on the record owner's written decision on the period, as a separate step through the orchestrator.
- Retention comes from a documented requirement (law, regulation, contract, or policy) with its source and owner, through `data-retention` and `regulatory-mapping`. Without one, raise an open item with options; never invent a period. Platform defaults (Azure Activity log 90 days, new Google Cloud log buckets 30 days) are facts, not requirements.
- Never weaken: no draft disables a source, narrows a filter, adds an exclusion for security-relevant events, or shortens retention (non-negotiable N7 in `change-security-review`). A needed reduction goes to the control owner as a decision with options and an expiry.
- Check residency before centralising across countries; the AWS SRA requires verifying data export and residency requirements before multi-Region trails across countries.
- Logs hold personal data and sometimes leaked secrets. Assess from metadata (status, latest delivery time, object counts, configuration), not contents; any content query uses the narrowest window and fields.
- Severity: [severity-scale.md](../security-architecture-review/severity-scale.md).

## Target shape
```mermaid
flowchart LR
  subgraph workloads[Workload accounts and projects]
    cp[Control-plane audit logs]
    dp[Data-plane logs where required]
    net[Flow and DNS query logs]
  end
  idp[Identity provider sign-in and audit logs]
  subgraph archive[Log archive account or project]
    store[(Immutable store with dedicated key)]
  end
  subgraph tooling[Security tooling account or project]
    siem[Analytics and detection]
    hb[Delivery and heartbeat monitor]
  end
  cp --> store
  dp --> store
  net --> store
  idp --> store
  store -->|read-only query path| siem
  store -->|latest delivery time| hb
```

## Components
| Concern | Requirement | AWS | Google Cloud | Azure |
|---|---|---|---|---|
| Archive | Dedicated container, no workloads, few administrators; "Log storage in the Log Archive account MUST be immutable" (AWS SRA) | Log Archive account | Central logging project fed by aggregated sinks (enterprise foundations blueprint) | Dedicated platform logging subscription with storage and a Log Analytics workspace |
| Control plane | Every account, region, and project; member containers cannot turn it off | Multi-Region organisation trail with read and write management events; member accounts cannot modify it | Admin Activity and System Event logs are always written; organisation-level aggregated sink | Subscription-level diagnostic settings for the Activity log (management-group settings miss events without the `hierarchy` property); Activity log is not an authentication audit log |
| Data plane | Where data classification or a detection needs it | CloudTrail data events, charged per 100,000 events | Data Access audit logs, off by default except BigQuery, charged | Resource logs, not collected by default; diagnostic settings |
| Identity | Sign-in and directory changes | IAM Identity Center and console sign-in events in CloudTrail | Cloud Identity and Workspace audit logs | Entra sign-in and audit logs through diagnostic settings |
| Network flow | Subnets and interfaces holding sensitive tiers | VPC Flow Logs | VPC Flow Logs | VNet flow logs; NSG flow logs retire 2027-09-30 and no longer accept new configurations |
| DNS | Resolver queries from private networks | Route 53 Resolver query logging; logs unique queries only, not cache hits | Cloud DNS server policy with `--enable-logging` per network | DNS resolver policy (formerly DNS security policy), category `DnsResponse` to `DNSQueryLogs` |
| Immutability | Write once for the required period | S3 Object Lock, compliance mode, with versioning; governance mode yields to `s3:BypassGovernanceRetention` | Locked log bucket, or Cloud Storage Bucket Lock for exported files | Immutable blob storage, locked time-based retention |
| Encryption | Dedicated customer-managed key per archive; key loss is log loss (`key-management`) | SSE-KMS with a customer managed key (AWS SRA: SHOULD) | CMEK on log buckets and storage | Customer-managed key in Key Vault with purge protection |
| Integrity | Tampering detectable | Log file integrity validation: SHA-256 hashes, hourly digest signed with SHA-256 with RSA; `aws cloudtrail validate-logs` | No digest equivalent verified; rely on locked retention plus Admin Activity records of sink and bucket changes | Locked policy plus the container's policy audit log |
| Retention | From requirements, per log class; hot and archive tiers | S3 Lifecycle to archive classes after the hot period | Bucket retention 1 to 3,650 days | Log Analytics up to 12 years; storage lifecycle |

Sources, accessed 2026-11-28: docs.aws.amazon.com (AWS SRA "Log Archive account"; CloudTrail organisation trails, management events, log file validation; S3 Object Lock; Route 53 Resolver query logging), aws.amazon.com/cloudtrail/pricing, docs.cloud.google.com (Cloud Audit Logs; log routing; log buckets; Bucket Lock; Cloud DNS monitoring), learn.microsoft.com (Activity log; immutable blob storage; NSG flow logs; DNS resolver policy).

## Access separation
| Role | May | Must not |
|---|---|---|
| Writer (CloudTrail service, sink writer identity, diagnostic setting) | Write new entries to its own path | Read, delete, change retention, or use the key for anything but writing |
| Reader (security tooling, investigators) | Query through the logged read path | Write, delete, or change configuration |
| Archive administrator | Change configuration through reviewed code only | Delete within retention (the lock prevents it); read without a logged reason |
| Key administrator | Manage the key policy and rotation | Decrypt logs; schedule key deletion without the owner's approval |
| Workload containers | Produce logs | Stop, alter, or redirect organisation-level collection (guardrail) |

Prove each row from bucket, sink, and key policies with `iam-policy-review`. On AWS, the managed policy `AWSCloudTrail_FullAccess` can disable or reconfigure auditing; the AWS SRA requires it on the minimal set of approved principals.

## Delivery monitoring
SIEM-side ingestion, parsing, lag, and lifecycle of the analytics copy: `log-source-onboarding`, `siem-operations`.
- Heartbeat per source: newest entry time against the expected interval (CloudTrail delivers digests hourly); alert on silence through the detection owner.
- Delivery errors: `aws cloudtrail get-trail-status` (`IsLogging`, `LatestDeliveryTime`, `LatestDeliveryError`); organisation trails are created even when bucket, topic, or key validation fails. Google Cloud: the sink's export error metric and newest entry in the destination. Azure: `max(TimeGenerated)` per subscription in `AzureActivity`.
- Tamper alerts on: trail stop, delete, or selector change (`StopLogging`, `DeleteTrail`, `UpdateTrail`, `PutEventSelectors`); sink or log bucket update or delete; `Microsoft.Insights/diagnosticSettings/delete`; key disable, deletion scheduling, or policy change. Rules come from the detection owner; this skill names the events.

## Cost controls
- Estimate volume per log class and price it from the live pricing page with date; never invent prices.
- Levers that keep coverage: one free copy of management events per trail (additional copies are charged); data events scoped to the resources the requirement names; tiering and lifecycle; columnar formats; lower-cost log plans for high-volume, low-query tables.
- Not a lever: dropping security-relevant categories. Excluding AWS KMS events or read events, or Data Access logs for critical stores, removes evidence; it needs the control owner's decision.

## Procedure
1. **Requirements.** Sources the threat model and detections need; retention per log class with source and owner; residency; budget owner.
2. **Inventory** current sources per container and region: enabled, destination, filters and exclusions, retention, lock, key, last delivery.
3. **Coverage matrix** of log classes by container and region; every blank is a gap.
4. **Assess** components, access separation, and delivery monitoring; read policies, never contents.
5. **Score** gaps on the scale; design the target; draft code; estimate cost.
6. **Hand over** through `change-security-review`; each lock and each retention period is a separate, irreversible decision with options and one Recommendation.

## Output
| Log class | Source | Container | Region | Enabled | Destination | Retention (requirement, source) | Immutable | Key | Last delivery (local, UTC) | Status |
|---|---|---|---|---|---|---|---|---|---|---|

Then: findings (severity, R and I, evidence, owner, fix); access-separation table with evidence per row; target design and diagram; heartbeat and tamper alert list; volume and cost estimate with price source and date; decisions.

## Quality checklist
- [ ] Every container and enabled region has control-plane coverage or a gap row.
- [ ] Every retention period cites its requirement and owner; none is invented.
- [ ] Writers cannot delete, readers cannot change, and key administrators cannot decrypt, shown from policies.
- [ ] Immutability and integrity are verified from configuration, not assumed from design.
- [ ] Every source has a heartbeat with an expected interval and an alert route.
- [ ] Every lock is flagged as an irreversible, separate decision.

## Pitfalls
- Locking compliance-mode retention before the requirement is confirmed: it cannot be shortened, and the storage cost runs until expiry.
- Treating an organisation trail or sink that exists as one that delivers.
- Excluding "noisy" categories (read events, KMS events, Data Access logs, DNS) that hold the evidence an investigation needs.
