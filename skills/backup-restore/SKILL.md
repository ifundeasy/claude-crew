---
name: backup-restore
description: Design and prove database backups — RPO and RTO, backup types, point-in-time recovery, restore drills, and a restore runbook; real restores are prepared, never run. Use when designing or reviewing backups, preparing a restore, or planning a drill.
---

# Backup and restore

## Rules
- RPO and RTO come from the requirements or the service owner (`nfr-specification`); never set them yourself. A missing target is an open item with options and their cost.
- A backup is proven only by a timed, verified restore. Report backups without a recent drill as **unproven**.
- Backups are as sensitive as the database: encrypted in transit and at rest, with keys and delete rights held outside the production account and roles, so a compromised production credential cannot destroy them.
- Keep at least one copy off-site and one immutable or offline. The 3-2-1 rule (three copies, two media, one off-site) is guidance, from CISA ("Back Up Business Data", cisa.gov, accessed 2026-11-28); the NCSC adds that 3-2-1 does not require an offline copy, so keep one separately ("Offline backups in an online world", ncsc.gov.uk, accessed 2026-11-28).
- Replicas are not backups: a `DROP` or a bad `UPDATE` replicates in seconds.
- Backup retention follows the `data-retention` schedule and bounds how long erased data persists.
- Agents design, script, and test against disposable databases. Backup configuration changes, restores, and point-in-time recovery on real systems are runbooks handed to the owner through the orchestrator.

## Backup types
| Type | PostgreSQL | Gives | Limits |
|---|---|---|---|
| Logical dump | `pg_dump`; `pg_dumpall` for roles and tablespaces | Per-database or per-table restore; portable across major versions | Slow restore at size; consistent only to the dump's start; not usable for continuous archiving |
| Physical base backup | `pg_basebackup` | Fast whole-cluster restore | Whole cluster only; same major version |
| Continuous archiving (PITR) | Base backup plus archived WAL (`archive_command` or `archive_library`); recover to a time, named restore point, or transaction | RPO bounded by how often WAL is archived | Needs an unbroken WAL chain from the base backup; configuration files (`postgresql.conf`, `pg_hba.conf`) are not restored |
| Incremental | `pg_basebackup --incremental` with `pg_combinebackup` (PostgreSQL 17+) | Smaller, faster backups | Needs WAL summaries (`summarize_wal`); you must track which full and incremental backups each restore needs |
| Volume snapshot | Cloud or storage snapshot | Fast | Crash-consistent unless coordinated with the database; often in the same account and region |
| Managed service | Provider's automated backups and PITR | Low effort | Provider retention limits and behaviour on instance deletion; verify in the provider's documentation |

Other engines have equivalents, for example MySQL binary-log replay for point-in-time recovery; use the engine's documentation for the version in use. Sources: PostgreSQL documentation, chapter "Backup and Restore" and PostgreSQL 17 release notes (postgresql.org/docs, accessed 2026-11-28). SIEM clusters (Elasticsearch, OpenSearch, Wazuh indexer): snapshot specifics in `siem-operations`.

## RPO and RTO
| Measure | Determined by | Check |
|---|---|---|
| RPO (maximum data loss) | Gap between recoverable points: WAL archive frequency (`archive_timeout`), snapshot or dump interval | Archive lag and failed archives monitored and alerting below the RPO |
| RTO (maximum downtime) | Detection + decision + provisioning + data transfer + WAL replay + verification + traffic switch | Measured end to end in a drill, not as the restore command's runtime |

## Restore drill
A restore drill may run as a resilience experiment (`resilience-testing`); backup-age alerts follow `alerting-design`.
1. **Scope and cadence.** Per database; guidance: at least quarterly and after major version, size, or topology changes.
2. **Target environment.** Isolated and disposable, with outbound integrations disabled so restored data sends no e-mails, webhooks, or jobs; access restricted, because it holds production data.
3. **Restore points.** The latest backup and one point-in-time target.
4. **Execute the runbook verbatim,** timing each phase; record every deviation.
5. **Verify data.** Row counts per table against counts recorded at backup time, checksums of key tables, latest committed timestamp against the target, constraint validation, read-only application smoke tests, erasure log re-applied. For detection platforms, re-run the Critical and High battle tests on the restored copy (`detection-testing`).
6. **Record** achieved RPO and RTO against targets, issues, and runbook fixes.
7. **Dispose** of the restored copy through the owner's procedure.

## Monitoring
- Success or failure of every backup job, and the age of the last good backup.
- WAL archiving: failed count and last archived time (`pg_stat_archiver`).
- Backup size trend; a sudden drop can mean missing data.
- Drift in immutability, retention, and encryption settings of backup storage.
- Date of the last successful restore drill per database.

## Procedure
1. **Requirements.** RPO, RTO, retention per data class, residency, and encryption, each with its owner.
2. **Inventory.** Each database and store: size, change rate (WAL per day), current backups, storage location, last restore test.
3. **Design.** Backup types and schedule to meet RPO and RTO; storage (off-site, immutable or offline, encrypted); access roles; retention; monitoring; storage for backups and WAL sized with `system-sizing`.
4. **Gaps.** Compare current against required; each gap with options and one **Recommendation**.
5. **Scripts.** Backup, restore, and verification scripts, tested end to end and timed on a disposable database.
6. **Runbooks** (`runbook-writing`): full restore, point-in-time recovery to a given time, and single-table recovery from a logical dump, each with verification and the point of no return (promoting the restored database or switching traffic).
7. **Drill plan** and handover to the owner.

## Output
| Database | Size and change rate | RPO target / achieved | RTO target / achieved (drill date) | Types and schedule | Off-site, immutable, encrypted | Retention | Last restore test | Gap |
|---|---|---|---|---|---|---|---|---|

Followed by the gap list with options, the runbooks, and the drill plan.

## Quality checklist
- [ ] RPO and RTO targets have an owner; achieved values come from a timed drill.
- [ ] At least one copy is off-site and one is immutable or offline, with delete rights outside production.
- [ ] The WAL or log chain is continuous and archive failures alert.
- [ ] Restore runbooks have verification and a point of no return, and were tested on a disposable environment.
- [ ] Backup retention matches the retention schedule, and restores re-apply the erasure log.

## Pitfalls
- Counting replicas, or snapshots in the same account, as backups.
- Measuring RTO as the restore command's runtime, ignoring detection, provisioning, replay, and verification.
- A restore that succeeds but lacks roles, extensions, configuration, or the secret references the application needs to run.
