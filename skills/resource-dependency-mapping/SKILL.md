---
name: resource-dependency-mapping
description: Map cloud resources to the services and owners using them from read-only config and traffic evidence, with a Mermaid dependency graph and blast-radius table. Use before removing, resizing, or migrating resources, or when owner or impact is unknown.
---

# Resource dependency mapping

## Rules
- Read-only: configuration from list and describe calls; traffic only from flow logs, access logs, and metrics that already exist. Enabling flow or audit logs is a change with a cost; request it. Never connect to hosts or read data in data stores; map a data store by endpoint, network path, and permissions, not contents.
- Label every edge by evidence:

  | Label | Evidence | Drawn as |
  |---|---|---|
  | Observed: configuration | An attribute of one resource names the other (target group member, record value, rule source, event source mapping) | `-->` |
  | Observed: traffic | Flow logs, load balancer or queue metrics, audit logs show use in the window | `-->` with the window in the label |
  | Inferred | Naming, tags, shared subnet, or an IAM permission without logged use | `-.->` with `inferred:` and the reason in the label |

- An IAM permission is a possible dependency, not a used one; it stays inferred until audit logs show calls. Configuration does not show who calls a public endpoint; partners, scripts, and other accounts can depend on it unseen.
- Never take a connection string or environment variable value as evidence; use the resource references, rules, and logs instead.
- Record owners as teams or roles, never as named people.

## Edge sources
This table is also reused by `network-exposure-review`; declared edges are the allow-list for network-flow diffs in `anomaly-baselining`.
| Dependency | AWS | Google Cloud | Azure |
|---|---|---|---|
| DNS → endpoint | Route 53 record sets (alias targets) | Cloud DNS record sets | Azure DNS record sets |
| Load balancer → target | `aws elbv2 describe-target-groups`, `describe-target-health` | Backend services, instance groups, NEGs | Backend pools, health probes |
| Network path | Route tables, VPC peering, Transit Gateway attachments, NAT gateways, VPC endpoints | Routes, VPC peering, Shared VPC, Cloud NAT, Private Service Connect | Route tables, VNet peering, NAT gateway, private endpoints |
| Network permission | Security groups referencing other security groups; network ACLs | Firewall rules and policies by tag or service account | Network security groups, application security groups |
| Identity | Instance profiles, task and function execution roles, role trust policies | Service accounts attached to resources, IAM bindings | Managed identities, role assignments |
| Messaging and events | Event source mappings, SNS subscriptions, EventBridge rules and targets | Pub/Sub subscriptions, Eventarc triggers | Service Bus and Event Grid subscriptions |
| Cross-account | Resource policies, shared resources (RAM), peering | Shared VPC host and service projects, cross-project bindings | Cross-tenant and cross-subscription peering, role assignments |
| Traffic and usage | VPC Flow Logs, load balancer and queue metrics, CloudTrail | VPC Flow Logs, Cloud Audit Logs, metrics | NSG or VNet flow logs, Activity Log, metrics |

## Procedure
1. **Scope.** Seed resources or a named service, depth (**Proposed:** two hops), accounts and regions, traffic window.
2. **Inventory** the nodes with `cloud-inventory`.
3. **Collect edges** from the table; record call and UTC timestamp per edge.
4. **Add traffic evidence** where logs or metrics exist; mark configured edges with no traffic in the window.
5. **Assign** each node to a service and owner (tags, account map, infrastructure code, naming); unknown owners become open items.
6. **Draw** one Mermaid `flowchart LR` per service or account, at most about 40 nodes each, subgraphs for services, observed edges solid, inferred edges dotted and labelled. Plain Mermaid only.
7. **Blast radius** for each resource the brief targets: direct and transitive dependants, services and owners affected, single points of failure, data at risk, recovery path.
8. **Validate** with owners; record contradictions and unseen consumers they name.

Example:

```mermaid
flowchart LR
  subgraph checkout
    dns[DNS shop.example.com] --> alb[ALB checkout-prd]
    alb --> api[ASG checkout-api]
    api --> db[(RDS checkout-db)]
    api -->|traffic 30 days| q[[SQS orders]]
  end
  subgraph fulfilment
    worker[Lambda order-worker]
  end
  q --> worker
  worker -.->|inferred: IAM allows s3 write| bucket[(S3 invoices)]
```

## Output
1. Scope line: seeds, depth, accounts, regions, traffic window, collection time (local and UTC, `operating-principles` §9).
2. Graph per service, with a legend line: solid = observed, dotted = inferred.
3. Edge list: from | to | type | label (observed configuration, observed traffic, inferred) | evidence (call or log, time (local, UTC)).
4. Blast radius:

   | Resource | Direct dependants | Transitive dependants | Services and owners | Single point of failure | Data at risk | Recovery path | Evidence |
   |---|---|---|---|---|---|---|---|

5. Unknown owners, unseen-consumer risks, and open items with options and one Recommendation.

## Quality checklist
- [ ] Every edge has an evidence label and a source with a timestamp; inferred edges are dotted and say why.
- [ ] Cross-account, DNS, and event-driven edges were checked, not only network paths.
- [ ] Every node has a service and owner, or is listed as unknown.
- [ ] Each targeted resource has a blast-radius row with its recovery path.
- [ ] Graphs are plain Mermaid, split so each stays readable.

## Pitfalls
- Treating an IAM permission or a shared subnet as a dependency, or missing a real one held in another account.
- Missing consumers configuration cannot show: partners allow-listing an address, hard-coded endpoints, jobs outside the estate, cached DNS.
- One graph of the whole estate that nobody can read; the blast-radius table is the decision artifact.
