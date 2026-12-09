# D1: Medallion pipeline, documented capability comparison

**Status: phase 2a, layer level filled from official docs (read 2026-12-09).** Nothing here was run. Every claim points to a source in [../sources.md](../sources.md). Where a vendor doc does not describe a step, the cell says so instead of guessing.

## Goal

For a Bronze, Silver and Gold pipeline, record how each path typically builds each layer according to its own documentation: ingest, storage and format, catalog, transform engine, serving and BI, governance hooks. Then list the trade-offs and failure modes the docs themselves state.

Single-node open source results (engine-bench, pyspark-engine-swap-bench) are kept out of this file. They are not platform results.

## Shared definition of the layers

The vendors use close to the same definitions:

- **Bronze (raw):** data as it arrived, kept as the source of truth, appended over time, used to reprocess and audit, not meant for analysts [S62], [S47].
- **Silver (cleaned, enriched):** errors fixed, formats standardized, duplicates removed, records validated [S62], [S47].
- **Gold (curated):** modelled and aggregated for reports, dashboards and ML [S62], [S47].

AWS Prescriptive Guidance uses the names raw, stage and analytics [S65]. Treating those as Bronze, Silver and Gold is this kit's mapping, not AWS wording. Google's Lakehouse docs use Bronze, Silver and Gold directly [S68].

## A: On-prem Kubernetes open lakehouse

There is no single vendor doc for this path, so each cell cites the component docs. The ingest tool is the customer's choice.

| Step | Bronze | Silver | Gold |
|---|---|---|---|
| Ingest | Customer's choice (not covered by the sources read) | n/a | n/a |
| Storage and format | Ceph RGW buckets through the S3 API [S38]; Iceberg tables [S11] | Iceberg | Iceberg |
| Catalog | Iceberg REST catalog, or HMS, Glue, JDBC, Nessie as Trino supports them [S9] | same | same |
| Transform engine | Spark on Kubernetes [S8] | Spark; row-level `MERGE INTO` and deletes need the Iceberg Spark extensions [S70] | Spark or Trino [S9] |
| Serving and BI | n/a | n/a | Trino [S9]; BI connection to measure |
| Governance hooks | Policy engine is the customer's choice; Unity Catalog OSS is one Apache-2.0 option [S14] | same | same |

Trade-offs and failure modes from the docs:

- The recommended Rook object store setup needs at least 3 OSDs on different nodes [S38]. A small cluster cannot meet that.
- MinIO OSS is archived [S10], so a reference design built on it rests on an unmaintained part.
- Trino's Iceberg v3 support is experimental [S9]. Keep tables on v2 unless v3 is required.
- SCD-style upserts in Silver depend on the Iceberg Spark extensions being configured [S70].

## B: Microsoft Fabric

| Step | Bronze | Silver | Gold |
|---|---|---|---|
| Ingest | Keep the original format; for data already in OneLake, ADLS Gen2, Amazon S3 or Google storage, create a shortcut instead of copying [S47] | n/a | n/a |
| Storage and format | Lakehouse in OneLake, Files or Tables area, original format, Parquet or Delta [S47] | Delta tables recommended [S47] | Delta tables; pattern 2 uses a warehouse for Gold [S47] |
| Catalog | OneLake; Delta and Iceberg visible to each other through metadata virtualization [S40] | same | same |
| Transform engine | Spark and other Fabric engines, which write Delta by default [S47] | Materialized lake views: SQL-defined transforms with dependency handling, data quality rules and automatic refresh choice [S47] | Materialized lake views or warehouse [S47] |
| Serving and BI | n/a | n/a | Business users query the SQL analytics endpoint (pattern 1) or the warehouse endpoint (pattern 2) [S47]; Power BI Direct Lake over Delta tables [S46] |
| Governance hooks | One workspace per layer is recommended for layer-level control [S47]; OneLake security roles down to row and column, same rule in SQL, Spark and Power BI [S2] | same | same; domains for a data mesh setup [S47] |

Trade-offs and failure modes from the docs:

- Format conversion between Delta and Iceberg needs fewer than 5,000 source commits, takes 5 seconds to 2 minutes, and updates more frequent than every 2 minutes can give an inconsistent view [S40].
- Delta tables exposed as Iceberg are read-only for Iceberg clients [S45]. Silver and Gold written as Delta cannot be updated by an Iceberg engine.
- Many small files degrade performance; target file sizes are 128 MB to 1 GB depending on table size and layer [S47].
- Direct Lake on SQL analytics endpoints can fall back to DirectQuery; Direct Lake on OneLake does not fall back [S46].

## C: Databricks

| Step | Bronze | Silver | Gold |
|---|---|---|---|
| Ingest | Streaming and batch from cloud object storage, message buses such as Kafka or Kinesis, and federated systems; streaming tables, continuous or triggered by schedule or file arrival [S62] | n/a | n/a |
| Storage and format | Managed tables in a managed storage location on the metastore, catalog or schema, inside the customer's external location [S54], [S55]; default storage on serverless workspaces [S53]. Delta native, managed Iceberg also supported [S42] | same | same |
| Catalog | Unity Catalog; the medallion example puts each layer in its own schema of one catalog [S62] | same | same |
| Transform engine | Lakeflow pipelines or Structured Streaming notebooks orchestrated by Lakeflow Jobs [S62], [S57] | Cleaning and validation, dropping nulls, quarantining invalid records [S62] | Dimensional modelling and materialized views for aggregates [S62] |
| Serving and BI | n/a | Data scientists and analysts may use Silver [S62] | SQL warehouses [S58]; Power BI through Desktop and Partner Connect [S59] |
| Governance hooks | Unity Catalog access control, audit, lineage [S6] | Row filters and column masks, table level or ABAC [S72] | same |

