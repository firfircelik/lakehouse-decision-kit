# D2: Capacity and concurrency behavior

**Status: phase 2b, documented capability only (read 2026-12-09).** Nothing here was run or load tested. It records what each path's documentation says happens when demand goes past what is provisioned, for example a nightly ETL overlapping morning BI queries.

Design: path (5) x behavior (bursting, smoothing, throttling or queueing, autoscaling, workload isolation) = 25 cells. "Not documented" means none of the sources read describe it. It does not mean the feature is absent.

## The grid

| Behavior | A: On-prem K8s | B: Fabric | C: Databricks | D: AWS native | E: GCP native |
|---|---|---|---|---|---|
| Bursting | Not documented in sources read; capacity is the cluster the customer runs | Capacity can burst; Spark can burst to 3x purchased Spark VCores [S3], [S74] | Not documented in sources read | Redshift concurrency scaling adds cluster capacity for reads and supported writes; credit accrues for both [S79] | Autoscaling slots above a reservation baseline; idle slots shared across reservations by default [S83] |
| Smoothing | Not applicable in sources read | Interactive operations smoothed over 5 to 64 minutes, background over 24 hours, in 30 second timepoints [S3]. Not applied when Spark runs on on-demand billing [S3], [S75] | Not documented | Not documented | Not documented |
| Throttling or queueing | Trino resource groups queue new queries when a group runs out of resources; only exceeding the queue limit fails a query [S85] | Overage protection up to 10 minutes of future capacity; 10 to 60 minutes: 20 s delay on new interactive jobs; 60 minutes to 24 hours: interactive rejected; over 24 hours: all requests rejected [S3]. Spark: FIFO queue for pipeline, scheduler and job definition runs, 24 hour expiry, no queue for interactive notebooks, new jobs rejected when the capacity is throttled [S74] | SQL warehouse queues queries it cannot place; up to 1,000 queued queries per warehouse [S76] | Athena: running plus queued queries count against the active DML quota; past it, TooManyRequestsException [S78]. Redshift: WLM queues, automatic or manual [S80] | BigQuery dynamic concurrency; queue up to 1,000 interactive and 20,000 batch queries per project per region [S82] |
| Autoscaling | Spark dynamic allocation, which needs shuffle tracking or an external shuffle service [S86]. Kubernetes node autoscaling: not read | Not documented for capacity in sources read. Spark on-demand billing runs outside the capacity on serverless compute [S75] | Serverless SQL warehouses: IWM predicts query needs and adds clusters as queue wait grows, scales down when demand drops [S76]. Job and all-purpose compute autoscale between min and max workers [S56] | EMR Serverless: max capacity and pre-initialized capacity per application [S81]. Redshift concurrency scaling [S79] | Reservation slots autoscale in multiples of 50 above baseline [S83]. Serverless for Apache Spark is per job [S24] |
| Workload isolation | Trino resource sub-groups divide resources [S85]; Spark fair scheduler pools [S86] | Surge protection rejects background operations before deep throttling, at capacity or workspace level [S73] | Separate warehouses with their own max clusters; not described as isolation in sources read | Athena capacity reservations isolate important queries by workgroup [S77]; Redshift WLM queues [S80] | Reservations and assignments separate workloads [S84] |

## What it means for a nightly ETL plus morning BI

- **Fabric** is the only path where one shared capacity carries both, and overuse shows up later as delays and rejections because of smoothing [S3]. Background smoothing over 24 hours means a heavy night can push next-day interactive work into throttling. Surge protection [S73] and Spark on-demand billing [S75] are the documented ways out.
- **Databricks and BigQuery** queue and add compute. The cost moves to the bill instead of the user's wait time [S76], [S83]. Queue limits exist on both [S76], [S82].
- **AWS** splits it per service: Athena hits a quota error past its limit [S78], while Redshift adds concurrency scaling clusters that are charged only while running [S79].
- **On-prem** has no bursting beyond the hardware. Queueing and isolation are something you configure, for example with Trino resource groups [S85].

## Failure modes from the docs

- Fabric: a capacity in throttled state rejects new Spark jobs instead of queueing them [S74]. Microsoft notes the throttling policy can change [S3].
- Databricks: autoscaling scale-down is limited for Structured Streaming [S56].
- Athena: queued queries count against the quota, so a queue backlog itself causes errors [S78].
- BigQuery: autoscaling only adds slots in steps of 50, and a scale-up failure can fail the job [S83].
- Spark on Kubernetes: dynamic allocation without shuffle tracking or an external shuffle service is not supported [S86].

## Still to verify

- Kubernetes node autoscaling for the on-prem path. Reason: no Kubernetes autoscaler doc read.
- Databricks workload isolation patterns. Reason: no doc read that names isolation directly.
- Behavior under real load on any path. Reason: documentation only, no runs.

Sources: [../sources.md](../sources.md).
