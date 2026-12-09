# Scorecard

`scorecard.csv` has one row per path and criterion (5 paths x 6 criteria = 30 rows).

- `proposed_weight` comes from [../docs/criteria.md](../docs/criteria.md) and is a proposal.
- Scores follow [../docs/scoring-rubric.md](../docs/scoring-rubric.md).
- Phase 2a filled 13 of 30 cells. Every filled cell has `basis` = "documented capability", evidence tag K and the source IDs in `evidence_sources` ([../sources.md](../sources.md)). None is measured.
- The other 17 cells are TBD, with the reason in `note`: cost and operations need customer inputs, performance needs a measurement, and on the on-prem path governance and AI depend on components the customer picks.
- `evidence_tag` values: K (sourced documentation), O (own measurement), M (customer input), V (assumption).
- Do not commit customer-specific copies of this file.
