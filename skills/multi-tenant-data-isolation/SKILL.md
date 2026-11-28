---
name: multi-tenant-data-isolation
description: Isolate tenant data in a shared system — pick an isolation model, put the tenant key in every key and index, enforce scope in code and with PostgreSQL RLS, and prove it with leak tests. Use when designing a multi-tenant schema or adding RLS.
---

# Multi-tenant data isolation

## Rules
- Vector stores and retrieval filters need the same tenant isolation: `rag-design`.
- The tenant context comes from the authenticated identity on the server, never from a value the client controls.
- Enforce isolation in two layers: the data-access layer scopes every query, and the database enforces it (row-level security, separate schema or database, or grants).
- Every tenant-scoped table has a `NOT NULL` tenant key, and every key, unique constraint, foreign key, and index on it includes that key.
- A missing tenant context fails closed: an error or zero rows, never all rows.
- Cross-tenant work (support, billing, analytics) runs under a separate role and code path, and is audited.
- Every tenant-scoped table and query path has a leak test. Changes to the isolation model, policies, roles, or grants go to security review through the orchestrator.

## Isolation models
| Model | Isolation | Cost and operations | Fits |
|---|---|---|---|
| Database per tenant | Strongest; per-tenant backup, restore, keys, and residency | Highest; migrations and connections multiply by tenant count; cross-tenant reporting needs a pipeline | Few large or regulated tenants |
| Schema per tenant | Medium; namespace and grants, but a wrong `search_path` crosses tenants | Migrations per schema; catalog growth at thousands of schemas | Tens to hundreds of tenants |
| Shared tables with a tenant key | Depends on every query plus row-level security | Lowest; one migration; noisy neighbours; per-tenant restore and erasure need row-level tooling | Many small tenants |
| Hybrid | Shared for small tenants, dedicated for large | Two paths to build and test | Tiered plans |

Choose the cheapest model that meets the strictest tenant's contractual, residency, restore, and erasure requirements; record it with `decision-record`.

## Tenant key in the schema (shared tables)
```sql
CREATE TABLE invoice (
  tenant_id   uuid NOT NULL REFERENCES tenant (id),
  id          uuid NOT NULL DEFAULT uuidv7(),          -- PostgreSQL 18+
  customer_id uuid NOT NULL,
  number      text NOT NULL,
  CONSTRAINT invoice_pkey PRIMARY KEY (tenant_id, id),
  CONSTRAINT invoice_tenant_id_number_key UNIQUE (tenant_id, number),
  CONSTRAINT invoice_tenant_id_customer_id_fkey FOREIGN KEY (tenant_id, customer_id)
    REFERENCES customer (tenant_id, id)                -- a child cannot point at another tenant's parent
);
```
- Lead tenant-scoped indexes with `tenant_id`.
- Do not expose sequential IDs that reveal other tenants' volume.
- Mark global reference tables explicitly; the application role reads them only.
- Partition by tenant only for size or noisy-neighbour reasons; unique keys must then include the partition key.

## Row-level security (PostgreSQL)
```sql
ALTER TABLE invoice ENABLE ROW LEVEL SECURITY;
ALTER TABLE invoice FORCE ROW LEVEL SECURITY;
CREATE POLICY invoice_tenant_isolation ON invoice AS RESTRICTIVE
  USING      (tenant_id = current_setting('app.tenant_id')::uuid)
  WITH CHECK (tenant_id = current_setting('app.tenant_id')::uuid);
CREATE POLICY invoice_app_access ON invoice TO app_rw USING (true) WITH CHECK (true);

-- per transaction, from the authenticated identity:
BEGIN;
SELECT set_config('app.tenant_id', $1, true);   -- is_local = true: ends with the transaction
...
COMMIT;
```
A restrictive policy alone grants nothing; at least one permissive policy must also apply.

