# C: Databricks (Azure, AWS or Google Cloud)

Sketch. Components named here (Unity Catalog, Jobs, SQL warehouse) come from the plan and are to be verified against documentation in D1. Sources: [S5], [S6], [S42].

```mermaid
flowchart LR
  src[Sources] --> jobs[Jobs]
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
