# B: Microsoft Fabric

Sketch. Components named here (OneLake, Lakehouse, Direct Lake) come from the plan and are to be verified against documentation in D1. Sources: [S2], [S40], [S45].

```mermaid
flowchart LR
  src[Sources] --> ing[Fabric ingestion and Spark]
  ing --> b[Bronze: Lakehouse tables]
  b --> s[Silver]
  s --> g[Gold]
  ol[(OneLake)] --- b
  ol --- s
  ol --- g
  g --> dl[Direct Lake]
  dl --> bi[Power BI]
```

Format note: OneLake tables are Delta Parquet or Iceberg, with metadata virtualization between them [S2, S40].
