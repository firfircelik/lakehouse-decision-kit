# Capability matrix

Cells contain only sourced facts. Source codes like [S5] point to [../sources.md](../sources.md). Cells that say "to verify" or "to measure" are open on purpose and have not been filled in. All sources were read on 2026-12-09; cells touched in phase 2a were re-read in full that day. This is documented capability, not measurement.

Paths: **A** on-prem K8s open source, **B** Microsoft Fabric, **C** Databricks (multi-cloud), **D** AWS native, **E** GCP native.

## Pricing model

| Path | Pricing model |
|---|---|
| A | Spark, Iceberg, Delta and Trino are Apache-2.0 licensed, no software license fee [S11, S12, S13]. Cost is hardware or VMs, operations, support. Amounts come from the customer. |
| B | F capacity through Azure. Per-second billing, 1 minute minimum, annual reservation option, price is regional [S1]. Unit price is read from the Azure price page [S16]. |
| C | DBU based, per second, pay as you go or committed contract [S5, S6]. On the list price page, Data Engineering starts at 0.15 USD/DBU (2026-12-09, varies by workload) [S5]. On Azure the price is set by Microsoft [S5]. Multi-cloud: offered on Azure, AWS and Google Cloud [S26]. |
| D | S3: storage, request, retrieval and data transfer items, no minimum charge [S17]. Athena: engine v3 per TB scanned, or capacity reservation (DPU) [S19]. EMR: per second, 1 minute minimum, EC2, EKS or Serverless [S18]. Redshift: provisioned or serverless [S21]. |
| E | BigQuery: on-demand (per TiB processed) or capacity (slot-hour, editions and slot commitment) [S22]. Cloud Storage: GB-month by storage class [S23]. Serverless for Apache Spark: DCU-hour [S24]. |

## Storage

| Path | Storage |
|---|---|
| A | Primary reference: Ceph on Kubernetes with Rook, S3 compatible RGW. The Rook object store exposes the S3 API, and the recommended local setup needs at least 3 OSDs on different nodes [S38]. Light alternative for small setups: SeaweedFS [S41]. MinIO OSS is archived and no longer maintained [S10]. MinIO's commercial product AIStor exists: the Free tier is single node and free, Enterprise Lite and Enterprise are subscriptions under a commercial license [S39]. |
| B | OneLake, built on ADLS. Tables are Delta Parquet or Iceberg. ZRS or LRS depending on region, 7 days of file-level soft delete [S2]. GB price is on the Azure page [S16]. |
| C | Managed table data is stored in a managed storage location set on the metastore, catalog or schema; catalog and schema locations must sit inside an external location, which is cloud storage the customer registers [S54, S55]. Serverless workspaces use Databricks default storage, a fully managed object storage in the Databricks account, for the default catalog, and can create further catalogs in default storage or in the customer's own cloud storage [S53]. In both workspace types, default storage also holds control plane metadata, derived data, models and other artifacts [S53]. Storage is a separate item on the price page [S5]. |
| D | S3 general purpose bucket or S3 Tables (managed Iceberg). S3 Tables compaction is on by default, snapshot management exists. Compaction adds a charge [S27]. |
| E | Cloud Storage. BigLake Iceberg tables stay in the customer's own bucket and BigQuery manages them [S28]. Modifying files outside BigQuery can cause data loss, there is a documentation warning [S28]. |

## Table format and openness

