# Criteria, weights and scoring

The weights below are **proposals**, not measured values. They are adjusted in each customer conversation, and the reason for each adjustment is written down.

## Criteria

| Criterion | Proposed weight | Evidence source | Veto |
|---|---:|---|---|
| Cost (TCO) and sustainability | 25 | Parametric calculator and scenarios ([tco.md](tco.md)), energy in kWh as a parameter | Budget ceiling exceeded |
| Governance and security | 20 | Documented policy coverage (comparison D3), audit, lineage | Mandatory data residency not met |
| Operational load and team skills | 15 | Customer input: team, skills, operating hours (parameters) | None |
| Lock-in and exit cost | 15 | Open format support, documented portability (D4, optional) | None |
| AI readiness | 15 | Agent access model, vector search, model serving coverage | None |
| Performance | 10 | My own single-node measurements and a documented capability comparison (D1, D2). There is no shared measurement across the five paths. | None |

Weights sum to 100.

## Veto criteria

Two criteria can remove a path before any scoring:

1. **Data residency or sovereignty.** If the customer must keep data in a given country, on-prem, or away from a given provider, any path that cannot meet it is dropped.
2. **Budget ceiling.** If the modelled TCO range for a path sits above the customer's ceiling, it is dropped.

A path that fails a veto is not scored. It is listed with the reason.

## Scoring method

Path score:

```
S_path = sum over criteria of ( w_i * s_i,path ),   with sum of w_i = 100
```

1. Scores run from 1 to 5. The rubric for each cell is written before scoring.
2. Every score carries an evidence tag: K (sourced documentation), O (my own measurement), M (customer input), V (assumption). Scores supported only by V are reported separately.
3. Paths that fail a veto are not scored.
4. Sensitivity: move each weight by 10 points. If the ranking changes, the recommendation is written as conditional.

## Limits

- Document-based comparison does not show how a platform behaves under real load. Fabric, Databricks, AWS and GCP runtimes, capacity behavior and governance enforcement are not measured here.
- Because of that, performance scores get evidence tag K or V, never O. My own measurements exist only for single-node open source engines (see [evidence-and-gaps.md](evidence-and-gaps.md)).
- The rubric with 1 to 5 anchors is in [scoring-rubric.md](scoring-rubric.md).
