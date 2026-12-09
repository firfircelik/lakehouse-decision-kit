# Iceberg support check

Read on 2026-12-09. This collects documentation claims. It is not a measurement, and nothing here was tested against a running system.

Iceberg is the primary table format of the kit. The check asks: can each path expose and use Iceberg tables, and where are the write and governance limits?

| Path | Documented Iceberg support | Source | Status |
|---|---|---|---|
| A: On-prem K8s | Trino supports Iceberg v1 and v2, v3 is experimental. Catalog options include REST. | [S9] | Sourced |
| B: Fabric / OneLake | OneLake metadata virtualization exposes Iceberg tables as Delta, and Delta tables to Iceberg readers. The virtual Iceberg metadata generated for Delta gives read compatibility and does not support Iceberg catalog commits. | [S40], [S45] | Sourced. Write scope to verify |
| C: Databricks (Unity Catalog) | Unity Catalog implements the Iceberg REST Catalog API. External clients can read and write managed Iceberg tables. Foreign Iceberg tables and Delta tables with Iceberg reads enabled are read-only. | [S42] | Sourced |
| D: AWS native | The Glue Iceberg REST endpoint supports the operations in the Iceberg REST specification and reaches Iceberg tables on S3 and S3 Tables, Iceberg v1 and v2. Redshift can read and write Iceberg. | [S43], [S29] | Sourced |
| E: GCP native | The lakehouse runtime catalog exposes an Iceberg REST catalog endpoint. Iceberg V2 is GA, V3 is preview, V1 is not supported. Managed tables through this endpoint do not support row and column level security (FGAC). Tables in the BigQuery catalog are exposed read-only to external engines. | [S44] | Sourced |

## What stands out

All five paths can reach Iceberg, but not at the same level:

- Fabric can present Delta tables as Iceberg, but does not support Iceberg catalog commits on that virtual metadata [S45].
- On Databricks, foreign Iceberg tables are read-only [S42].
- On Google Cloud, managed tables through the Iceberg REST endpoint have no row or column level security [S44].

So "Iceberg works everywhere" is true only for reading in several cases. Write paths and governance differ per path, which is why they are checked cell by cell in D1 and D3.

## Open items

- Delta support on paths D and E: to verify.
- Fabric Iceberg write scope: to verify.
- Whether documented policies are actually enforced in practice is not verified here.

Back to [README](../README.md). Sources: [../sources.md](../sources.md).