| Behaviour (PostgreSQL 19 docs, accessed 2026-11-28) | Consequence | Do |
|---|---|---|
| RLS enabled with no policy is default deny | Empty results, not errors | Test each role's expected row counts |
| Superusers and `BYPASSRLS` roles always bypass | An application connected as superuser sees every tenant | Application role: not superuser, `NOBYPASSRLS`, not the table owner |
| The table owner bypasses unless `FORCE ROW LEVEL SECURITY` | Migrations and application sharing one role means no isolation | Separate owner (migration) and application roles; force RLS |
| Permissive policies combine with `OR`, restrictive with `AND` | One extra permissive policy widens access | Tenant check as a restrictive policy; role rules permissive |
| `USING` alone implies the same `WITH CHECK` | Easy to miss when policies are split per command | State `WITH CHECK` so writes cannot move rows to another tenant |
| Unique, primary key, and foreign key checks bypass RLS | A unique violation reveals that another tenant holds a value | Tenant key in every unique constraint |
| `TRUNCATE` and `REFERENCES` are not subject to RLS | Whole-table operations ignore policies | Never grant them to the application role |
| Views use the owner's privileges and policies by default | A view owned by a bypassing role leaks | `WITH (security_invoker = true)` (PostgreSQL 15+) |
| `SECURITY DEFINER` functions run as their owner | They can bypass policies | Avoid; otherwise check the tenant inside and set `search_path` to trusted schemas with `pg_temp` last |
| `row_security = off` raises an error instead of filtering; `pg_dump` sets it | Backups by a non-bypassing role fail rather than silently miss rows | Run backups under a dedicated, restricted bypassing role |

Sources: postgresql.org/docs/current/ddl-rowsecurity.html, sql-createpolicy.html, sql-createview.html, sql-createfunction.html, runtime-config-client.html, functions-admin.html (accessed 2026-11-28).

**Connection pools.** `set_config(..., true)` (or `SET LOCAL`) lasts only for the current transaction. A session-level `SET` survives on a pooled connection into the next client's request; PgBouncer lists `SET`/`RESET` as never supported in transaction pooling (pgbouncer.org/features.html, accessed 2026-11-28). Set the context at the start of every transaction and test pool reuse.

**Other engines.** SQL Server (2016+) has row-level security through security policies with filter and block predicates; with a shared application login, set the tenant in `SESSION_CONTEXT` with `@read_only = 1` (learn.microsoft.com/sql/relational-databases/security/row-level-security, accessed 2026-11-28). Where an engine has no native row-level security, use a mandatory data-access layer, views, and grants, and weight the leak tests accordingly.

## Leak tests
Fixture: tenants A and B with rows in every tenant-scoped table, including identical natural values (same e-mail, same invoice number). Run as the application role, never as an owner or superuser, with tenant A's context:

| # | Check | Expected |
|---|---|---|
| 1 | List or count each table | Only A's rows; count equals A's fixture |
| 2 | Fetch B's row by primary key | Not found, with the same response as a nonexistent ID |
| 3 | Update or delete B's row | 0 rows affected |
| 4 | Insert a row with B's `tenant_id` | Rejected |
| 5 | Update A's row to B's `tenant_id` | Rejected |
| 6 | No tenant context set | Error or 0 rows |
| 7 | Two transactions on one pooled connection, A then B | The second sees only B |
| 8 | Search, exports, aggregates, background jobs, caches | Only A's data; cache keys include the tenant |

Add a catalog test in CI: every table with a `tenant_id` column has `relrowsecurity` and `relforcerowsecurity` set in `pg_class` and at least one policy, and the application role is neither superuser, `BYPASSRLS`, nor owner.

## Procedure
1. **Model.** Tenant count and size distribution, contractual, residency, restore, and erasure requirements; choose the model with options and one **Recommendation**.
2. **Inventory.** Classify every table as tenant-scoped, global, or cross-tenant; list every query path, including jobs, reports, exports, search indexes, caches, and object storage paths.
3. **Schema.** Apply the tenant-key rules (`schema-design`).
4. **Enforcement.** Data-access scoping plus row-level security or the model's equivalent; owner, application, and audited admin roles.
5. **Context.** Set per transaction from the authenticated identity; confirm the pool mode.
6. **Tests.** Leak tests and the catalog test, on a disposable database.
7. **Operations.** Per-tenant export, restore (`backup-restore`), and deletion (`data-retention`); per-role `statement_timeout` against noisy neighbours.

## Output
| Table | Class | Tenant key in PK, unique, FK, indexes | RLS enabled and forced | Policies | Leak tests |
|---|---|---|---|---|---|

## Quality checklist
- [ ] Every tenant-scoped table has a `NOT NULL` tenant key included in its keys, unique constraints, foreign keys, and indexes.
- [ ] Row-level security is enabled and forced, with explicit `WITH CHECK`, on every tenant-scoped table.
- [ ] The application role is not superuser, `BYPASSRLS`, or the table owner; views use `security_invoker`.
- [ ] Tenant context is transaction-scoped and a missing context fails closed.
- [ ] Leak tests 1–8 and the catalog test pass as the application role.

## Pitfalls
- The application connects as the table owner or a superuser, so row-level security silently does nothing.
- A session-level `SET app.tenant_id` under transaction pooling, so the next request runs as the previous tenant.
- Leak tests run as an owner or superuser and pass because policies are bypassed.
