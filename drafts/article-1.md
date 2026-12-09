---
title: "Governed or open: where Databricks, Google Cloud and Fabric draw the line between row-level security and Iceberg access"
status: draft, not published
canonical_url: https://firatcelik.tech/writing/<slug-to-be-set>
evidence_date: 2026-12-09 (all vendor documentation read on this date)
repo: https://github.com/firfircelik/lakehouse-decision-kit
---

# Governed or open: where Databricks, Google Cloud and Fabric draw the line between row-level security and Iceberg access

*Draft. Every product claim below comes from vendor documentation read on 2026-12-09 and is labelled as documented capability. I have not measured any of this on a live platform. The sources and the full comparison live in the public repo [lakehouse-decision-kit](https://github.com/firfircelik/lakehouse-decision-kit).*

## The short version

Most lakehouse platform pitches now contain two promises in the same slide:

1. **Open table format.** Your tables are Apache Iceberg (or readable as Iceberg), exposed through an Iceberg REST catalog, so any engine can use them and you are not locked in.
2. **Central fine-grained governance.** Row filters, column masks and tag-based policies, defined once and enforced everywhere.

While building a decision kit for lakehouse platform choices, I read the current documentation for both promises side by side on three platforms: Databricks (Unity Catalog), Google Cloud (Lakehouse runtime catalog and BigQuery) and Microsoft Fabric (OneLake). The finding is simple to state and easy to miss in a sales cycle:

> On all three, the moment a table carries row-level or column-level policies, the open Iceberg path to that table either closes, narrows to reads through approved engines, or loses the policies.

None of this is hidden. Each vendor documents its limit clearly. It is just documented on a different page from the one that sells openness. As an architect, the job is to put those two pages next to each other before the customer signs.

## Why this matters for a platform decision

A customer usually wants both properties for the same data. The sensitive tables (customers, HR, finance, anything with personal data) are exactly the tables that need row filters and masks. They are also the tables most often requested by a second engine: a data science team on a different Spark, a partner on Snowflake or DuckDB, an AI agent, a reverse ETL tool.

If the platform can only give you one property per table, then "open format" and "central governance" are not two features. They are a trade-off you have to design for, table by table.

## The three platforms, as documented on 2026-12-09

### Databricks: governed tables are closed to the Iceberg REST catalog

What the docs say:

- Through the Unity Catalog Iceberg REST catalog, **managed Iceberg tables are read and write** for external clients. Foreign Iceberg, managed Delta and external Delta with Iceberg reads enabled are **read-only**. Foreign Iceberg tables are not refreshed automatically and credential vending is not supported for them [S42].
- The row filter and column mask page states: you **cannot use the Iceberg REST catalog or Unity REST APIs to access tables with row filters or column masks, except for reads from external engines through cross-engine ABAC** [S72].
- Further limits on tables with filters or masks: views as targets, time travel, and deep and shallow clones are not supported; runtimes below 12.2 LTS return no data; on dedicated access compute, 15.4 LTS or above with serverless enabled is needed and access is read only [S72].
- ABAC policies attach at catalog or schema level through governed tags, and parts are in Beta [S91].

What this means: on Databricks, "governed" and "writable from outside" are mutually exclusive for a given table. The documented bridge is cross-engine ABAC, which is a **read** path for external engines that meet the client requirements. Writes from outside stay limited to managed Iceberg tables without filters or masks.

### Google Cloud: REST catalog tables have no fine-grained access control

Google Cloud has two different Iceberg table families, and the governance answer differs between them.

- **Iceberg tables in the Lakehouse runtime catalog**, accessed through its Iceberg REST catalog endpoint. Open source engines can read and write them; BigQuery can read them, and write them in preview when BigQuery DML is enabled on the table [S68]. The endpoint supports Iceberg V2 (GA) and V3 (preview). The same page states that tables managed through this endpoint **do not support fine-grained access control (FGAC), such as row-level and column-level security** [S44].
- **Apache Iceberg managed tables created from BigQuery**. Multiple engines can read them, but **BigQuery is the only engine that can directly write to them** [S68].
- For BigQuery-managed data, row-level security and data masking exist [S33], [S95]. Masking is **enforced in the BigQuery Storage Read API** [S95], which is how the Spark BigQuery connector reads [S109]. Row access policies with **subqueries are not compatible with the Storage Read API**, which only supports simple filter predicates [S33].

What this means: on Google Cloud you choose per table between an open, multi-writer Iceberg table without FGAC, or a BigQuery-governed table where outside engines go through BigQuery's read path. Even on that governed path, a sophisticated row policy (one that uses a subquery) does not work for Storage Read API consumers.

### Microsoft Fabric: policies follow authorized engines and specific table types

- OneLake exposes an Iceberg REST catalog endpoint for reads, writes and credential vending. **Native Iceberg tables accept commits** through it; **virtual Iceberg metadata generated for Delta tables is read-only**, and commits through table shortcuts are not possible [S45].
- OneLake security enforces CLS and RLS **for Delta Parquet tables or virtualized Iceberg tables**. Rules applied to other table types **block access to the entire table** for members of the role [S90].
- Fabric engines and **authorized third-party engines** (preview) see filtered rows and columns. An **unauthorized third-party engine cannot read a secured table at all** [S89], [S90].
- OneLake security roles use a grant model, so they **do not restrict workspace Admins, Members and Contributors**, who already have read and write access to all data in the workspace [S89], [S90].
- Engine behavior differs: with CLS, `select *` in Spark notebooks returns only allowed columns, while the SQL analytics endpoint and semantic models return an error [S90].

What this means: Fabric is the most "enforce everywhere" of the three, but "everywhere" means Fabric engines plus engines that have registered as authorized engines through a preview feature. Any other Iceberg client gets nothing from a secured table. And the security model does not touch workspace contributors, so workspace design is part of the security design.

One point I could not settle from the docs alone: whether a native Iceberg table written through the OneLake REST catalog counts as a "virtualized Iceberg table" for RLS and CLS, or as an "other table type" that gets blocked. The Iceberg page says OneLake generates virtual Delta metadata for Iceberg tables written into it [S40], which suggests the former, but the security page does not say so explicitly. I list it as a check in the repo's optional trial protocol rather than guess.

## Side by side

| Question | Databricks (Unity Catalog) | Google Cloud | Microsoft Fabric (OneLake) |
|---|---|---|---|
| Can an external engine write Iceberg through the REST catalog? | Yes, managed Iceberg only [S42] | Yes, Lakehouse runtime catalog tables [S68] | Yes, native Iceberg tables [S45] |
| Can that writable table carry row filters or masks? | No, governed tables are closed to the REST catalog [S72] | No, REST catalog tables have no FGAC [S44] | RLS and CLS apply to Delta and virtualized Iceberg [S90]; native Iceberg case not explicit |
| How does an external engine read governed data? | Cross-engine ABAC reads [S72] | BigQuery Storage Read API: masks enforced [S95], subquery row policies not supported [S33] | Only as an authorized engine (preview) [S89] |
| What happens to an unapproved engine? | REST catalog access to the governed table is refused [S72] | Not applicable to REST catalog tables (no FGAC to enforce) [S44] | Cannot read the secured table [S90] |
| Who bypasses the policies by design? | Not covered in the pages read | Not covered in the pages read | Workspace Admins, Members, Contributors [S89] |

For contrast, AWS Lake Formation takes a fourth position: fine-grained permissions (column, row, cell) are enforced on **reads** by Athena SQL, Redshift Spectrum and Spark on EMR, while **writes need full table access**; Athena Spark and EMR on EKS are not supported for Lake Formation permissions [S94]. So on AWS the governed table stays reachable, but the writer is by definition fully privileged.

```mermaid
flowchart TD
    Q[Does this table need row filters, column masks or tag policies?] -->|No| O[Open Iceberg table: external read and write through the REST catalog]
    Q -->|Yes| W{Who needs to read it?}
    W -->|Only the platform's own engines| G[Governed table inside the platform]
    W -->|External engines too| E{Which platform?}
    E -->|Databricks| D1[Cross-engine ABAC read path, no external writes]
    E -->|Google Cloud| G1[BigQuery-governed table, external reads via Storage Read API, no subquery row policies]
    E -->|Fabric| F1[Register the engine as authorized, preview, or it is blocked]
    E -->|AWS| A1[Lake Formation enforced reads on supported engines, writers need full table access]
```

## Corrections I made along the way

I want to be explicit about these, because each one was a claim I had written down before reading the current page, and each one would have misled a customer.

| What I first wrote | What the docs say on 2026-12-09 | Source |
|---|---|---|
| Fabric cannot accept Iceberg commits from external engines | Native Iceberg tables accept commits through the OneLake REST catalog. The no-commit limit applies to virtual Iceberg metadata on Delta tables and to shortcuts | [S45] |
| Google Cloud Iceberg tables are read-only for external engines | That holds for Iceberg managed tables created from BigQuery. Lakehouse runtime catalog tables are read and write for open source engines, with BigQuery DML in preview | [S68] |
| Unity Catalog governance applies to Iceberg clients | Tables with row filters or column masks are closed to the Iceberg REST catalog except cross-engine ABAC reads | [S72] |
| Fabric RLS and CLS apply to any OneLake table | Enforced for Delta and virtualized Iceberg only; other types are blocked for role members; Admin, Member and Contributor are not restricted; non-authorized engines are blocked | [S90], [S89] |

The common thread: each first claim was true for one table type or one product generation and false for another. Product names moved too. Google's docs now use "Lakehouse runtime catalog" and "Managed Service for Apache Spark" for what many people still call BigLake metastore and Dataproc. If your internal comparison is older than a few months, re-read the pages.

## Trade-offs, stated plainly

| Option | You get | You give up |
|---|---|---|
| Keep sensitive tables governed inside the platform | One policy model, enforced by the platform's own engines | True multi-engine openness for those tables; exit is harder because policies do not travel with the files |
| Keep sensitive tables open Iceberg | Any engine can read and write | Row and column policies at the catalog layer. You enforce them elsewhere or not at all |
| Split: governed source plus open, pre-filtered derivatives | Openness for consumers, governance for the source | Extra pipelines, storage and freshness lag. More copies of data to secure and audit |
| Rely on the vendor's external enforcement path (ABAC reads, authorized engines, Storage Read API) | Governed reads outside the platform | Dependence on preview features or client version requirements, and reads only |

There is no free option. The split pattern is what I would expect most real platforms to end up with, and it should be planned, not discovered.

## Failure modes to design against

1. **Silent exposure by moving a table to the open path.** On Google Cloud, moving a table to the Lakehouse runtime catalog for multi-engine writes means it has no FGAC [S44]. If the old BigQuery table had a row policy, the policy does not come along. Nothing errors; access simply widens.
2. **A pipeline breaks when governance is added.** On Databricks, adding a row filter to a table closes it to the Iceberg REST catalog [S72]. An external job that read or wrote it yesterday stops working today. Governance changes need the same impact analysis as schema changes.
3. **Everything blocked instead of filtered.** On Fabric, an RLS or CLS rule on a table type that OneLake security does not filter blocks the whole table for role members [S90]. A rule that mismatches the table, for example a missing column, makes the query fail and return no data [S90].
4. **A false sense of security from roles.** Fabric workspace Contributors are outside OneLake security roles [S89]. A team that uses Contributor as the default developer role in a production workspace has given full data access to every developer.
5. **Different results per engine.** On Fabric, the same CLS rule returns allowed columns in Spark and an error on the SQL endpoint [S90]. On Google Cloud, a subquery row policy works in BigQuery SQL and not through the Storage Read API [S33]. Test policies per access path, not once.
6. **Preview dependency in a core control.** Fabric authorized engines are in preview [S89]; parts of Databricks ABAC are in Beta [S91]; BigQuery DML on runtime catalog Iceberg tables is in preview [S68]. Building a compliance argument on a preview feature needs a written fallback.
7. **Writers are the weakest point.** On AWS, writers need full table access [S94]. On Databricks and Google Cloud, external writers only exist on tables without FGAC. In all cases, the identity that writes a sensitive table sees all of it. Treat writer identities as privileged.

## What I would tell a customer

**1. Classify tables before choosing a platform, not after.** For each domain, mark tables as *open* (no row or column policy needed), *governed-internal* (policies needed, only platform engines read) or *governed-shared* (policies needed and external engines read). The share of governed-shared tables is a better predictor of platform fit than any benchmark.

**2. Map each class to a documented path per platform.** Use the side by side table above. If the governed-shared class is large and the second engine must write, none of the three gives you that on a single table. Plan the split pattern.

**3. Put policy portability into the exit plan.** Iceberg makes the files portable. Policies are catalog objects (Unity Catalog filters and ABAC, OneLake security roles, BigQuery row access policies and policy tags, Lake Formation grants and LF-Tags). They do not move with the files. Budget the work to re-express them on the target.

**4. Test every access path on a trial before relying on it.** Spark, SQL and BI each enforce differently. The repo has a protocol for a zero-cost trial check that covers the specific claims in this article. I describe it there; I have not run it.

**5. Treat preview and Beta as risks with owners.** Write down which control depends on a preview feature, who watches its status, and what you do if it changes.

**6. Re-read the docs at decision time.** Every claim in my corrections table was something I had written down before reading the current page. The dates matter.

## Limits of this article

- Documentation only, read on 2026-12-09. No enforcement test, no performance number, no price.
- BI access paths (Power BI on Databricks, Looker on Google Cloud, AWS Quick) were not read in enough depth to score; they stay TBD in the kit's governance matrix.
- On-prem open-source lakehouse (Iceberg with Trino and Spark) is out of scope here. Trino documents row filters and column masks through file-based rules and OPA [S87], [S88], but enforcement on the Spark side depends on the chosen catalog and policy engine.

## Sources

All read on 2026-12-09. Full list with URLs in the repo's `sources.md`.

| ID | Source |
|---|---|
| S33 | BigQuery row-level security, docs.cloud.google.com |
| S40 | Iceberg tables with OneLake, learn.microsoft.com |
| S42 | Databricks: access Unity Catalog tables from Iceberg clients, docs.databricks.com |
| S44 | Google Cloud Lakehouse Iceberg REST catalog, docs.cloud.google.com |
| S45 | OneLake Iceberg metadata API, learn.microsoft.com |
| S68 | Google Cloud Lakehouse key concepts, docs.cloud.google.com |
| S72 | Databricks row filters and column masks, docs.databricks.com |
| S87, S88 | Trino file-based access control; Trino OPA access control, trino.io |
| S89 | OneLake security overview, learn.microsoft.com |
| S90 | OneLake table, column and row-level security, learn.microsoft.com |
| S91 | Databricks ABAC, docs.databricks.com |
| S94 | Lake Formation: working with other AWS services, docs.aws.amazon.com |
| S95 | BigQuery column data masking, cloud.google.com |
| S109 | Spark BigQuery connector, cloud.google.com |
