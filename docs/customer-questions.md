# Customer questions

Questions for the discovery conversation, and the criteria each answer feeds.

| Topic | Question | Criteria affected |
|---|---|---|
| Data volume | How many TB of raw data today, what is the yearly growth, which is the largest single table? | TCO, performance |
| Latency | Batch, hourly, or near real time? Is streaming needed? | Performance, operations |
| Concurrency | How many BI users, and when do peak hours and night loads overlap? | Performance, TCO |
| Team skills | How many people know Spark, SQL, Kubernetes, Python? Is there a platform team? | Operations |
| Regulation and residency | Can data leave the country or go to a cloud? Is there an air-gapped environment, GDPR, KVKK or sector regulation? | Veto, governance |
| Microsoft licensing | Is there an Enterprise Agreement, Power BI Pro, PPU or Premium ownership, or an Azure spend commitment? | TCO, Fabric fit |
| Existing cloud commitment | Is there a term spend commitment with AWS, Google Cloud or Azure (for example MACC, EDP, CUD)? How much is left and which services does it cover? | TCO, cloud path choice |
| Where the data lives today | In which cloud or data center is the data now? If it moves, whose budget pays the egress? | TCO, exit |
| Sovereignty and on-prem need | Must data stay in the country? Is there a policy against a given provider or country? Is on-prem mandatory? | Veto, governance |
| Multi-cloud strategy | Single cloud or multi-cloud? Is a multi-cloud layer such as Databricks wanted? | Lock-in, operations |
| Existing systems | What are the sources: SAP, SQL Server, on-prem DWH? What is the migration window? | Operations, exit |
| Governance | Are there expectations for MDM, row and column security, audit, lineage? | Governance |
| AI use | With what authority will agents access the data? Must vector search or model serving be on-prem? | AI readiness, veto |
| Sustainability | Is carbon reporting required? What are the energy source and the existing data center capacity? | TCO and sustainability |
| Budget | CAPEX or OPEX? What is the budget ceiling and the need for predictability? | TCO, veto |
| Support and exit | Is 24/7 support, an SLA or a vendor lock-in policy required? What is the contract length? | Operations, lock-in |
