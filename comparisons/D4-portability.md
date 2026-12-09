# D4: Portability and exit

**Status: phase 2b, documented capability only (read 2026-12-09).** No migration was run. Egress amounts stay parameters in the TCO model; the exit programs below change the egress line, not the migration labor line.

The original design was source path x target path (20 pairs) x object type (80 cells). Most of those pairs would only repeat the same per-path facts, so this file records the per-path facts once, by object type, and leaves pair-specific notes for real engagements.

## 1. Table data and format

| Path | Open format and external access | Source |
|---|---|---|
| A | Iceberg on S3-compatible storage the customer owns; Trino reads v1 and v2 | [S9], [S38] |
| B | Native Iceberg read and write through the OneLake Iceberg REST endpoint; Delta exposed as Iceberg is read-only; OneLake is ADLS Gen2 API and SDK compatible | [S45], [S2] |
| C | Managed Iceberg read and write through the Unity Catalog Iceberg REST catalog; foreign Iceberg and Delta with Iceberg reads are read-only; governed tables closed except cross-engine ABAC reads; Delta is open source | [S42], [S72], [S12] |
| D | Iceberg in the customer's S3; Glue Iceberg REST endpoint, v1 and v2 | [S43], [S29] |
| E | Iceberg in the customer's bucket via the Lakehouse runtime catalog REST endpoint (V2, V3 preview); BigQuery-created Iceberg managed tables are written only by BigQuery | [S44], [S68] |

## 2. Catalog and metadata

All five paths document an Iceberg REST catalog interface (Trino as a client for A [S9]; [S45], [S42], [S43], [S44]). That makes metadata readable by other engines. It does not export the catalog itself: grants, policies, tags and lineage live in each catalog's own model.

| Path | What stays behind | Source |
|---|---|---|
| A | Whatever the chosen catalog and policy engine store (for example Trino file-based rules) | [S87] |
| B | OneLake security roles; workspace roles | [S89] |
| C | Unity Catalog privileges, row filters, column masks, ABAC policies | [S92], [S72], [S91] |
| D | Lake Formation permissions and LF-Tags | [S93], [S94] |
| E | Row access policies, policy tags, masking rules | [S33], [S34], [S95] |

Re-creating these on the target path is manual design work in every pairing, and the target may not support the same policy at the same access method (see [D3-governance.md](D3-governance.md)).

## 3. Pipelines and code

| Path | Documented way to get definitions out | Source |
|---|---|---|
| A | Code and configs are files the team already owns | n/a |
| B | Git integration at workspace level, some items in preview; supported item list on Microsoft's page | [S96] |
| C | Declarative Automation Bundles (formerly Asset Bundles): source files plus resource definitions deployed as one bundle | [S97] |
| D | TBD: export of Glue jobs and Redshift objects not read | n/a |
| E | TBD: export of BigQuery routines and scheduled queries not read | n/a |

Exporting a definition is not the same as running it elsewhere. Fabric items, Databricks resources, Glue jobs and BigQuery SQL all target their own runtime.

## 4. Egress and exit programs

| Provider | Documented program | Conditions read | Source |
|---|---|---|---|
| AWS | Data transfer out to the internet waived when moving out of AWS | Request through AWS Support; credits after approval; no account closure required; 100 GB per month already free | [S98] |
| Google Cloud | Free data transfer when exiting | Applies when migrating all workloads and data from the relevant services; Exit Notice, 30 day initiation and at least 30 day migration periods, then the agreement for those services terminates | [S99] |
| Microsoft Azure | At-cost transfer between Azure and another provider for customers with EEA, EFTA or UK billing addresses, for parallel multi-provider use | Support request with subscription and endpoint details; refund on later bills | [S100] |
| Microsoft Azure | General free egress when leaving Azure | To verify: only secondary copies of the March 2024 Azure announcement were read, not an official Microsoft page | n/a |
| On-prem | No provider egress fee; network cost is the customer's own | n/a | n/a |

These programs cover data transfer charges. They do not cover re-platforming work, dual running or contract terms, which stay as TCO parameters.

## 5. Lock-in points, ranked by how hard the docs make them

1. **Governance model.** Policies do not travel (section 2), and fine-grained policies can block open-format access in the first place [S72], [S44], [S90].
2. **Capacity and billing model.** Fabric smoothing and throttling [S3], DBU commitments [S5], slot reservations [S84] and cloud commitments shape how workloads are written and scheduled.
3. **Pipeline runtime.** Definitions can be exported on B and C ([S96], [S97]) but still target their runtime.
4. **Table data.** Lowest when tables are Iceberg in customer storage. Higher for BigQuery-created Iceberg managed tables (BigQuery-only writes [S68]) and for Delta presented as Iceberg in Fabric (read-only [S45]).

## Still to verify

- Azure general exit program on an official Microsoft page.
- Export paths for Glue jobs, Redshift objects and BigQuery routines.
- Pair-specific gotchas (for example Fabric to Databricks): left for real engagements.

Sources: [../sources.md](../sources.md).
