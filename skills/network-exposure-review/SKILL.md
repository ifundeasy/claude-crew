---
name: network-exposure-review
description: Review read-only what a cloud estate exposes to the internet — public endpoints, firewall rules open to the world, WAF coverage, and egress, each with owner, severity, and fix. Use for attack-surface reviews, exposure changes, or unowned endpoints.
---

# Network exposure review

## Rules
- Read-only and passive: configuration from list and describe calls, traffic only from flow and access logs that already exist. Never scan, probe, or connect to an endpoint or port; active testing needs separate authorisation and rules of engagement (`pentest-scoping`).
- Reuse, do not rebuild: resources from `cloud-inventory` (same schema and scope line); DNS, load balancer, network path, network permission, and cross-account edges from the edge-sources table in `resource-dependency-mapping`.
- An exposure is a path: a public address or endpoint, a route to the internet, and an allow at every layer (network ACL, security group or firewall rule, load balancer listener, service policy). Mark each path verified or inferred. An open rule with no public path is still a finding, with lower reachability.
- Configuration cannot show everything: partner allow-lists, hard-coded endpoints, and DNS records left pointing at released addresses or deleted resources (takeover risk). Record these as open items.
- Analyzers that charge per request run only with the orchestrator's approval and an expected count: AWS Network Access Analyzer is charged per network interface analysed (docs.aws.amazon.com, accessed 2026-11-28). Prefer free findings first: IAM Access Analyzer external access, Security Hub CSPM, Security Command Center, Defender for Cloud.
- Every intended exposure carries a justification, an owner team, the data class behind it, its edge controls (TLS, authentication, WAF, rate limits, logging), and an expiry if temporary.
- Non-negotiable: an administrative or data-store port reachable from the internet, and public read or write on non-public data, fail N2 and N3 of `change-security-review`. Severity: [severity-scale.md](../security-architecture-review/severity-scale.md).

## Exposure sources
| Surface | AWS | Google Cloud | Azure |
|---|---|---|---|
| Public DNS | Route 53 public hosted zones | Cloud DNS public zones | Azure DNS zones |
| Load balancers and edges | Load balancers with scheme `internet-facing`; API Gateway; CloudFront | Forwarding rules with an external load-balancing scheme; API Gateway | Public load balancers, Application Gateway, Front Door, API Management |
| Compute addresses | Public IPv4 and Elastic IPs; IPv6 addresses are globally routable | External IPs in instance access configs; IPv6 | Public IP resources on network interfaces |
| Function and service URLs | Lambda function URLs with `AuthType` `NONE` | Cloud Run with `allUsers` as invoker and ingress `all` | App Service and Functions with public access |
| Data services | Public bucket policies, ACLs, and access points; public EBS or RDS snapshots and AMIs; RDS `PubliclyAccessible` | Buckets granting `allUsers`; Cloud SQL public IP with broad authorised networks | Storage `allowBlobPublicAccess`; PaaS `publicNetworkAccess` enabled |
| Cluster control planes | EKS public endpoint and its CIDRs | GKE public endpoint and authorised networks | AKS API server without private cluster or authorised IP ranges |
| Rules | Security groups and network ACLs | VPC firewall rules and policies; the default network adds `default-allow-ssh` and `default-allow-rdp` from `0.0.0.0/0` | Network security group rules with source `*`, `Internet`, or `0.0.0.0/0` |

## Management and data-store ports
Common defaults (IANA and vendor documentation); match the service actually listening, not only the number.

| Class | Ports (TCP unless stated) |
|---|---|
| Any | All ports or all protocols in one rule |
| Remote shell and desktop | 22 SSH, 23 Telnet, 445 SMB, 3389 RDP, 5900 VNC, 5985 and 5986 WinRM |
| Databases and caches | 1433 SQL Server, 1521 Oracle, 3306 MySQL, 5432 PostgreSQL, 6379 Redis, 9042 Cassandra, 9200 Elasticsearch and OpenSearch, 11211 Memcached, 27017 MongoDB |
| Cluster and container control | 2375 and 2376 Docker API, 2379 and 2380 etcd, 6443 Kubernetes API, 10250 kubelet |