| Path | Table format |
|---|---|
| A | Primary table format: Iceberg (decision 2026-12-09). Reasoning: multi-engine neutrality across the five paths and fit with the exit cost thesis. Delta stays as the comparison on the Databricks and Fabric side. Trino supports Iceberg v1 and v2, v3 is experimental [S9]. Catalogs: HMS, Glue, JDBC, REST, Nessie [S9]. |
| B | OneLake supports both Delta and Iceberg, and metadata virtualization makes one visible to the other's readers [S2, S40]. Native Iceberg tables can be written through the OneLake Iceberg REST Catalog endpoint. The virtual Iceberg metadata generated for Delta gives read compatibility only and does not support Iceberg catalog commits; shortcuts cannot be committed either [S45]. Fabric standardizes on Delta and every Fabric engine writes Delta by default [S47]. |
| C | Unity Catalog implements the Iceberg REST Catalog API. External Iceberg clients can read and write managed Iceberg tables. Foreign Iceberg tables and Delta tables with Iceberg reads enabled are read-only for them [S42]. |
| D | Iceberg focused. Redshift can read and write its own managed Iceberg tables or S3 Tables through the Glue Data Catalog [S29]. EMR 7.5 and later supports S3 Tables [S30]. The Glue Iceberg REST endpoint exposes Iceberg tables on S3 and S3 Tables to external Iceberg clients [S43]. Delta: Athena reads Delta Lake tables registered in Glue, engine v3 only, read only, no time travel [S49]. Glue ETL reads and writes Delta (Glue 5.1 ships Delta 3.3.2) [S50]. EMR 6.9.0 and later supports Delta; emr-7.14.0 ships Delta 3.3.2-amzn-3 [S51]. |
| E | BigLake Iceberg tables use the open Iceberg format, and BigLake metastore acts as the unified runtime metastore [S28]. The lakehouse runtime catalog Iceberg REST endpoint supports Iceberg V2 (GA) and V3 (preview). Managed tables through this endpoint do not support row and column level security [S44]. Delta: BigQuery queries Delta Lake on Cloud Storage as BigLake external tables, with row and column level security and dynamic masking; limits include no Delta V2 checkpoints, no CDC, no schema changes from BigQuery, no materialized views and no Read API [S52]. Spark writes Delta on Managed Service for Apache Spark through the optional Delta Lake component; that component does not support Hive [S107]. |

## Governance and security

| Path | Governance and security |
|---|---|
| A | Catalog and policy engine are your choice. Unity Catalog OSS is Apache-2.0 [S14]. Consistency of row and column policies across engines is compared as documented capability (D3, not done yet). |
| B | OneLake security roles at folder, table, row and column level. The same rule applies in SQL, Spark and Power BI. Sensitivity labels and DLP exist [S2]. |
| C | Unity Catalog: central access control, audit, lineage, discovery [S6]. Cost attribution with tags [S7]. Row filters and column masks, table level or through ABAC policies on governed tags; tables with them cannot be reached through the Iceberg REST catalog except reads via cross-engine ABAC, and time travel and clones are restricted [S72]. |
| D | Lake Formation data filters give column, row and cell level security. Filters apply to read operations only [S31]. Glue 5.0 and later Lake Formation fine-grained access supports only Hive and Iceberg tables [S32]. Engine coverage: Athena SQL, Redshift Spectrum, Spark on EMR (EC2) and Spark on EMR Serverless support column and row level reads; Athena Spark and EMR on EKS are not supported [S94]. See D3. |
| E | BigQuery row level access policies [S33] and column level access control with policy tags, optional dynamic masking [S34]. Knowledge Catalog (formerly Dataplex Universal Catalog) lineage [S35]. |

## Operational load and skills

| Path | Operations |
|---|---|
| A | Spark runs on Kubernetes [S8]. Cluster, object store, catalog, upgrades and monitoring are the team's job. FTE needed: customer input, to measure. |
| B | Capacity management: bursting, smoothing and throttling at capacity level [S3]. Smoothing does not apply to Spark under optional billing [S3]. |
| C | Account, workspace and Unity Catalog administration [S6]. Classic and serverless compute types exist [S6]. Serverless usage policy tag is in preview [S7]. Compute autoscales between a min and max worker count; optimized autoscaling on Premium and above, standard autoscaling on the standard plan; not available for spark-submit jobs; limited scale-down for Structured Streaming; Spark Dynamic Allocation must not be enabled alongside it [S56]. |
| D | Several services (S3, Glue, Athena, EMR, Redshift, Lake Formation) are managed together. EMR Serverless reduces cluster management [S18]. FTE needed: customer input, parameter. |
| E | BigQuery is serverless [S22]. Serverless for Apache Spark is per job, not per cluster [S24]. FTE needed: customer input, parameter. |

## Performance

