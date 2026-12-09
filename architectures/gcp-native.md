# E: GCP native lakehouse (DRAFT)

**Draft.** Google's current docs name the catalog "Lakehouse runtime catalog" and the Spark service "Managed Service for Apache Spark" [S68], [S69]; the diagram keeps the older names next to them. Per [S68], BigQuery is often used to serve Gold. Sources: [S24], [S28], [S35], [S36], [S44], [S68], [S69].

```mermaid
flowchart LR
  src[Sources] --> ing[Managed Service for Apache Spark / Dataflow]
  ing --> b[Bronze: Cloud Storage, BigLake Iceberg]
  b --> s[Silver: BigLake Iceberg]
  s --> g[Gold: BigLake Iceberg or BigQuery]
  kc[Knowledge Catalog, formerly Dataplex] -.-> b
  kc -.-> s
  kc -.-> g
  g --> bq[BigQuery]
  bq --> bi[BI / Looker]
```
