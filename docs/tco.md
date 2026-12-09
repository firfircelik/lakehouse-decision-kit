# TCO model: parametric and scenario based

TCO does not produce a single number. Budgets depend on the customer, so formulas and inputs are parameters, and the three example scenarios are hypothetical. Each real customer enters their own values. No paid platform was run to build this.

## Formulas

Total over horizon T with discount rate r:

```
TCO = sum for t = 1..T of  C_t / (1 + r)^t

C_t = C_compute + C_storage + C_license_or_capacity + C_network + C_operations + C_support + C_migration
```

The same line items are used for every path. Inputs come from the customer or from an official list price, with date and link. No price is fixed in this document. The calculator reads prices from a dated input file ([../tco/parameters.yaml](../tco/parameters.yaml)). Consumption quantities (CU-hours, DBU, node count) are customer input or parameters, not measurements.

The calculator in [../tco/calculator.py](../tco/calculator.py) implements these formulas. Migration is counted once in year 1 and recurring costs are constant per year. A separate growth mode projects compound monthly growth on chosen items to 12, 24 and 36 months (see [../tco/README.md](../tco/README.md)).

The output should never be one figure: for each input, a range, and a sensitivity table that shows which input moves the total most.

## Line items per path (A, B, C)

| Item | A: On-prem K8s | B: Fabric | C: Databricks |
|---|---|---|---|
| Compute | `N_nodes x (hardware / lifetime + kWh x tariff) + colo` | `CU_sku x hours x price_CU_hour` (reservation discount is a separate input) | `sum over workloads (DBU_hours x hours x price_DBU) + VM_hours x price_VM` |
| Storage | `TB_raw x encoding_factor x disk_cost / lifetime` | `GB x price_OneLake` | `GB x price_storage` |
| License and capacity | `support contract (if any)`, software license 0 | `Pro or PPU users x price`, only below F64 [S1] | `commit discount` (contract input) |
| Network and egress | `backup egress GB x price` | `egress GB x price` (by region, parameter) | `egress GB x price` (by cloud provider) |
| Operations | `FTE_ratio x loaded_cost` | `FTE_ratio x loaded_cost` | `FTE_ratio x loaded_cost` |
| Support | `community or commercial support` | `Microsoft support plan` | `Databricks or Microsoft support plan` |
| Utilization | `average_CPU_utilization`, idle hardware raises cost | `capacity_utilization`, an F SKU is billed per second while running [S1] | `autoscaling floor` |
| Migration (one time) | `setup hours x cost` | `migration hours x cost` | `migration hours x cost` |

## Line items per path (D, E)

| Item | D: AWS native | E: GCP native |
|---|---|---|
| Compute | `EMR_hours x (price_EMR + price_EC2) + Athena_TB_scanned x price_TB + Redshift_RPU_hours x price_RPU` | `BQ_TiB_processed x price_TiB` (or `slot_hours x price_slot`) `+ Spark_DCU_hours x price_DCU` |
| Storage | `GB x price_S3_GB_month x 12 + S3 request and S3 Tables maintenance items` | `GB x price_GCS_GB_month x 12 + BigQuery storage (if used)` |
| License | cloud commit discount (contract input) | cloud commit discount (contract input) |
| Operations | `FTE_ratio_D x loaded_cost` | `FTE_ratio_E x loaded_cost` |
| Network, support, migration | Parameter (egress included) | Parameter (egress included) |

Each cell is an example formula, not a measurement or a quote. For scenario s (small, medium, large) the same formula is evaluated with that scenario's inputs.

## Inputs

| Input | Unit | Where it comes from |
|---|---|---|
| Raw data and growth | TB, % per year | Customer |
| Concurrent users and peak hours | people, hours | Customer |
| Operations FTE ratio | FTE | Customer conversation (parameter) |
| Loaded FTE cost | currency per year | Customer |
| CU, DBU and VM unit price | currency per hour | Official price page, dated and linked [S5, S16] |
| Resource consumption per workload | CU-hours, DBU, kWh | Customer or parameter. No platform run is planned |
| Energy tariff, PUE, carbon intensity | kWh, ratio, gCO2/kWh | Customer or local data, TBD |
| Discount rate r and horizon T | ratio, years | Customer finance |

## Price units

Only units and pricing models were collected. Apart from the Databricks list price starting value, the pages read did not show amounts, so amounts stay parameters. See [../tco/parameters.yaml](../tco/parameters.yaml) for the list with source links and read dates.

## Sustainability

Energy is a parameter (tariff, PUE, carbon intensity). Nothing here measures energy. TBD in phase 2.
