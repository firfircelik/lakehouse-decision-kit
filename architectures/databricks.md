# C: Databricks (Azure, AWS or Google Cloud)

Sketch. Service names verified on 2026-12-09: Lakeflow Jobs for orchestration [S57], SQL warehouse as the query compute for BI [S58], Unity Catalog for governance [S6]. Sources: [S5], [S6], [S42], [S57], [S58], [S62].

```mermaid
flowchart LR
  src[Sources] --> jobs[Lakeflow Jobs]
  jobs --> b[Bronze]
  b --> s[Silver]
  s --> g[Gold]
  uc[Unity Catalog] -.-> b
  uc -.-> s
  uc -.-> g
  g --> wh[SQL warehouse]
  wh --> bi[BI]
```

Format note: Delta is the native comparison format. Unity Catalog exposes an Iceberg REST Catalog API for external clients [S42].
