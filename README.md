# lakehouse-decision-kit

A decision framework for choosing a lakehouse platform for a specific customer, written from an architect's seat: which path fits, why, and under which conditions it would be the wrong one.

**Status: phase 2b done (2026-12-09), work in progress.**

- Phase 1: criteria, customer questions, TCO formulas, capability matrix, Iceberg check, reference diagrams.
- Phase 2a: open items re-checked against the official docs, with two phase 1 claims corrected (see [comparisons/iceberg-support.md](comparisons/iceberg-support.md)). D1 now covers every layer of all five paths. Added a scoring rubric and 13 of 30 scores, all documented capability and none measured, plus a TCO calculator with tests.
- Phase 2b: comparisons D2 (capacity), D3 (governance, 60 cells) and D4 (portability and exit); the remaining cheap "to verify" items closed from docs; a monthly data-growth mode in the calculator; an optional free-trial protocol (O1, not run); 2 hour workshop material; a client-side static tool with parity tests against the Python calculator (built, not deployed); first article drafts (unpublished).
- Next: whatever the open items in [docs/evidence-and-gaps.md](docs/evidence-and-gaps.md) need, plus review of the drafts and the tool.

Cells still marked TBD or "to verify" are left that way on purpose.

Author: Firat Celik, https://firatcelik.tech

## Thesis

Lakehouse platform choice is decided less by engine speed and more by the customer's constraints: data residency and sovereignty, team skills, existing cloud commitments (Azure, AWS, Google Cloud), Microsoft licensing, governance needs and exit cost.

Speed matters, but for many customers the real difference between these paths may show up in operational load and total cost. That is a hypothesis. The kit tests it with parametric, customer-specific TCO scenarios and with a sourced capability comparison. It does not need any paid platform run.

**Demo (GitHub Pages, published from the `gh-pages` branch):** https://firfircelik.github.io/lakehouse-decision-kit/

Refresh the demo after changing `tool/`: run `python3 tool/build_data.py` and commit it if `tool/data.js` changed, then copy the contents of `tool/` to the root of the `gh-pages` branch, keep the empty `.nojekyll`, and push `gh-pages`.

Demo: illustrative, documentation-based, not advice. Example inputs are fake.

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
| [docs/scoring-rubric.md](docs/scoring-rubric.md) | What 1 to 5 means per criterion, with observable anchors |
| [tco/calculator.py](tco/calculator.py) | Parametric TCO calculator with sensitivity and monthly growth modes, see [tco/README.md](tco/README.md) |
| [docs/evidence-and-gaps.md](docs/evidence-and-gaps.md) | What my own earlier benchmarks cover, and what nothing here measures |
| [scoring/scorecard.csv](scoring/scorecard.csv) | 5 paths x 6 criteria; 13 documented-capability scores, 17 TBD |
| [tco/parameters.yaml](tco/parameters.yaml) | Three hypothetical scenarios and price units with sources |
| [comparisons/D1-medallion.md](comparisons/D1-medallion.md) | How each path builds Bronze, Silver and Gold, with documented trade-offs and failure modes |
| [comparisons/iceberg-support.md](comparisons/iceberg-support.md) | Documented Iceberg support per path |
| [comparisons/D2-capacity.md](comparisons/D2-capacity.md) | Bursting, smoothing, throttling or queueing, autoscaling and isolation per path |
| [comparisons/D3-governance.md](comparisons/D3-governance.md) | Policy coverage: path x access method x policy type (60 cells) |
| [comparisons/D4-portability.md](comparisons/D4-portability.md) | Formats, catalog and policy export, egress and exit programs, lock-in points |
| [docs/o1-trial-check.md](docs/o1-trial-check.md) | Optional zero-cost trial check protocol (not run) |
| [workshop/](workshop) | 2 hour workshop: agenda, facilitator guide, exercise sheet, slides outline |
| [tool/](tool) | Client-side static tool: weights, vetoes, scorecard, TCO, sensitivity, growth (not deployed) |
| [drafts/](drafts) | Unpublished article and LinkedIn drafts |
| [comparisons/capability-matrix.md](comparisons/capability-matrix.md) | The sourced comparison matrix across all dimensions |
| [architectures/](architectures) | Mermaid reference diagrams for the five paths (AWS and GCP are drafts) |
| [sources.md](sources.md) | Every source, with the date it was read |

## TCO calculator

Python 3.9+ with PyYAML. Every number comes from your inputs file; there are no defaults.

```
pip install pyyaml pytest
python3 tco/calculator.py tco/examples/example-inputs.yaml
python3 tco/calculator.py tco/examples/example-inputs.yaml --sensitivity 20
python3 tco/calculator.py tco/examples/example-inputs.yaml --growth
python3 -m pytest -q tests
```

`--growth` projects the yearly run-rate at months 12, 24 and 36 from `growth.monthly_growth_pct` and `growth.applies_to` in the inputs file (no default growth). The tests include a parity check that runs `tool/calc.js` in Node against the Python results; it is skipped if Node is not installed.

The example file is made up and labelled "illustrative inputs, not real prices". Missing inputs stop the run with the exact key, or skip the path with `--skip-incomplete`. Details in [tco/README.md](tco/README.md).

## Evidence labels

Every score and every matrix cell carries one of these:

- **K**: sourced documentation
- **O**: my own measurement
- **M**: customer input
- **V**: assumption

A score backed only by V is shown separately in any report. Anything not yet checked says "to verify" or "TBD". Nothing is filled in to look complete.

## Delivery

1. This repo (open, PRs welcome).
2. A small client-side tool, built in [tool/](tool) and planned for firatcelik.tech/decision-kit. It runs in the browser, makes no network requests, stores no customer data, and takes all prices from your inputs. Published as a demo on GitHub Pages from the `gh-pages` branch: https://firfircelik.github.io/lakehouse-decision-kit/.
3. A 2 hour customer workshop format in [workshop/](workshop) that uses the same questions, scorecard and calculator.

Productizing this beyond that is deliberately postponed.

## Disclaimer

- Everything here is example calculation and documented capability. It is not a quote, an offer or a measurement.
- No paid platform was run for this kit. Fabric, Databricks, AWS and GCP runtime performance is not measured. Scores are documented capability, not measurements.
- This is personal open-source work. It contains no customer names and no customer data.
- All sources were read on 2026-12-09 (key pages re-read in full in phase 2a). Vendor pages change, so check the source before relying on a claim.

## License

Code and configuration: Apache-2.0, see [LICENSE](LICENSE). Documentation and written content (the `.md` files): CC BY 4.0, https://creativecommons.org/licenses/by/4.0/.

Contributions are welcome, see [CONTRIBUTING.md](CONTRIBUTING.md).