Trade-offs and failure modes from the docs:

- Continuous ingestion costs more and gives lower latency; triggered ingestion costs less with higher latency [S62].
- Bronze is not meant for analysts and data scientists [S62]. Giving BI direct access to it breaks the pattern.
- Compute autoscaling has limits scaling down Structured Streaming; the docs recommend Lakeflow pipelines with enhanced autoscaling for streaming [S56].
- Tables with row filters or column masks cannot be read through the Iceberg REST catalog except via cross-engine ABAC [S72]. Governing Silver and Gold closes them to most external Iceberg engines.

## D: AWS native

| Step | Bronze | Silver | Gold |
|---|---|---|---|
| Ingest | Raw layer in its own S3 bucket, original format, versioning on; a landing zone bucket first if sensitive data must be masked [S65] | n/a | n/a |
| Storage and format | S3 bucket per layer [S65]; Iceberg on S3 or S3 Tables [S29], [S27] | Iceberg; AWS guidance example uses Parquet [S65] | Iceberg or Parquet, consumption-ready [S65] |
| Catalog | Glue Data Catalog [S65]; Glue Iceberg REST endpoint [S43] | same | same |
| Transform engine | n/a | Glue job reads raw, validates, writes stage and registers metadata in the Glue Data Catalog [S65]; EMR with S3 Tables from 7.5 [S30] | Glue, EMR or Redshift writing Iceberg [S29] |
| Serving and BI | n/a | n/a | Athena [S19], Redshift [S29]; AWS Quick datasets from Athena [S64] |
| Governance hooks | Lake Formation data filters for row, column and cell level security [S31] | same | same |

Trade-offs and failure modes from the docs:

- Lake Formation filters apply to reads only [S31]. They do not restrict writes.
- In Glue 5.0 and later, Lake Formation fine-grained access supports only Hive and Iceberg tables [S32]. A Delta layer loses it there.
- Athena reads Delta only: no writes, no time travel, Glue-registered tables only [S49]. Delta is a weaker choice on this path than Iceberg.
- S3 Tables compaction is on by default and adds a charge [S27].
- Separate buckets per layer are recommended because archiving, versioning, access and encryption needs differ per layer [S65].

## E: GCP native

| Step | Bronze | Silver | Gold |
|---|---|---|---|
| Ingest | Raw data in open formats such as Iceberg on Cloud Storage [S68]; streaming through Spark, Kafka, Dataflow or the BigQuery Storage Write API [S68] | n/a | n/a |
| Storage and format | Iceberg tables in the Lakehouse runtime catalog, data in Cloud Storage [S68] | Iceberg | Iceberg, or BigQuery tables [S68] |
| Catalog | Lakehouse runtime catalog through the Iceberg REST endpoint [S44], [S68] | same | same |
| Transform engine | Managed Service for Apache Spark writing Iceberg with the `writeTo` API [S69] | Spark; BigQuery DML on catalog tables is preview [S68] | Spark or BigQuery [S68] |
| Serving and BI | n/a | n/a | BigQuery often serves Gold [S68]; Looker BigQuery connection [S67] |
| Governance hooks | Knowledge Catalog lineage [S35] | BigQuery row and column level security on BigQuery-managed tables [S33], [S34] | same |

Trade-offs and failure modes from the docs:

- Tables managed through the Iceberg REST endpoint have no row or column level security [S44]. Fine-grained security pushes Gold toward BigQuery-managed tables.
- Iceberg managed tables created from BigQuery can only be written by BigQuery [S68]. Open engines become readers.
- Iceberg V1 tables are not supported until upgraded [S44].
- Modifying BigLake Iceberg files outside BigQuery can cause data loss [S28].
- Writes to the catalog should use `writeTo` with the current catalog set and the namespace created first [S69].

## Delta on the non-Delta-native paths

| Path | Delta support (documented) | Source |
|---|---|---|
| A | Delta Lake is Apache-2.0 [S12]; engine support depends on the components picked | [S12] |
| D | Athena: read only. Glue ETL: read and write. EMR 6.9.0 and later | [S49], [S50], [S51] |
| E | BigQuery: Delta Lake as BigLake external tables with RLS, CLS and masking; no V2 checkpoints, no CDC, no schema change from BigQuery. Spark reads and writes Delta through the optional Delta Lake component, which does not support Hive | [S52], [S107] |

## Limits

- Documentation shows what a vendor supports. It does not show behavior under load or cost.
- Docs change. Check the source and its date before relying on a cell.
- The on-prem path has no single reference doc, so its layer cells are assembled from component docs.

See also [iceberg-support.md](iceberg-support.md) and [capability-matrix.md](capability-matrix.md).
