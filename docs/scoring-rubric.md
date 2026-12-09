# Scoring rubric

Each criterion is scored 1 to 5 per path. The anchors below are observable: you can check them against a document, a customer answer or a measurement. A score is only entered when the evidence for its anchor exists.

Scores in [../scoring/scorecard.csv](../scoring/scorecard.csv) filled in phase 2a are all **documented capability**: they say what official documentation describes, read on 2026-12-09. None of them is measured. Customer-dependent criteria stay TBD until a customer fills them.

When a path sits between two anchors, take the lower score and write why in the note column.

## Cost (TCO) and sustainability (weight 25, proposal)

Evidence: the TCO calculator run with customer inputs, compared across the paths that passed the veto.

| Score | Anchor |
|---|---|
| 5 | Lowest discounted TCO of the remaining paths, and still lowest across the sensitivity range |
| 4 | Within 10% of the lowest, ranking stable under sensitivity |
| 3 | Within 25% of the lowest, or lowest but the ranking flips under sensitivity |
| 2 | More than 25% above the lowest |
| 1 | More than 50% above the lowest, or energy and carbon inputs cannot be provided where the customer needs them reported |

Not scorable from documentation. Stays TBD until there are customer inputs. The 10, 25 and 50% bands are proposals, to be adjusted with the customer.

## Governance and security (weight 20, proposal)

Evidence: official docs on access control, fine-grained security, lineage and audit.

| Score | Anchor |
|---|---|
| 5 | Row-level security, column-level security, masking or labels, lineage and audit all documented; the same policy applies across engines; no documented gap for the kit's primary format (Iceberg) |
| 4 | Row and column security documented and applied across more than one engine or access path, plus at least one of lineage, audit or labels; or everything in 5 but with a documented gap |
| 3 | Row and column security documented for one engine or table type only, with documented gaps elsewhere |
| 2 | Only table or object level access documented |
| 1 | No policy layer documented; it has to be assembled |

## Operational load and team skills (weight 15, proposal)

Evidence: customer answers on team and skills, plus documented operational duties.

| Score | Anchor |
|---|---|
| 5 | The customer's current team can run it without hiring; the provider runs storage, compute and upgrades |
| 4 | Small skill gap covered by training; most infrastructure run by the provider |
| 3 | Needs one new skill area (for example Kubernetes or a second cloud) or a part-time platform role |
| 2 | Needs a dedicated platform team the customer does not have yet |
| 1 | Needs a platform team and skills the customer cannot hire or fund |

Depends on the customer. Stays TBD.

## Lock-in and exit cost (weight 15, proposal)

Evidence: docs on table format, storage ownership and external engine access. Pipeline, policy and catalog object portability is D4 and is not covered yet, so 5 here does not mean exit is cheap.

| Score | Anchor |
|---|---|
| 5 | Data in an open table format in storage the customer controls; external engines can read and write through an open catalog API; no documented write restriction for the primary format |
| 4 | Open format and external read and write documented, with documented restrictions for some table types or storage modes |
| 3 | Open format and external read documented; external write not documented or not supported |
| 2 | Proprietary format with a documented export path |
| 1 | No documented open access or export |

## AI readiness (weight 15, proposal)

Evidence: docs on vector search, in-platform ML or LLM functions, model serving and agent tooling.

| Score | Anchor |
|---|---|
| 5 | Vector search, model serving and agent tooling documented in the platform, governed by the same catalog as the data |
| 4 | Vector search and in-platform ML or LLM functions documented |
| 3 | One of vector search or in-platform ML or LLM functions documented |
| 2 | Only integration with an external AI service documented |
| 1 | Nothing documented; to be assembled |

## Performance (weight 10, proposal)

Evidence: measurements on the customer's workload, or at least a comparable measured workload. The kit has none across the five paths.

| Score | Anchor |
|---|---|
| 5 | Meets the customer's latency and concurrency targets with headroom in a measured test |
| 4 | Meets the targets in a measured test, little headroom |
| 3 | Meets the targets only with tuning or a larger size than planned |
| 2 | Misses one target in a measured test |
| 1 | Misses several targets |

Stays TBD. The kit does not score performance from documentation.

## Evidence tags

K sourced documentation, O own measurement, M customer input, V assumption. Phase 2a scores all carry K.