| Path | Performance |
|---|---|
| A | Single node evidence exists (my own repos, see [../docs/evidence-and-gaps.md](../docs/evidence-and-gaps.md)). Multi-node K8s: not measured. Distributed scaling behavior is to be compared as documented capability (D2, not done yet). |
| B | Fabric Spark and the Native Execution Engine are not measured [own repo note]. They will not be measured and are compared as documented capability (D1, D2). |
| C | Databricks Runtime and Photon are not measured [own repo note]. They will not be measured and are compared as documented capability (D1, D2). |
| D | Not measured. Compared as documented capability (D1, D2). |
| E | Not measured. Compared as documented capability (D1, D2). |

## Lock-in and exit

| Path | Exit |
|---|---|
| A | Open formats and components. Exit cost: not measured, parameter (D4). |
| B | OneLake is ADLS Gen2 API and SDK compatible [S2]. Moving items such as pipelines and semantic models: not measured, parameter (D4). |
| C | Delta is open source [S12]. Moving jobs and Unity Catalog objects: not measured, parameter (D4). |
| D | Data sits in S3 as Iceberg [S29]. For service-specific objects (Glue jobs, Redshift, Lake Formation permissions) exit: not measured, parameter (D4). |
| E | BigLake Iceberg tables sit in the customer bucket in an open format [S28]. For BigQuery-specific SQL, policies and pipelines exit: not measured, parameter (D4). |

## AI readiness

| Path | AI readiness |
|---|---|
| A | Vector search and agent access components are the customer's choice. My vector-api-bench gives part of the method. To measure. |
| B | Copilot, Data agent and AI functions are not supported on the Fabric trial capacity [S4]. Copilot is enabled by default on paid capacities F2 or higher (or a P SKU); data sent to Azure OpenAI can be processed outside the capacity's region, and outside the US or EU data boundary Copilot is off unless an admin enables it [S48]. Eventhouse can act as a vector database, and embeddings can be generated in KQL [S101]. |
| C | The price page lists products such as Model Serving, Agent Bricks and AI Functions [S5]. Databricks AI Search (formerly Vector Search) is built in, integrated with platform governance, and builds indexes from Delta tables and other Unity Catalog sources [S60]. Cost: parameter. |
| D | Redshift ML trains models in Amazon SageMaker AI from data in Redshift and uses them in SQL [S63]. Amazon S3 Vectors provides vector storage with similarity, full-text and hybrid search [S102]. Agent access: Bedrock Knowledge Bases query Redshift or the Glue Data Catalog (Lake Formation) by generating SQL through Redshift, using a service role; AWS warns that arbitrary generated SQL is a security risk and recommends restricted roles, read-only databases and sandboxing [S103], [S104]. |
| E | A BigQuery ML price item exists [S22]. BigQuery supports embeddings, vector indexes and vector search; AI indexes are in preview [S66]. Agent access: a remote BigQuery MCP server for AI applications and agents [S105], and conversational analytics with data agents that run SQL or GQL [S106]. |

## Microsoft licensing and BI

| Path | BI |
|---|---|
| A | Power BI is licensed separately. BI connectivity through Trino: to measure. |
| B | On F64 and above, free users can view Power BI content. Below F64, viewing needs Pro or PPU [S1]. |
| C | Power BI Desktop connects to Databricks clusters and SQL warehouses, including through Partner Connect, and datasets can be published from Databricks [S59]. Power BI's own licensing still applies; that page mentions no extra Databricks-side license [S59]. |
| D | AWS Quick (QuickSight user guide) creates datasets from Athena and Athena Federated Query [S64]. |
| E | Looker documents a Google BigQuery connection [S67]. Looker Core is listed in Knowledge Catalog lineage integrations [S36]. |

## Trial and entry

| Path | Trial and entry |
|---|---|
| A | Hardware or VMs needed. No ready multi-node environment on my side. |
| B | 60 day trial, F4 or F64, 1 TB OneLake [S4]. After the trial ends, content stays in OneLake for 14 days [S4]. |
| C | Free trial credits are valid for 14 days; the trial page does not state the credit amount [S61]. A trial through AWS Marketplace gives a serverless workspace [S61]. |
| D | AWS Free Tier: up to 200 USD credit for new customers [S25]. |
| E | Google Cloud free trial: 90 days, 300 USD credit, for new customers [S37]. |

Trial offers target new accounts. Whether they apply to an existing account: to verify.
