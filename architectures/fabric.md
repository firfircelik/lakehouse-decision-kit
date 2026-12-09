# B: Microsoft Fabric

Sketch. Service names verified on 2026-12-09: OneLake and lakehouses per medallion layer [S47], Direct Lake as a Power BI semantic model storage mode over Delta tables in OneLake [S46]. Sources: [S2], [S40], [S45], [S46], [S47].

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

Format note: OneLake tables are Delta Parquet or Iceberg, with metadata virtualization between them [S2, S40]. Fabric engines write Delta by default [S47]. Direct Lake reads Delta tables, so Iceberg data reaches it through the virtual Delta metadata [S40, S46].

Pattern 2 in the Fabric docs puts Gold in a warehouse instead of a lakehouse [S47]. Direct Lake on SQL analytics endpoints can fall back to DirectQuery; Direct Lake on OneLake does not [S46].
