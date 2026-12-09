# Evidence and gaps

## What my own earlier work covers

These are public repos by the same author. They are cited as method and single-node evidence, not as platform comparisons.

| Repo | What it measured | What it means here | Limit |
|---|---|---|---|
| [engine-bench](https://github.com/firfircelik/engine-bench) | DuckDB 2.0, Polars and Spark on one machine (8 vCPU, 15 GiB): 150M rows, 4.5 GiB RSS cap, 5 repetitions (10M) and 3 repetitions (50M, 150M), median | Engine choice is a separate decision from the platform, and failure modes under limited memory | One machine, synthetic schema |
| [pyspark-engine-swap-bench](https://github.com/firfircelik/pyspark-engine-swap-bench) | Spark 4.1.3 and 4.2.0, Comet 1.2.0, Sail 0.7.3, DuckDB 2.0.1: TPC-H SF30, 22 queries, 9 GiB cgroup limit, MinIO loopback, S3A classic and AAL, Iceberg and Delta jars | Method for object store latency, table format compatibility, correctness differences and a cost table | n=2 per cell, single node. Databricks Runtime, Photon, Fabric runtime and Fabric NEE not measured. Cost is open source Spark times list price |
| [polars-pi-limits-bench](https://github.com/firfircelik/polars-pi-limits-bench) | Polars 2.2.0 on a Raspberry Pi 5 (8 GB), TPC-H SF10 and SF100, cgroup memory limits, reproducible harness | Example of measurement discipline and documenting harness mistakes on constrained hardware | Edge device, only indirectly related to the platform question. 4 blocks missing because of a disk failure |
| [vector-api-bench](https://github.com/firfircelik/vector-api-bench) | pgvector, DuckDB VSS and LanceDB behind FastAPI, Go and Rust: 3x3 factorial, equal recall, open-loop load | Equal-recall and factorial design template for the AI readiness criterion | One Mac mini (8 GiB). Not a platform comparison |
| [pg-multixact-lab](https://github.com/firfircelik/pg-multixact-lab) | PostgreSQL 18.7 and 19: MultiXact member space growth, recovery, limits, pg_upgrade | Indirect failure mode example for when the catalog backend is a relational database (HMS, JDBC) | Not a platform comparison |

## Gaps

| What the kit needs | Existing repo | Status |
|---|---|---|
| Single node engine speed, correctness, memory cap | engine-bench, pyspark-engine-swap-bench | Covered (single node, limited n) |
| Object store latency effect | pyspark-engine-swap-bench | Partly (MinIO and toxiproxy, not real S3) |
| Delta and Iceberg support differences | pyspark-engine-swap-bench | Partly (jar compatibility). Documented per path in iceberg-support.md and D1 (phase 2a) |
| Cost table | pyspark-engine-swap-bench | Partly (list price multiplier, platform runtimes not measured) |
| Experiment method template | vector-api-bench, polars-pi-limits-bench | Covered |
| Multi-node Spark and Trino on Kubernetes | None | None. No run planned, documented capability comparison (D2) |
| Fabric, Databricks, AWS and GCP runtime performance | None | None. Documented capability comparison (D1, D2). A run only as an optional free-trial check |
| Capacity behavior (smoothing, throttling, autoscaling, queueing) | None | None. Compared from documentation (D2) |
| Governance policy consistency | None | None. Compared from documentation (D3) |
| Exit cost | None | None. Documented portability (D4, optional) |
| Energy and sustainability measurement | None | None. Parameter in TCO (tariff, PUE, carbon intensity) |

## Planned comparisons

| ID | Goal | Design | Status |
|---|---|---|---|
| D1 | Medallion pipeline capability per path | Path (5) x layer (3), with ingest, storage, catalog, engine, serving and governance per layer, plus Delta on non-Delta-native paths | Done at layer level from docs, 2026-12-09, see [../comparisons/D1-medallion.md](../comparisons/D1-medallion.md) |
| D2 | Capacity and concurrency behavior when a night ETL overlaps BI queries | Path (5) x behavior (bursting, smoothing, throttling or queueing, autoscaling, workload isolation) = 25 cells | Done from docs, 2026-12-09, see [../comparisons/D2-capacity.md](../comparisons/D2-capacity.md). On-prem node autoscaling and Databricks isolation still to verify. |
| D3 | Governance policy coverage | Path (5) x access method (Spark, SQL, BI) x policy type (table grant, column mask, row filter, tag based) = 60 cells | Done from docs, 2026-12-09: 24 Yes, 10 Partial, 0 No, 26 TBD, see [../comparisons/D3-governance.md](../comparisons/D3-governance.md). Enforcement not tested, stated as a limit. |
| D4 | Documented portability and exit | Per path, by object type (table data and format, catalog and policies, pipelines, egress and exit programs), instead of 80 pair cells | Done from docs, 2026-12-09, see [../comparisons/D4-portability.md](../comparisons/D4-portability.md). No run. Egress stays a parameter. |
| O1 | Free trial smoke check (not a prerequisite) | One size (SF10), one format, one repetition | Protocol written, not run: [o1-trial-check.md](o1-trial-check.md). Only if it costs nothing. Fabric trial capacity is 60 days [S4]. Databricks trial credits are valid 14 days; the amount is not stated [S61]. AWS Free Tier gives up to 200 USD to new customers [S25], Google Cloud free trial is 90 days and 300 USD [S37]. These target new accounts, and whether they apply to an existing account is to verify. If a trial turns paid, it is not run. |

## Honest status

Existing repos measure single-node engine behavior. Multi-node Kubernetes, and the Fabric, Databricks, AWS and GCP runtimes, capacity behavior and governance enforcement are not measured. Document-based comparison does not show behavior under real load.

## Phase 2a additions (2026-12-09)

- Open items re-checked against official docs (S46 to S72 added). Two phase 1 claims were corrected: Fabric does write native Iceberg through its catalog, and the GCP read-only statement applies to BigQuery-created Iceberg managed tables, not to all catalog tables.
- New documented limit: on Databricks, tables with row filters or column masks are closed to the Iceberg REST catalog except cross-engine ABAC reads [S72].
- 13 of 30 scores filled as documented capability (governance, lock-in, AI readiness). Cost, operations and performance stay TBD.
- TCO calculator built and tested with fake inputs. No real prices or customer values are in the repo.

## Phase 2b additions (2026-12-09)

- D2, D3 and D4 written from documentation (S73 to S110 added).
- Claims that changed or sharpened: Fabric OneLake RLS and CLS are enforced only on Delta and virtualized Iceberg tables, other table types are blocked, workspace Admin, Member and Contributor roles are not restricted, and third-party engines must be authorized (preview) or are blocked [S89], [S90]. Lake Formation fine-grained permissions are read-side, writers need full table access, Athena Spark and EMR on EKS are not supported, Redshift Spectrum has no native Delta support [S94]. BigQuery masking is enforced in the Storage Read API, subquery row policies are not [S95], [S33].
- Closed from docs: vector search on Fabric (Eventhouse) [S101] and AWS (S3 Vectors) [S102]; agent access on AWS (Bedrock Knowledge Bases over Redshift or Glue and Lake Formation) [S103], [S104] and GCP (BigQuery MCP server, data agents) [S105], [S106]; Spark writing Delta on Google Cloud through the Delta Lake component [S107]; Lake Formation engine coverage [S94]. AI readiness scores for Fabric and AWS moved from 3 to 4.
- Calculator: monthly growth projection (12, 24, 36 months), no default growth, with tests.
- Static tool with parity tests against the calculator; workshop material; article drafts. None of it is deployed or published.

## Still open

- Whether trial offers apply to existing accounts: not checked (O1 checks it on the day, if run).
- Kubernetes node autoscaling for path A, Databricks workload isolation patterns (D2).
- Azure general exit program on an official Microsoft page; export of Glue jobs, Redshift objects and BigQuery routines (D4).
- BI access paths for governance (Power BI on Databricks, Looker, AWS Quick) and Spark-side policies on path A (D3).
- Whether OneLake RLS and CLS filter native Iceberg tables written through the REST catalog (O1-B3).
- Cost, operations and performance scores: need customer inputs or measurements.
