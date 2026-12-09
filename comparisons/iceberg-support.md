# Iceberg support check

First collected and then re-read in full on 2026-12-09 (phase 2a). This collects documentation claims. It is not a measurement, and nothing here was tested against a running system.

Iceberg is the primary table format of the kit. The check asks: can each path expose and use Iceberg tables, and where are the write and governance limits?

| Path | Documented Iceberg support | Source | Status |
|---|---|---|---|
| A: On-prem K8s | Trino supports Iceberg table spec v1 and v2, v3 is experimental. Catalog options include REST. Spark row-level writes such as `MERGE INTO` need the Iceberg Spark extensions. | [S9], [S70] | Verified 2026-12-09 |
| B: Fabric / OneLake | Native Iceberg tables can be read and written through the OneLake Iceberg REST Catalog endpoint: the client writes files to OneLake and commits metadata through the catalog, with optimistic concurrency checks. Commits are not possible for table shortcuts or for the virtual Iceberg metadata generated for Delta tables, which is read-only for Iceberg clients. Iceberg namespaces map to one level (schemas). Delta to Iceberg conversion produces Iceberg V2 metadata, needs fewer than 5,000 source commits, and can take 5 seconds to 2 minutes per update. | [S45], [S40] | Verified 2026-12-09 |
| C: Databricks (Unity Catalog) | Through the Unity Catalog Iceberg REST Catalog: managed Iceberg is read and write; foreign Iceberg, managed Delta and external Delta (with Iceberg reads enabled) are read-only. Foreign Iceberg tables are not refreshed automatically, and credential vending is not supported for them. Tables with row filters or column masks cannot be accessed through the Iceberg REST catalog, except reads from external engines through cross-engine ABAC. | [S42], [S72] | Verified 2026-12-09 |
| D: AWS native | The Glue Iceberg REST endpoint supports the operations in the Apache Iceberg REST specification and both table spec v1 and v2, defaulting to v2. Redshift can read and write Iceberg tables. S3 Tables run maintenance such as compaction, snapshot management and unreferenced file removal. | [S43], [S29], [S71] | Verified 2026-12-09 |
| E: GCP native | The Iceberg REST catalog endpoint of the Lakehouse runtime catalog supports Iceberg V2 (GA) and V3 (preview); V1 tables are not supported until upgraded. Tables managed through this endpoint do not support fine-grained access control (row and column level security). Open source engines can read and write these tables; BigQuery can read them, and write (preview) when BigQuery DML is enabled on the table. Separately, Iceberg managed tables created from BigQuery can be read by several engines, but only BigQuery can write them. | [S44], [S68], [S28] | Verified 2026-12-09 |

## What changed after re-reading (2026-12-09)

- **Fabric, correction.** Phase 1 could be read as "Fabric cannot commit Iceberg". That is too broad. Native Iceberg tables in OneLake are writable through the Iceberg REST Catalog endpoint [S45]. The no-commit limit applies to virtual Iceberg metadata on Delta tables and to shortcuts.
- **GCP, rewording.** Phase 1 said "tables in the BigQuery catalog are exposed read-only to external engines". The current docs describe it per table type: Iceberg managed tables created from BigQuery are written only by BigQuery, while Iceberg tables in the Lakehouse runtime catalog are writable by open source engines [S68].
- **Databricks, new limit.** Row filters and column masks block Iceberg REST catalog access, except reads through cross-engine ABAC [S72].
- **Naming.** Google's docs now use "Lakehouse runtime catalog" and "Managed Service for Apache Spark" in the pages read [S68], [S69]. The kit uses those names alongside the older BigLake and Dataproc names.

## What stands out

All five paths can reach Iceberg, but not at the same level:

- Fabric writes native Iceberg through its catalog, but Delta tables presented as Iceberg are read-only for Iceberg clients [S45].
- On Databricks, only managed Iceberg is writable from outside, and governed tables (row filters, column masks) are closed to the Iceberg REST catalog apart from cross-engine ABAC reads [S42], [S72].
- On Google Cloud, Iceberg tables managed through the REST endpoint have no row or column level security [S44].

So "Iceberg works everywhere" holds for reading in most cases. Writing and governance differ per path, and fine-grained security and open Iceberg access pull against each other on at least two paths (C and E).

## Still to verify

(Lake Formation engine coverage on Iceberg was closed in phase 2b: reads with fine-grained permissions on Athena SQL, Redshift Spectrum and Spark on EMR, writes need full table access [S94].)


- Iceberg write behavior in practice on each path. Reason: no runs in this kit, documentation only.

Back to [README](../README.md). Sources: [../sources.md](../sources.md).
