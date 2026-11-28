---
name: query-optimization
description: Make a slow query fast by measurement — EXPLAIN ANALYZE plans, the right indexes, N+1 fixes, keyset pagination, lock contention, and before-and-after timings. Use when a query, endpoint, or job is slow or times out, or before changing an index.
---

# Query optimization

## Rules
- No change without a target and a measurement on representative data volume and distribution. A plan on a 100-row development table says nothing about production. Take targets from the brief or SLO; use `performance-profiling` for the end-to-end picture.
- `EXPLAIN ANALYZE` executes the statement. For `INSERT`, `UPDATE`, `DELETE`, `MERGE`, and `CREATE TABLE AS`, run `BEGIN; EXPLAIN ANALYZE ...; ROLLBACK;`, and only on a local or disposable database. On a shared database, run plain `EXPLAIN` only, with approval.
- Set `statement_timeout` and `lock_timeout` on every investigation session, per session or role, never server-wide.
- Every index costs write time, storage, and memory. Add one for a named, measured query; drop one only with usage evidence over a full business cycle.
- Change one thing at a time and keep the plan before and after.
- PostgreSQL facts below were checked against the official documentation (current release 19) on 2026-11-28.

## Reading a plan (PostgreSQL)
Use `EXPLAIN (ANALYZE, BUFFERS)` and compare estimated rows with actual rows at every node.

| Signal | Likely cause | Typical fix |
|---|---|---|
| Estimated rows off from actual by 10× or more | Stale statistics, correlated columns, skew | `ANALYZE`; a higher statistics target for the column; `CREATE STATISTICS` for correlated columns |
| Sequential scan on a large table returning few rows | No usable index; a function or cast on the column | Index the predicate; an expression index (`lower(email)`); remove the cast |
| Nested loop with a high `loops` count on the inner side | Under-estimated outer rows, or no index on the inner join key | Fix statistics; index the join key |
| Sort or hash spilling to disk (external merge, `Batches` > 1) | Too many rows reach the node for `work_mem` | Filter earlier; an index that provides the order; raise `work_mem` for that query only |
| High `Heap Fetches` on an index-only scan | Visibility map out of date, or index not covering | `VACUUM`; a covering index |
| Many shared buffers read | Reading far more pages than rows returned | A narrower or partial index; partition pruning; fewer columns |

## Index types (PostgreSQL)
| Type | Helps | Does not help |
|---|---|---|
| B-tree (default) | `=`, ranges, `ORDER BY`, prefix `LIKE 'abc%'` with a suitable operator class; the only type for unique indexes | Suffix or infix search, containment |
| Hash | Equality only | Ranges, sorting, uniqueness |
| GIN | `jsonb` containment, arrays, full-text search, trigram search | Frequently updated scalar columns |
| GiST, SP-GiST | Ranges, geometry, nearest neighbour, exclusion constraints | Plain equality on scalars |
| BRIN | Very large append-mostly tables whose values follow physical order (event time) | Randomly ordered values |
| Partial (`WHERE ...`) | Queries that always filter to a small subset (`status = 'pending'`, `deleted_at IS NULL`) | Queries whose predicate does not imply the index predicate |
| Expression | Predicates on an expression (`lower(email)`) | Queries that use a different expression |
| Covering (`INCLUDE`) | Index-only scans returning the included columns (B-tree, GiST, SP-GiST) | Wide columns, which bloat the index |

Other engines support a different subset; check the engine's documentation.

## Composite index column order
1. Equality columns first (`tenant_id`, `status`), then the range or sort column (`created_at`).
2. A B-tree on `(a, b)` serves `a` and `a, b`. Do not rely on it for `b` alone; PostgreSQL 18 added skip scan for some such cases, but design for the leading column.
3. Match the `ORDER BY` direction and the pagination key, with a unique tie-breaker: `(tenant_id, created_at DESC, id DESC)`.
4. Drop indexes that are a leading prefix of another index on the same table, after checking usage.

## N+1 and over-fetching
- **Detect:** count queries per request in tests or traces; repeated identical statements with different parameters in the query log; a list endpoint whose query count grows with the page size.
- **Fix:** join or batch-load (`WHERE id = ANY($1)`), the ORM's eager loading, select only the needed columns, and bound every result set with `LIMIT`.
- **Guard:** a test that asserts the query count for each list path.

## Pagination
| Method | Cost per page | Use for |
|---|---|---|
| `OFFSET n LIMIT m` | Reads and discards `n` rows; pages shift when rows are inserted | Small, bounded admin lists |
| Keyset (seek) | Constant with a matching index | APIs, infinite scroll, batch jobs |

```sql
SELECT id, created_at, total
FROM invoice
WHERE tenant_id = $1
  AND (created_at, id) < ($2, $3)   -- last row of the previous page
ORDER BY created_at DESC, id DESC
LIMIT 50;
-- index: (tenant_id, created_at DESC, id DESC)
```
Engines without row-value comparison need the expanded form `created_at < $2 OR (created_at = $2 AND id < $3)`.

## Locks and long transactions
- Long transactions hold locks and stop `VACUUM` from removing dead rows. Keep transactions short; no network calls or user waits inside them.
- Find blockers read-only with `pg_stat_activity` (state, transaction start, wait event) and `pg_blocking_pids()`.
- Bound sessions with `statement_timeout`, `lock_timeout`, `idle_in_transaction_session_timeout`, and `transaction_timeout` (PostgreSQL 17+).
- Run bulk updates and deletes in key-ordered batches with a commit per batch, a pause, and replication lag watched.
- Hot rows (counters, balances) serialise writers: append and aggregate, or shard the counter. Work queues use `SELECT ... FOR UPDATE SKIP LOCKED`.
- Avoid deadlocks by taking row locks in one consistent order.

## Statistics
- Run `ANALYZE` after bulk loads; check autovacuum and autoanalyze recency and dead rows in `pg_stat_user_tables`.
- Rank candidate queries by total time in `pg_stat_statements` (calls × mean), not by the slowest single call.

## Procedure
1. **Target and evidence.** Normalised query text without literal personal data, calls per minute, current p95, target, source.
2. **Reproduce** on a local or disposable database with representative synthetic volume and distribution; never copy production rows.
3. **Baseline.** `EXPLAIN (ANALYZE, BUFFERS)` and timing over at least five runs (guidance); state warm or cold cache.
4. **Diagnose** with the plan table above.
5. **Fix one thing,** in this order of preference: query rewrite, statistics, index, schema change.
6. **Measure after** in the same environment; compare plans and timings; measure the write cost and size of any new index.
7. **Ship** a new index through a `CREATE INDEX CONCURRENTLY` migration with a down path, and add a regression guard (query-count test, plan assertion, or benchmark).

## Output
| Query | Calls/min | Before: p95, key plan node | Change | After: p95, key plan node | Index size and write cost | Evidence |
|---|---|---|---|---|---|---|

## Quality checklist
- [ ] Before and after are measured on representative data in the same environment, with plans attached.
- [ ] No `EXPLAIN ANALYZE` of a write ran outside a rolled-back transaction on a disposable database.
- [ ] Every new index serves a named query; redundant and unused indexes are listed with evidence.
- [ ] Client-facing lists are bounded and use keyset pagination on large tables.
- [ ] Investigation sessions had `statement_timeout` set.
- [ ] A regression guard protects the gain.

## Pitfalls
- Tuning on a tiny development dataset where every plan is a sequential scan.
- One new index per slow query until writes slow down, with none ever dropped.
- A transaction held open across an HTTP call, blocking `VACUUM` and other writers.
