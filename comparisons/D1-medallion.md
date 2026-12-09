# D1: Medallion pipeline, documented capability comparison

**Status: skeleton, phase 1.** Only cells with a source in this repo are filled in. Everything else says TBD. Nothing here was run.

## Goal

For a Bronze, Silver (SCD dedup) and Gold pipeline, record each path's documented features.

## Design

Path (5) x layer (Bronze, Silver, Gold) x format (Delta, Iceberg) = 30 cells. Each filled cell needs an official documentation link, its status (GA or preview), the limits the document states, and the read date. Read date for everything below: 2026-12-09.

Single-node open source results (engine-bench, pyspark-engine-swap-bench) may later go in a separate "my own measurement" column. They are not presented as platform results.

## Cells

What the repo can say so far is about format support at the storage and catalog level. It does not say anything yet about how each layer is built (ingestion, SCD dedup, Gold modelling) on each path. Those layer-level facts are TBD.

| Path | Format | Bronze | Silver (SCD dedup) | Gold |
|---|---|---|---|---|
| A: On-prem K8s | Iceberg | TBD (layer build); Iceberg read through Trino v1 and v2, v3 experimental [S9] | TBD | TBD |
| A: On-prem K8s | Delta | TBD (Delta is Apache-2.0 [S12]) | TBD | TBD |
| B: Fabric | Iceberg | TBD; virtual Iceberg metadata for Delta, no catalog commits [S45] | TBD | TBD |
| B: Fabric | Delta | TBD; OneLake tables are Delta Parquet or Iceberg [S2] | TBD | TBD |
| C: Databricks | Iceberg | TBD; external clients read and write managed Iceberg, foreign Iceberg is read-only [S42] | TBD | TBD |
| C: Databricks | Delta | TBD (Delta is open source [S12]) | TBD | TBD |
| D: AWS | Iceberg | TBD; Glue Iceberg REST endpoint, v1 and v2 [S43]; S3 Tables managed Iceberg [S27] | TBD | TBD |
| D: AWS | Delta | To verify | TBD | TBD |
| E: GCP | Iceberg | TBD; BigLake Iceberg tables [S28]; REST endpoint V2 GA, V3 preview [S44] | TBD | TBD |
| E: GCP | Delta | To verify | TBD | TBD |

How to read it: the text after "TBD;" is a documented format or catalog fact that is relevant to the cell. It does not mean that the layer has been compared. Layer-level comparison is phase 2.

## Limits

- No runs, no cost. This says what documents promise, not how a platform behaves under load.
- Documentation can lag behind the product. Check the source before relying on a cell.

See also [iceberg-support.md](iceberg-support.md) and [capability-matrix.md](capability-matrix.md).
