---
name: data-retention
description: Implement a data retention schedule in the data layer — owner-set periods, legal holds, deletion across every copy, and evidence by counts. Use when designing retention or deletion, adding personal or regulated data, or handling erasure requests.
---

# Data retention

## Rules
- Prompts, traces, and embeddings are data classes too: `llm-observability`, `rag-design`.
- Retention periods, triggers, and legal holds come in writing from the records, legal, or privacy owner, with their source. Never invent or assume a period; a missing one is an open item with options.
- Keep data no longer than its purpose needs (storage limitation, a principle of most data protection laws). Examples: the GDPR storage-limitation principle (EU), the CCPA as amended by the CPRA (California), the LGPD (Brazil), the PDPA Retention Limitation Obligation (Singapore), the DPDP Act 2023 (India), and Law No. 27 of 2022 (Indonesia). The rules of each jurisdiction in scope, including minimum periods from tax, accounting, employment, and sector laws, come from `regulatory-mapping`, confirmed by the legal owner.
- A legal hold overrides every deletion job for the data it covers until the owner releases it in writing.
- Deletion covers every copy. A row deleted from the primary but kept in a search index, cache, export, or log is not deleted.
- Soft delete is not deletion. Pseudonymised data is still personal data under most data protection laws; only anonymous data falls outside them. Examples: GDPR Recital 26 (EU); the CCPA excludes only deidentified or aggregate information (California); the LGPD excludes anonymised data unless the anonymisation can be reversed (Brazil); the PDPC counts data as no longer retained only once it can no longer be associated with individuals (Singapore).
- Agents design, script, and test deletion on disposable databases. Runs against real systems are executed by the owner after approval, from a runbook.
- Prefer designs that make retention cheap: time partitions dropped whole, store-native TTLs and lifecycle rules, and per-subject or per-tenant encryption keys for copies that cannot be edited.

## Retention schedule
Periods are deliberately blank: fill each from the owner, with the source.

| Data class | Examples | Trigger | Period | Source | End-of-life action | Hold possible | Owner |
|---|---|---|---|---|---|---|---|
| Account and profile | Name, e-mail, phone | Account closure | From owner | | Delete or anonymise | Yes | |
| Financial records | Invoices, payments | End of fiscal year | From owner | Tax or accounting law | Archive, then delete | Yes | |
| Security and audit logs | Sign-ins, admin actions | Event date | From owner | Security policy | Delete | Yes | |
| Operational logs and traces | Request logs | Event date | From owner | | Delete | Rarely | |
| Analytics | Events, sessions | Event date | From owner | | Aggregate or anonymise | Rarely | |
| Backups | Full, incremental, archived WAL | Backup date | From owner | | Expire | Yes | |

## End-of-life actions
| Action | Effect | Use when | Caveat |
|---|---|---|---|
| Archive | Move to a restricted, read-only, cheaper store | A minimum period applies but reads are rare | Still personal data; retention and access controls still apply; restore path tested |
| Delete | Remove the data | Period over and no hold | Every copy; foreign key children; orphaned files |
| Anonymise | Remove every link to a person; keep aggregates | Statistics are still needed | Re-identification risk is judged with the privacy owner |
| Destroy key (crypto-shredding) | Data encrypted under a per-subject or per-tenant key becomes unreadable | Immutable copies: backups, WORM storage | Needs per-subject or per-tenant keys from the start; the legal owner confirms it counts as erasure |

## Copies inventory
| Copy | How deletion reaches it | Verification |
|---|---|---|
| Primary database | Partition drop, or a batched, idempotent, checkpointed deletion job | Rows past retention per class = 0 |
| Read replicas | Replication | Same count on a replica, lag measured |
| Backups and archived WAL | Expire on the backup retention schedule; put beyond use until then; re-apply the erasure log before using any restore | Backup retention ≤ the stated maximum; restore drills re-apply the log (`backup-restore`) |
| Caches | TTL or invalidation by key in the same job | Key lookup misses |
| Search indexes | Delete by document ID in the same job | Search by ID returns nothing |
| Warehouse, analytics, exports | Own retention job; anonymise before load where possible | Count past retention = 0 |
| Logs and traces | Do not log personal data; retention set on the log store | Sample search for identifiers |
| Object storage | Lifecycle rules; delete by key, including all versions in versioned buckets | Version listing |
| Queues, event streams, dead-letter queues | Topic retention; tombstones on compacted topics | Topic configuration |
| Processors and other recipients | Notify per contract or data processing agreement and the laws in scope (examples: GDPR recipient notification, EU; CCPA notice to service providers, contractors, and third parties, California; DPDP Act duty to make the processor erase, India) | Written confirmation recorded |

