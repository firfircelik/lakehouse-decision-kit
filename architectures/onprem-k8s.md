# A: On-prem Kubernetes open lakehouse

Sketch. Primary object store: Ceph via Rook with the S3 compatible RGW. Primary table format: Iceberg. Service names and links are to be verified in D1. Sources: [S8], [S9], [S38], [S41], [S10].

```mermaid
flowchart LR
  src[Sources] --> sp[Spark on Kubernetes]
  subgraph k8s[Kubernetes]
    rook[Rook operator]
    ceph[Ceph cluster]
    rgw[RGW: S3 compatible API]
    rook --> ceph --> rgw
  end
  sp --> b[Bronze: Iceberg]
  b --> s[Silver: Iceberg]
  s --> g[Gold: Iceberg]
  rgw --- b
  rgw --- s
  rgw --- g
  irc[Iceberg REST catalog] -.-> b
  irc -.-> s
  irc -.-> g
  g --> trino[Trino]
  trino --> bi[BI]
  alt[Light alternative: SeaweedFS] -.-> rgw
```

Note: MinIO OSS is archived and not used as the reference store [S10].
