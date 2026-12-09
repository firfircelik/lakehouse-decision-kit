# Exercise sheet

Fill in during the workshop. Ranges are fine. This sheet stays with the customer.

## 1. Constraints

| Question | Answer |
|---|---|
| Raw data today (TB) and yearly growth | |
| Largest single table | |
| Latency need: batch, hourly, near real time, streaming | |
| BI users, peak hours, overlap with night loads | |
| Team: Spark, SQL, Kubernetes, Python, platform team | |
| Can data leave the country or go to a cloud? Regulation (GDPR, KVKK, sector) | |
| Microsoft licensing: EA, Power BI Pro/PPU/Premium, Azure commitment | |
| Other cloud commitments (AWS, Google Cloud), remaining amount, covered services | |
| Where data lives today; who pays egress if it moves | |
| On-prem mandate or provider restrictions | |
| Single cloud or multi-cloud | |
| Source systems and migration window | |
| Governance needs: MDM, row and column security, audit, lineage | |
| AI use: agent access, vector search, on-prem requirement | |
| Carbon reporting, energy source, data center capacity | |
| CAPEX or OPEX, budget ceiling, predictability | |
| Support, SLA, contract length | |

## 2. Veto check

| Path | Residency or sovereignty | Budget ceiling | In or out | Condition |
|---|---|---|---|---|
| A On-prem K8s | | | | |
| B Fabric | | | | |
| C Databricks | | | | |
| D AWS native | | | | |
| E GCP native | | | | |

## 3. Weights (sum 100)

| Criterion | Proposal | Agreed | Reason for change |
|---|---:|---:|---|
| Cost (TCO) and sustainability | 25 | | |
| Governance and security | 20 | | |
| Operational load and team skills | 15 | | |
| Lock-in and exit cost | 15 | | |
| AI readiness | 15 | | |
| Performance | 10 | | |

## 4. Scores (1 to 5, with evidence tag K, O, M or V)

Documented scores come from the kit. Fill the empty cells with the customer and tag them.

| Criterion | A | B | C | D | E |
|---|---|---|---|---|---|
| Cost (TCO) and sustainability | | | | | |
| Governance and security | | 4 K | 4 K | 3 K | 4 K |
| Operational load and team skills | | | | | |
| Lock-in and exit cost | 5 K | 4 K | 4 K | 5 K | 4 K |
| AI readiness | | 4 K | 5 K | 4 K | 4 K |
| Performance | | | | | |

## 5. TCO inputs and results

Inputs go into a private copy of `tco/examples/example-inputs.yaml` (replace every value). Record here:

| Path | Discounted TCO (low inputs) | Discounted TCO (high inputs) | Top sensitivity driver | Run-rate at month 36 (growth mode) |
|---|---|---|---|---|
| A | | | | |
| B | | | | |
| C | | | | |
| D | | | | |
| E | | | | |

## 6. Result

- Leading path:
- Stable under plus and minus 10 on each weight? If not, the condition:
- Risk note (what would make this wrong):
- To measure next, and who:
