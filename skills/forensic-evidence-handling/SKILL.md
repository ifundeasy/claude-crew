---
name: forensic-evidence-handling
description: Preserve digital evidence for legal or disciplinary use — order of volatility, hashed acquisition, a provenance register, chain of custody, sealed storage, legal holds. Use when logs, hosts, accounts, cloud resources, or messages may become evidence.
---

# Forensic evidence handling

## Rules
- Decide early, with legal and the incident commander (IC), whether evidence must support legal or disciplinary proceedings; then "a clearly defined chain of custody should be followed". "If it is unclear whether or not evidence needs to be preserved, by default it generally should be preserved" (NIST SP 800-86, 2006, section 3.1.2, csrc.nist.gov, accessed 2026-11-28). Incident data is evidence even when prosecution is unlikely (NIST SP 800-61 Rev. 3, RS.AN-07).
- Never alter or destroy evidence. Analyse copies only, and verify that original and copy hashes match.
- The responder plans, verifies, and records. Acquisition on a live or affected system is run by its owner or a forensic specialist with IC approval, using tools from protected media: "Don't trust the programs on the system" (RFC 3227, BCP 55, 2002, section 2.2, rfc-editor.org, accessed 2026-11-28). The responder never runs commands on an affected system.
- Do not shut down before volatile evidence is collected, avoid tools that change access times, and expect that disconnecting or filtering a host from the network may trigger dead-man switches that wipe evidence (RFC 3227 section 2.2). Only the IC overrides, with the reason recorded.
- Hash with SHA-256 per `source-provenance`; record MD5 or SHA-1 only to compare with a value a tool or publisher reports, never alone.
- One register: every item is a row in the `source-provenance` sources register with Type `evidence` and ID `EV-<incident>-<n>` (the evidence-reference prefix `threat-hunting` uses). The custody log per item is the only addition; never keep a second evidence list.
- Store sealed or encrypted, access restricted to named roles and logged, write-once (object lock or WORM) where available, never in a repository or a synced or shared drive. Keys and seal records sit with the evidence custodian; record key and seal IDs, never key material.
- Minimise personal data: collect what the incident questions need; working extracts are pseudonymised; full images stay in the sealed store.
- Retention and legal holds come in writing from legal; a hold overrides every deletion (`data-retention`). Dispose only on the owner's documented decision after holds are released, and record it.
- Secret values found in evidence are never printed or copied into notes; record the location and hand the credential to its owner for rotation (`secrets-management`).

## Order of volatility
Collect the most volatile first (RFC 3227 section 2.1), adjusted for what will be lost first here: a cloud audit log near its retention limit can expire before a disk changes.

| RFC 3227 order | Modern equivalents | Lost when |
|---|---|---|
| Registers, cache | Rarely collectable | Instantly |
| Routing table, ARP cache, process table, kernel statistics, memory | Memory image, processes, network connections, sessions, container runtime state | Reboot, power-off, container exit, scale-in |
| Temporary file systems | `/tmp`, tmpfs, container writable layer, function scratch space | Reboot, container removal |
| Disk | Disk image, volume snapshot | Re-imaging, overwrite, deletion, instance termination |
| Remote logging and monitoring data | SIEM, cloud audit, identity-provider, EDR, and application logs (`log-analysis`) | Retention expiry, rotation |
| Physical configuration, network topology | Cloud configuration and IAM state exports, infrastructure state, DNS and firewall configuration | The next change |
| Archival media | Backups and archives | Rotation |

## Acquisition
| Evidence | Method (run by owner or specialist) | Integrity record |
|---|---|---|
| Memory | Acquisition tool from protected media, before isolation or power-off | SHA-256 of the image; tool and version; operator role |
| Disk or volume | Write-blocked image, or cloud volume snapshot copied to the evidence account | SHA-256 of the image, or snapshot ID plus SHA-256 of any exported image |
| Logs | Bounded export of the window (`log-analysis`) | Query and its SHA-256; SHA-256 per file; row count |
| Cloud and identity state | Read-only export of configuration, IAM, sessions, and grants before any reset | SHA-256 per export; API calls and identity used |
| Mailboxes and chat | Administrator export or eDiscovery hold by the owner | Export ID and SHA-256 |
| Physical device | Photograph, tamper-evident bag and seal ID | Seal ID; condition |
| Screenshots and notes | Saved files referenced in the scribe log | SHA-256 |

Record each source's clock state and drift at collection (RFC 3227 section 3.2).

## Procedure
1. **Decide** with legal and the IC: formal chain of custody or not, retention, holds, privilege, and the sealed store and custodian role.
2. **Identify** sources from the incident scope and rank them by volatility and remaining retention.
3. **Plan** per item: what, owner role, tool and version, method, destination, and the order; get IC approval in one batch through the orchestrator.
4. **Acquire** (owner or specialist): time recorded in UTC and shown with local time beside it (custody log), operator role, original hash, copy hash.
5. **Verify** on receipt with `sha256sum -c`; register the `EV-` row; open the custody log ([custody-log-template.md](custody-log-template.md)).
6. **Seal** and store; record location, seal or encryption ID, and the access list.
7. **Analyse** working copies only; each derived file gets its own SHA-256 and its parent `EV-` ID; log each access.
8. **Transfer** only with a custody entry; the receiver verifies the hash.
9. **Retain and hold** per legal's written instruction, with review dates.
10. **Dispose** only on the owner's documented decision after holds are released; record method, date, decision reference, and the final hash check.

## Output
Register rows in `sources.md` (`source-provenance`) with Type `evidence`, plus one custody log per item from [custody-log-template.md](custody-log-template.md) and the acquisition plan with approvals.

## Quality checklist
- [ ] The formal-handling decision, retention, and holds are recorded with legal's reference.
- [ ] Collection followed volatility and remaining retention; any override is the IC's, with a reason.
- [ ] Every item has an `EV-` row, an original and copy SHA-256 that match, and a custody log with every transfer and access.
- [ ] Analysis used copies only; derived files reference their parent.
- [ ] Storage is sealed or encrypted, access-restricted, and logged; no key material or secret values in any record.
- [ ] Personal data in working extracts is minimised; disposal, if any, cites the owner's documented decision.

## Pitfalls
- Rebooting or reimaging "to stop the attack" and losing memory, sessions, and the attacker's tools.
- Copying evidence into chat, tickets, or the repository, where access is broad and not logged.
- A snapshot without a hash, a time, and an operator, so its integrity cannot be shown later.
