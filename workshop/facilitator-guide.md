# Facilitator guide

## Before the session

- Send the customer questions ([../docs/customer-questions.md](../docs/customer-questions.md)) a week ahead. Ask for ranges where exact numbers are not known.
- Prepare a private copy of the scorecard and an inputs file outside this repo. Never commit customer files here.
- Re-check the dates in [../sources.md](../sources.md). If a source is older than you are comfortable with, re-read the page before the session.
- Have the calculator running locally or the static tool in `tool/` open in a browser, with no network needed.

## Ground rules to state at the start

1. Scores from the kit are **documented capability**. Nothing in the kit is a measurement of the customer's workload.
2. TCO output is an **example calculation from the customer's own inputs**. It is not a quote.
3. Every changed weight gets a written reason.
4. A path that fails a veto is out, whatever its score.

## Block notes

**Constraints (25 min).** Spend most of the time on the questions that can veto a path: residency and sovereignty, on-prem mandate, budget ceiling. Then existing commitments (Azure, AWS, Google Cloud, Microsoft licensing), because they move TCO most in practice. Write answers as the customer says them, then translate them into kit inputs.

**Veto check (10 min).** Read each veto out loud against each path. If the answer is "maybe", keep the path and note the condition.

**Weights (20 min).** Start from the proposals in [../docs/criteria.md](../docs/criteria.md). Ask "what would make you regret this choice in three years?" Those answers usually point to the weight that should move. Keep the sum at 100.

**Scoring (20 min).** Walk through the 13 documented cells and their sources so the customer sees where each number comes from. Fill operations with the customer, using the rubric anchors. Mark every customer-supplied score with evidence tag M, and assumptions with V.

**TCO (15 min).** Use ranges, not single numbers. Run the calculator once with low inputs and once with high inputs, then `--sensitivity` and `--growth`. Report the driver that moves the total most, not just the total.

**Sensitivity and risk (10 min).** Move each weight by 10. If the leader changes, the recommendation is conditional and the condition must be written down. Add the failure modes from D1 to D4 that apply to the leading path.

## Common traps

- Picking a platform from a benchmark. The kit has no shared measurement across the five paths.
- Treating "supports Iceberg" as "open". Check write access and governance per path ([../comparisons/iceberg-support.md](../comparisons/iceberg-support.md), [../comparisons/D3-governance.md](../comparisons/D3-governance.md)).
- Ignoring capacity behavior. A shared capacity can turn a heavy night into slow mornings ([../comparisons/D2-capacity.md](../comparisons/D2-capacity.md)).
- Believing egress waivers make exit cheap. They cover transfer fees, not re-platforming ([../comparisons/D4-portability.md](../comparisons/D4-portability.md)).

## After the session

Deliver a short note: agreed weights with reasons, vetoed paths, the scorecard with evidence tags, TCO ranges with the top driver, the recommendation (stable or conditional), its risk note, and the list of things to measure next. Keep it with the customer, not in this repo.