Example regulator guidance on erasure and backups: the UK ICO ("Right to erasure", ico.org.uk, accessed 2026-11-28 through search; under review) accepts that data in backups may remain until overwritten on schedule if put beyond use, and individuals are told how long. Check the guidance of each authority in scope.

## Subject erasure requests
1. **Intake** by the privacy owner, who verifies identity; agents never contact the subject.
2. **Exceptions and holds** checked with the legal owner; each law lists its own (examples: GDPR erasure exceptions such as a legal obligation or legal claims, EU; CCPA deletion exceptions such as a legal obligation, California; DPDP Act retention required by law, India).
3. **Locate** the subject's data by internal ID across the copies inventory, using a data map keyed by subject. Report counts per system, never the data.
4. **Execute** the prepared, approved job; record the erasure log entry: pseudonymous subject reference, date, scope, systems, executor role.
5. **Backups** stay beyond use until expiry; the erasure log is re-applied on any restore.
6. **Verify and respond** within the deadline the applicable law sets, from the privacy owner; deadlines differ by jurisdiction. Examples: GDPR, one month, extendable by two further months with notice and reasons (EU); CCPA, 45 days, extendable once by 45 days with notice in the first period (California); the LGPD leaves the deadline for deletion requests to regulation (Brazil).

Sources for the examples, all accessed 2026-11-28. GDPR Art. 5(1)(e), 12(3), 17(3), 19 and Recital 26 (gdpr-info.eu). CCPA, Civil Code 1798.100(a)(3), 1798.105(c)(1) and (d)(8), 1798.130(a)(2), 1798.140(v)(3), in the statute text effective 2025-01-01 (cppa.ca.gov/regulations/pdf/ccpa_statute.pdf); response times also on oag.ca.gov/privacy/ccpa. LGPD Art. 12, 16, 18 §5 (planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm). PDPA section 25 and para 18.14, Advisory Guidelines on Key Concepts in the PDPA, chapter 18, revised 2017-07-27 (pdpc.gov.sg). DPDP Act 2023 sections 8(7) and 12(3), Gazette text as published by MeitY (meity.gov.in/static/uploads/2024/06/2bf1f0e9f04e6fb4f8fef35e82c42aa5.pdf). Law No. 27 of 2022 Art. 16(2)(g) and 43(1), official text on JDIH BPK (peraturan.bpk.go.id/Details/229798/uu-no-27-tahun-2022).

## Procedure
1. **Classify** data per table, column, and store: personal, special category, financial, secret, operational.
2. **Schedule.** Fill the schedule table from the owner with sources; every gap is an open item.
3. **Mechanism** per class and copy: partition drop, deletion job, TTL, lifecycle rule, anonymisation, or key destruction; a legal-hold table checked by every job.
4. **Jobs.** Idempotent, batched by key, throttled, with a dry-run mode that reports counts only, `statement_timeout`, and logs of counts, never contents.
5. **Tests** on a disposable database: rows past retention removed, rows under hold kept, rows within retention kept, children handled, dry run changes nothing, rerun is a no-op.
6. **Verification.** A scheduled query per class counting rows past retention (expected 0), alerting on failure; results kept as audit evidence.
7. **Handover.** A runbook (`runbook-writing`) and schedule for the owner to approve and run against real systems.

## Output
The retention schedule above, then:

| Data class | Store or copy | Mechanism | Hold check | Verification query | Schedule | Owner |
|---|---|---|---|---|---|---|

## Quality checklist
- [ ] Every period, trigger, and hold rule has an owner and a source; none is invented.
- [ ] Every copy in the inventory has a deletion path and a verification.
- [ ] Every deletion job has a dry run, checks legal holds, is idempotent, batched, and throttled.
- [ ] Backup retention states the maximum time erased data persists, and restores re-apply the erasure log.
- [ ] Reports and logs carry counts, not personal data.

## Pitfalls
- Soft delete or pseudonymisation reported as deletion.
- Deleting from the primary while search indexes, caches, exports, and object storage keep the data.
- A restore from backup silently bringing erased subjects back.
