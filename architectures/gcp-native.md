# E: GCP native lakehouse (DRAFT)

**Draft.** Service names and connections are to be verified in D1. Sources: [S24], [S28], [S35], [S36], [S44].

```mermaid
flowchart LR
  src[Sources] --> ing[Serverless for Apache Spark / Dataproc / Dataflow]
  ing --> b[Bronze: Cloud Storage, BigLake Iceberg]
  b --> s[Silver: BigLake Iceberg]
  s --> g[Gold: BigLake Iceberg or BigQuery]
  kc[Knowledge Catalog, formerly Dataplex] -.-> b
  kc -.-> s
  kc -.-> g
  g --> bq[BigQuery]
  bq --> bi[BI / Looker]
```
