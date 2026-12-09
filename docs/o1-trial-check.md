# O1: Optional free-trial verification protocol

**Status: protocol only. Not run.** O1 is optional and never a prerequisite for the kit. It exists to check, on a free trial, that a small number of documented claims hold as written. It does not measure performance and its results are never presented as benchmarks.

## Hard rules

1. **Zero cost.** Run only on a trial or free tier that cannot bill. If any step would require entering payment details for charges, converting to paid, or exceeding trial credit, stop and record "not run, would incur cost".
2. **New accounts only where the offer says so.** Fabric trial capacity [S4], Databricks trial credits valid 14 days [S61], AWS Free Tier credit for new customers [S25], Google Cloud 90 day, 300 USD trial for new customers [S37]. Whether an existing account qualifies is still to verify, so check the offer page on the day.
3. **No customer data.** Synthetic or public data only.
4. **One size, one format, one repetition.** It is a smoke check, not a crossed experiment.
5. **Everything dated.** Each result records date, region, product version or runtime, and the doc URL it checks.

## What gets checked

Only claims that matter for the kit's thesis and are cheap to observe:

| ID | Path | Claim to check | Doc |
|---|---|---|---|
| O1-B1 | Fabric | An external Iceberg client can commit to a native Iceberg table through the OneLake Iceberg REST endpoint, and cannot commit to the virtual Iceberg metadata of a Delta table | [S45] |
| O1-B2 | Fabric | A CLS rule makes `select *` fail on the SQL analytics endpoint and return only allowed columns in Spark | [S90] |
| O1-B3 | Fabric | An RLS rule on a native Iceberg table written through the OneLake REST catalog filters rows (treated as virtualized Iceberg) rather than blocking the table | [S90], [S40] |
| O1-C1 | Databricks | A managed Iceberg table is writable from an external Iceberg client; a table with a row filter is not reachable through the Iceberg REST catalog | [S42], [S72] |
| O1-D1 | AWS | Athena reads a Delta table registered in Glue and rejects writes | [S49] |
| O1-D2 | AWS | A Lake Formation column restriction is applied to an Athena SQL read | [S94] |
| O1-E1 | GCP | An Iceberg table created through the REST catalog accepts a write from open source Spark, and a row access policy cannot be applied to it | [S44] |

## Procedure per check

1. Confirm the trial is active and the remaining credit, and screenshot it.
2. Create the smallest object needed (one table, a few synthetic rows, one policy).
3. Run the operation the doc describes, once.
4. Record the outcome as **matches doc**, **differs from doc** or **could not test** (with reason).
5. Delete everything created. Record that cleanup was done.
6. If the outcome differs from the doc, re-read the doc page the same day before writing anything.

## Result record

```
check_id:
date:            # YYYY-MM-DD
region:
product_version:
doc_url:
doc_read_date:
outcome:         # matches doc | differs from doc | could not test
evidence:        # screenshot file names, query text, error text
cost_check:      # trial credit before and after
cleanup_done:    # yes | no
notes:
```

Results would go in `optional_trial/o1/` with one file per check. That folder does not exist yet because nothing has been run.

## What O1 cannot show

Behavior under load, cost at scale, multi-user policy behavior and anything that needs a paid SKU. Those stay documented capability or customer measurements.