## Safer patterns
| Need | AWS | Google Cloud | Azure |
|---|---|---|---|
| Administrative access without open ports | Systems Manager Session Manager; EC2 Instance Connect Endpoint | IAP TCP forwarding, firewall allowing only `35.235.240.0/20` (IPv6 `2600:2d00:1:7::/64`), no external IP needed | Azure Bastion; just-in-time VM access (Defender for Servers Plan 2) |
| Private data access | VPC endpoints and PrivateLink | Private Service Connect; private IP | Private endpoints with public network access disabled |
| Public web entry | CloudFront with AWS WAF; origin accepts only the CDN | Cloud CDN with Cloud Armor | Front Door with WAF |
| Account-wide prevention | VPC Block Public Access; S3 Block Public Access at organisation level | `compute.managed.vmExternalIpAccess`, `storage.publicAccessPrevention`, `sql.restrictPublicIp`, `compute.skipDefaultNetworkCreation` | Azure Policy denying public IPs and public network access |
| Egress control | NAT with AWS Network Firewall; Route 53 Resolver DNS Firewall | Cloud NAT; egress deny rules (the implied rule allows all egress) | Azure Firewall; outbound NSG rules; DNS resolver policy |

Sources, accessed 2026-11-28: docs.cloud.google.com (VPC firewall rules; IAP TCP forwarding; organisation policy constraints), learn.microsoft.com (Defender for Cloud just-in-time access), docs.aws.amazon.com (VPC Block Public Access; Network Access Analyzer; IAM Access Analyzer resource types). Baseline guardrails behind the last two rows: `cloud-security-baseline`.

## Procedure
1. **Scope and inventory** with `cloud-inventory`: accounts, enabled regions, the surfaces above, UTC times, coverage gaps.
2. **Public surface.** List every resource with a public address, scheme, URL, or policy; join public DNS records to their targets with the edge sources; flag records whose target is not in the inventory.
3. **Open rules.** List every ingress rule whose source is `0.0.0.0/0`, `::/0`, `*`, or `Internet`; resolve each to the resources it is attached to.
4. **Paths.** For each resource and port, confirm route, rules, and listener from configuration; mark verified or inferred.
5. **Evidence of use.** From existing flow and access logs over a stated window: source spread, ports hit, volume. Never enable logging yourself.
6. **Classify** each exposure: intended (justification, owner, data class, edge controls), unintended, or unknown owner. For intended web exposure, check CDN and WAF coverage and that the origin refuses direct traffic.
7. **Egress.** Default allow-all egress from tiers holding sensitive data, and missing DNS filtering, are findings.
8. **Score and fix.** Each exposure gets a severity, the safer pattern, a code fix (`infrastructure-as-code`), a rollback, and an expiry when temporary.
9. **Hand over** fixes for an independent `change-security-review` (exposure row); unknown owners and suspected takeovers go to the orchestrator at once.

## Output
Scope line: accounts, regions, identity (name only), collection start and end (local and UTC, `operating-principles` §9), calls with counts, gaps.

| # | Resource (ID) | Account, region | Surface | Address or hostname | Ports and protocols | Source range | Path (verified or inferred, evidence) | CDN and WAF | Data class | Owner | Justification | Severity (R, I) | Fix | Expiry |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

Then: counts by surface and severity, open-rule list, egress findings, DNS records without targets, and decisions with options and one Recommendation.

## Quality checklist
- [ ] Every account and enabled region was covered, or the gap is listed.
- [ ] Every rule open to `0.0.0.0/0`, `::/0`, `*`, or `Internet` is in the register, IPv6 included.
- [ ] Every exposure has a path marked verified or inferred with its evidence.
- [ ] Every intended exposure has an owner, justification, data class, and edge controls; every unintended one has a fix.
- [ ] Nothing was scanned, probed, or connected to.

## Pitfalls
- Checking IPv4 only, while `::/0` rules and global IPv6 addresses expose the same hosts.
- Calling a resource private because it has no public IP, while a load balancer, function URL, or public endpoint fronts it.
- Protecting the CDN while the origin still accepts traffic from anywhere.
