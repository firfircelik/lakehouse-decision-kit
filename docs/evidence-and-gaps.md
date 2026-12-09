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
| Delta and Iceberg support differences | pyspark-engine-swap-bench | Partly (jar compatibility, no platform comparison) |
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
| D1 | Medallion pipeline capability per path | Path (5) x layer (3) x format (2) = 30 cells | Skeleton, see [../comparisons/D1-medallion.md](../comparisons/D1-medallion.md) |
| D2 | Capacity and concurrency behavior when a night ETL overlaps BI queries | Path (5) x behavior (bursting, smoothing, throttling or queueing, autoscaling, workload isolation) = 25 cells | Not started. Fabric smoothing and throttling docs exist [S3]. The Databricks autoscaling doc is to verify. |
| D3 | Governance policy coverage | Path (5) x access method (Spark, SQL, BI) x policy type (table grant, column mask, row filter, tag based) = 60 cells | Not started. Whether a policy is actually enforced is not verified, and will be written as a limit. |
| D4 | Documented portability (optional) | Source path x target path (5 x 4 = 20 directed pairs) x object type (table data, table format, pipeline, access policy) = 80 cells | Not started. No run. Egress price is a parameter. |
| O1 | Free trial smoke check (not a prerequisite) | One size (SF10), one format, one repetition | Only if it costs nothing. Fabric trial capacity is 60 days [S4]. Databricks trial credit amount and terms are unverified. AWS Free Tier gives up to 200 USD to new customers [S25], Google Cloud free trial is 90 days and 300 USD [S37]. These target new accounts, and whether they apply to an existing account is to verify. If a trial turns paid, it is not run. |

## Honest status

Existing repos measure single-node engine behavior. Multi-node Kubernetes, and the Fabric, Databricks, AWS and GCP runtimes, capacity behavior and governance enforcement are not measured. Document-based comparison does not show behavior under real load.
