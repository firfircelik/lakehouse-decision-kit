# lakehouse-decision-kit

A decision framework for choosing a lakehouse platform for a specific customer, written from an architect's seat: which path fits, why, and under which conditions it would be the wrong one.

**Status: phase 1, work in progress.** Criteria, scorecard skeleton, customer questions, TCO formulas, the first two comparisons and reference diagrams are here. Most scores and several comparison cells are still TBD, and they are marked that way on purpose.

Author: Firat Celik, https://firatcelik.tech

## Thesis

Lakehouse platform choice is decided less by engine speed and more by the customer's constraints: data residency and sovereignty, team skills, existing cloud commitments (Azure, AWS, Google Cloud), Microsoft licensing, governance needs and exit cost.

Speed matters, but for many customers the real difference between these paths may show up in operational load and total cost. That is a hypothesis. The kit tests it with parametric, customer-specific TCO scenarios and with a sourced capability comparison. It does not need any paid platform run.

## The five paths

| Path | What it is |
|---|---|
| A | On-prem Kubernetes open lakehouse: Ceph via Rook with the S3 RGW as the primary object store, SeaweedFS as the light alternative, Iceberg, Spark and Trino. MinIO OSS is noted as archived. |
| B | Microsoft Fabric (OneLake) |
| C | Databricks (offered on Azure, AWS and Google Cloud) |
| D | AWS native: S3 or S3 Tables with Iceberg, Glue, Athena, EMR, Redshift, Lake Formation |
| E | GCP native: Cloud Storage with BigLake Iceberg, BigQuery, Dataproc or Serverless for Apache Spark, Dataplex (now Knowledge Catalog) |

Iceberg is the primary table format. Delta is kept as the comparison on the Databricks and Fabric side.

## Who this is for

Customer CTOs, CDOs and data leaders first, platform engineers second.

## How to use it

```mermaid
flowchart LR
  q[Customer questions] --> v[Veto criteria<br/>residency, budget ceiling]
  v --> s[Weighted scoring]
  s --> t[TCO per scenario]
  t --> d[Sensitivity analysis]
  d --> o[Recommendation and risk note]
```

1. Go through [docs/customer-questions.md](docs/customer-questions.md) with the customer.
2. Apply the veto criteria. A path that fails a veto is not scored. See [docs/criteria.md](docs/criteria.md).
3. Score the remaining paths in [scoring/scorecard.csv](scoring/scorecard.csv), with an evidence tag on every score.
4. Work out TCO per scenario with the formulas in [docs/tco.md](docs/tco.md) and the inputs in [tco/parameters.yaml](tco/parameters.yaml).
5. Move each weight by 10 points. If the ranking changes, write the recommendation as conditional.
6. Write the recommendation together with the risk note: what would make it wrong.

Customer-specific weights, scores and inputs stay private and are never committed here.

## Repo map

| Path | Content |
|---|---|
| [docs/criteria.md](docs/criteria.md) | Criteria, proposed weights, veto criteria, scoring method |
| [docs/customer-questions.md](docs/customer-questions.md) | Discovery questions and the criteria they feed |
| [docs/tco.md](docs/tco.md) | TCO formulas per path, inputs, price units |
| [docs/evidence-and-gaps.md](docs/evidence-and-gaps.md) | What my own earlier benchmarks cover, and what nothing here measures |
| [scoring/scorecard.csv](scoring/scorecard.csv) | 5 paths x 6 criteria, scores TBD |
| [tco/parameters.yaml](tco/parameters.yaml) | Three hypothetical scenarios and price units with sources |
| [comparisons/D1-medallion.md](comparisons/D1-medallion.md) | Bronze/Silver/Gold support per path and format (documented capability) |
| [comparisons/iceberg-support.md](comparisons/iceberg-support.md) | Documented Iceberg support per path |
| [comparisons/capability-matrix.md](comparisons/capability-matrix.md) | The sourced comparison matrix across all dimensions |
| [architectures/](architectures) | Mermaid reference diagrams for the five paths (AWS and GCP are drafts) |
| [sources.md](sources.md) | Every source, with the date it was read |

## Evidence labels

Every score and every matrix cell carries one of these:

- **K**: sourced documentation
- **O**: my own measurement
- **M**: customer input
- **V**: assumption

A score backed only by V is shown separately in any report. Anything not yet checked says "to verify" or "TBD". Nothing is filled in to look complete.

## Delivery

1. This repo (open, PRs welcome).
2. Later: a small client-side tool at firatcelik.tech/decision-kit. It runs in the browser, stores no customer data, and reads prices from a dated, sourced input file.
3. Later: a 2 hour customer workshop format that uses the same tool.

Productizing this beyond that is deliberately postponed.

## Disclaimer

- Everything here is example calculation and documented capability. It is not a quote, an offer or a measurement.
- No paid platform was run for this kit. Fabric, Databricks, AWS and GCP runtime performance is not measured.
- This is personal open-source work. It contains no customer names and no customer data.
- All sources were read on 2026-12-09. Vendor pages change, so check the source before relying on a claim.

## License

Code and configuration: Apache-2.0, see [LICENSE](LICENSE). Documentation and written content (the `.md` files): CC BY 4.0, https://creativecommons.org/licenses/by/4.0/.

Contributions are welcome, see [CONTRIBUTING.md](CONTRIBUTING.md).
