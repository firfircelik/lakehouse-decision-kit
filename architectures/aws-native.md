# D: AWS native lakehouse (DRAFT)

**Draft.** Service names and connections are to be verified in D1. Sources: [S27], [S29], [S30], [S31], [S43].

```mermaid
flowchart LR
  src[Sources] --> ing[Glue ETL / EMR / EMR Serverless]
  ing --> b[Bronze: S3 or S3 Tables, Iceberg]
  b --> s[Silver: Iceberg]
  s --> g[Gold: Iceberg]
  cat[Glue Data Catalog] --- b
  cat --- s
  cat --- g
  lf[Lake Formation policies] -.-> cat
  g --> ath[Athena]
  g --> rs[Redshift]
  ath --> bi[BI]
  rs --> bi
```
