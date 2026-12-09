# D3: Governance policy coverage

**Status: phase 2b, documented capability only (read 2026-12-09).** Whether a policy is actually enforced in practice is not tested here. That is a limit of this comparison.

Design: path (5) x access method (Spark, SQL, BI) x policy type (table grant, column mask or column security, row filter, tag based) = 60 cells.

Legend: **Yes** documented; **Partial** documented with a stated limit; **No** documented as unsupported; **TBD** not documented in the sources read.

## A: On-prem K8s (Trino, Spark)

| Access | Table grant | Column mask | Row filter | Tag based |
|---|---|---|---|---|
| Spark | TBD (depends on the chosen catalog and policy engine) | TBD | TBD | TBD |
| SQL (Trino) | Yes, file-based rules [S87] | Yes, column constraints and masks [S87]; OPA masks [S88] | Yes, table rule filter [S87]; OPA row filters [S88] | TBD (OPA could evaluate attributes; no tag feature documented) |
| BI (through Trino) | TBD (rules apply to Trino queries; BI identity mapping not read) | TBD | TBD | TBD |

## B: Microsoft Fabric (OneLake security)

| Access | Table grant | Column mask | Row filter | Tag based |
|---|---|---|---|---|
| Spark | Yes, table and folder security [S90] | Yes, Spark shows only allowed columns [S90] | Yes [S90] | TBD |
| SQL (analytics endpoint, warehouse) | Yes [S89], [S90] | Yes, `select *` on hidden columns errors [S90] | Yes [S90]; warehouse predicate-based RLS [S108] | TBD |
| BI (semantic models) | Yes [S2] | Yes, `select *` on hidden columns errors [S90] | Yes [S2] | TBD |

Limits stated in the docs:

- RLS and CLS are enforced on Delta Parquet tables and virtualized Iceberg tables. Rules on other table types block the whole table for role members [S90].
- Workspace Admins, Members and Contributors already have data access and are not restricted by OneLake security roles [S89], [S90].
- Third-party engines see filtered data only if registered as authorized engines (preview). Unauthorized engines cannot read a secured table [S89], [S90].

## C: Databricks (Unity Catalog)

| Access | Table grant | Column mask | Row filter | Tag based |
|---|---|---|---|---|
| Spark | Yes [S92] | Partial: supported; on dedicated access compute needs 15.4 LTS+ with serverless enabled, read only [S72] | Partial: same limit [S72] | Yes, ABAC on governed tags, parts in Beta [S91] |
| SQL (SQL warehouse) | Yes [S92] | Yes [S72] | Yes [S72] | Yes [S91] |
| BI (Power BI) | TBD (depends on the Power BI authentication mode; not read) | TBD | TBD | TBD |

Limits stated in the docs:

- Tables with row filters or column masks cannot be accessed through the Iceberg REST catalog or Unity REST APIs, except reads from external engines through cross-engine ABAC [S72].
- Not supported with table-level filters and masks: views as targets, time travel, deep and shallow clones [S72].
- Runtimes below 12.2 LTS return no data for such tables [S72].

## D: AWS native (Lake Formation)

| Access | Table grant | Column mask | Row filter | Tag based |
|---|---|---|---|---|
| Spark | Partial: EMR on EC2 and EMR Serverless read and write; Athena Spark and EMR on EKS not supported; Glue ETL table level, and 5.0+ for reads [S94] | Partial: read only on EMR and Glue 5.0+ [S94] | Partial: row and cell, read only [S94] | Partial: LF-Tags grant Lake Formation permissions [S93]; per-engine coverage not stated |
| SQL (Athena SQL, Redshift Spectrum) | Yes [S94] | Partial: read only [S94] | Partial: row and cell, read only [S94] | Partial: as above [S93] |
| BI (AWS Quick) | TBD (Lake Formation with Quick has a doc topic; not read) [S94] | TBD | TBD | TBD |

Limits stated in the docs:

- On Iceberg: Athena SQL and Spark on EMR read with table, column, row and cell permissions; writes need full table access [S94]. Redshift Spectrum reads Iceberg with those permissions and does not write [S94].
- Native Delta: Athena (engine v3) and Spark on EMR read with fine-grained permissions, writes not supported; Redshift Spectrum has no native Delta support [S94].
- Filters apply to reads only [S31].

## E: GCP native (BigQuery)

| Access | Table grant | Column mask | Row filter | Tag based |
|---|---|---|---|---|
| Spark (via BigQuery connector) | TBD (IAM on tables exists [S110]; enforcement for the connector not stated) | Yes: masking is enforced in the Storage Read API [S95], which the connector uses for reads [S109] | Partial: row policies with subqueries are not compatible with the Storage Read API, which only supports simple filter predicates [S33] | TBD |
| SQL (BigQuery) | Yes, IAM on datasets, tables, views [S110] | Yes, data masking [S95] and policy tag column access [S34] | Yes [S33] | Yes, policy tags on columns [S34] |
| BI (Looker) | TBD (Looker connection documented [S67]; identity passthrough not read) | TBD | TBD | TBD |

Limits stated in the docs:

- Iceberg tables managed through the Iceberg REST catalog endpoint do not support fine-grained access control [S44]. The SQL row above applies to BigQuery-managed tables.
- BI Engine does not accelerate tables with row-level policies [S33].

## Totals

| | Yes | Partial | No | TBD |
|---|---:|---:|---:|---:|
| Cells (of 60) | 24 | 10 | 0 | 26 |

No cell is "No" because no doc read states a whole policy type as unsupported for a whole access method. Partial cells carry the "not supported" details.

## What stands out

- No path has full Yes coverage across Spark, SQL and BI in the sources read. BI is the weakest documented column everywhere except Fabric.
- Fine-grained policies and open Iceberg access pull in different directions on three paths: Databricks closes governed tables to the Iceberg REST catalog [S72], GCP's REST catalog tables have no FGAC [S44], and Fabric enforces RLS and CLS only for Delta and virtualized Iceberg and only through authorized engines [S90], [S89].
- On AWS, fine-grained permissions are read-side. Writers need full table access [S94].

Sources: [../sources.md](../sources.md).
