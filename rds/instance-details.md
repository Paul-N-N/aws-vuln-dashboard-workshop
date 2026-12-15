# RDS Instance: workshop-scratch-db

- Engine: PostgreSQL · Class: `db.t4g.micro` (smallest RDS class) · Storage: 20 GB
- Endpoint: `<RDS_ENDPOINT>` · Port: 5432 · Database: `scratchdb`
- Public accessibility: required **only** for connecting from your own
  machine; restrict the security group to your IP (`<your-ip>/32`).

## Console navigation

1. RDS Console → **Create database** → Standard create → PostgreSQL.
2. Free-tier template; identifier `workshop-scratch-db`; set master
   username/password (never commit the password).
3. Instance class: smallest burstable (e.g. `db.t4g.micro`).
4. Connectivity: allow public access if connecting directly; create/select
   a security group with inbound TCP 5432 from your IP only.
5. Database name `scratchdb`; backup retention 0 days for the workshop.
6. Connect: `psql -h <RDS_ENDPOINT> -U <master-user> -d scratchdb`
   then run `rds/scratch-db-schema.sql`.

> Gotcha: in psql, run `\c scratchdb` on its own line — everything after
> `\c` on the same line is parsed as connection parameters.

## The scratch-DB anti-pattern (what this table demonstrates)

Search features often need to join results that live in different systems
(e.g. a search index and a data lake). A scratch Postgres table becomes the
materialization point — fine at small scale, an outage factory unbounded:
no TTL + no creation limits → disk pressure → recurring incidents.
The fix demonstrated in `scratch-db-schema.sql`: rate-limit creation in
app code, TTL cleanup job, indexed lookups.
