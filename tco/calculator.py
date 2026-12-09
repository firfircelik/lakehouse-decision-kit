#!/usr/bin/env python3
"""Parametric TCO calculator for lakehouse-decision-kit.

Reads tco/parameters.yaml (paths, scenarios, price unit sources) and a
user-supplied inputs file, then computes per-path cost with the formulas in
docs/tco.md. It never invents a default: a missing input is an error, or the
path is skipped when --skip-incomplete is given.

Output is an example calculation from the inputs you provide. It is not a
quote, an offer or a measurement.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
DEFAULT_PARAMETERS = HERE / "parameters.yaml"

# Required inputs per path and line item. Every key must be present and
# numeric. Write 0 explicitly when an item does not apply.
REQUIRED = {
    "A": {
        "compute": ["nodes", "hardware_cost_per_node", "hardware_lifetime_years",
                    "kwh_per_node_per_year", "tariff_per_kwh", "colo_per_year"],
        "storage": ["tb_raw", "encoding_factor", "disk_cost_per_tb", "disk_lifetime_years"],
        "license": ["support_contract_per_year"],
    },
    "B": {
        "compute": ["capacity_cu", "hours_per_year", "price_per_cu_hour"],
        "storage": ["gb", "price_per_gb_month"],
        "license": ["pro_or_ppu_users", "price_per_user_per_year"],
    },
    "C": {
        "compute": ["workloads", "vm_hours_per_year", "price_per_vm_hour"],
        "storage": ["gb", "price_per_gb_month"],
        "license": ["commit_discount_per_year"],
    },
    "D": {
        "compute": ["emr_hours_per_year", "price_emr_per_hour", "price_ec2_per_hour",
                    "athena_tb_scanned_per_year", "price_per_tb_scanned",
                    "redshift_rpu_hours_per_year", "price_per_rpu_hour"],
        "storage": ["gb", "price_per_gb_month", "other_storage_items_per_year"],
        "license": ["commit_discount_per_year"],
    },
    "E": {
        "compute": ["bq_tib_processed_per_year", "price_per_tib",
                    "bq_slot_hours_per_year", "price_per_slot_hour",
                    "spark_dcu_hours_per_year", "price_per_dcu_hour"],
        "storage": ["gb", "price_per_gb_month", "other_storage_items_per_year"],
        "license": ["commit_discount_per_year"],
    },
}
COMMON = {
    "network": ["egress_gb_per_year", "price_per_egress_gb"],
    "operations": ["fte_ratio"],
    "support": ["support_per_year"],
    "migration": ["migration_hours", "cost_per_migration_hour"],
}
WORKLOAD_KEYS = ["dbu_per_hour", "hours_per_year", "price_per_dbu"]
SHARED = ["loaded_fte_cost_per_year", "discount_rate", "horizon_years"]

# Inputs that act as a utilisation proxy (how much compute is used).
UTILISATION_KEYS = {
    "A": [("compute", "nodes")],
    "B": [("compute", "hours_per_year")],
    "C": [("compute", "vm_hours_per_year"), ("compute", "workloads[*].hours_per_year")],
    "D": [("compute", "emr_hours_per_year"), ("compute", "athena_tb_scanned_per_year"),
          ("compute", "redshift_rpu_hours_per_year")],
    "E": [("compute", "bq_tib_processed_per_year"), ("compute", "bq_slot_hours_per_year"),
          ("compute", "spark_dcu_hours_per_year")],
}


class InputError(ValueError):
    """Raised when inputs are missing or invalid."""


def load_yaml(path: Path) -> dict:
    with open(path, encoding="utf-8") as fh:
        data = yaml.safe_load(fh)
    if not isinstance(data, dict):
        raise InputError(f"{path}: expected a mapping at the top level")
    return data


def _num(value, where: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise InputError(f"{where}: expected a number, got {value!r}")
    if value < 0:
        raise InputError(f"{where}: negative values are not allowed ({value})")
    return float(value)


def missing_inputs(path_id: str, spec: dict) -> list[str]:
    """Return a list of missing input keys for one path."""
    missing = []
    items = {**REQUIRED[path_id], **COMMON}
    for item, keys in items.items():
        block = spec.get(item)
        if not isinstance(block, dict):
            missing.append(f"{item} (whole block)")
            continue
        for key in keys:
            if block.get(key) is None:
                missing.append(f"{item}.{key}")
    if path_id == "C":
        workloads = (spec.get("compute") or {}).get("workloads")
        if isinstance(workloads, list):
            if not workloads:
                missing.append("compute.workloads (empty list)")
            for i, wl in enumerate(workloads):
                for key in WORKLOAD_KEYS:
                    if not isinstance(wl, dict) or wl.get(key) is None:
                        missing.append(f"compute.workloads[{i}].{key}")
        elif workloads is not None:
            missing.append("compute.workloads (must be a list)")
    return missing


def yearly_costs(path_id: str, spec: dict, loaded_fte_cost: float) -> dict:
    """Annual recurring line items plus one-time migration, per docs/tco.md."""
    w = f"paths.{path_id}"
    c, s, lic = spec["compute"], spec["storage"], spec["license"]
    n = lambda block, key, item: _num(block[key], f"{w}.{item}.{key}")  # noqa: E731

    if path_id == "A":
        compute = (n(c, "nodes", "compute")
                   * (n(c, "hardware_cost_per_node", "compute") / _positive(c, "hardware_lifetime_years", w)
                      + n(c, "kwh_per_node_per_year", "compute") * n(c, "tariff_per_kwh", "compute"))
                   + n(c, "colo_per_year", "compute"))
        storage = (n(s, "tb_raw", "storage") * n(s, "encoding_factor", "storage")
                   * n(s, "disk_cost_per_tb", "storage") / _positive(s, "disk_lifetime_years", w))
        license_ = n(lic, "support_contract_per_year", "license")
    elif path_id == "B":
        compute = (n(c, "capacity_cu", "compute") * n(c, "hours_per_year", "compute")
                   * n(c, "price_per_cu_hour", "compute"))
        storage = n(s, "gb", "storage") * n(s, "price_per_gb_month", "storage") * 12
        license_ = n(lic, "pro_or_ppu_users", "license") * n(lic, "price_per_user_per_year", "license")
    elif path_id == "C":
        compute = sum(
            _num(wl["dbu_per_hour"], f"{w}.compute.workloads[{i}].dbu_per_hour")
            * _num(wl["hours_per_year"], f"{w}.compute.workloads[{i}].hours_per_year")
            * _num(wl["price_per_dbu"], f"{w}.compute.workloads[{i}].price_per_dbu")
            for i, wl in enumerate(c["workloads"])
        ) + n(c, "vm_hours_per_year", "compute") * n(c, "price_per_vm_hour", "compute")
        storage = n(s, "gb", "storage") * n(s, "price_per_gb_month", "storage") * 12
        license_ = -n(lic, "commit_discount_per_year", "license")
    elif path_id == "D":
        compute = (n(c, "emr_hours_per_year", "compute")
                   * (n(c, "price_emr_per_hour", "compute") + n(c, "price_ec2_per_hour", "compute"))
                   + n(c, "athena_tb_scanned_per_year", "compute") * n(c, "price_per_tb_scanned", "compute")
                   + n(c, "redshift_rpu_hours_per_year", "compute") * n(c, "price_per_rpu_hour", "compute"))
        storage = (n(s, "gb", "storage") * n(s, "price_per_gb_month", "storage") * 12
                   + n(s, "other_storage_items_per_year", "storage"))
        license_ = -n(lic, "commit_discount_per_year", "license")
    elif path_id == "E":
        compute = (n(c, "bq_tib_processed_per_year", "compute") * n(c, "price_per_tib", "compute")
                   + n(c, "bq_slot_hours_per_year", "compute") * n(c, "price_per_slot_hour", "compute")
                   + n(c, "spark_dcu_hours_per_year", "compute") * n(c, "price_per_dcu_hour", "compute"))
        storage = (n(s, "gb", "storage") * n(s, "price_per_gb_month", "storage") * 12
                   + n(s, "other_storage_items_per_year", "storage"))
        license_ = -n(lic, "commit_discount_per_year", "license")
    else:
        raise InputError(f"unknown path {path_id}")

    net, ops, sup, mig = spec["network"], spec["operations"], spec["support"], spec["migration"]
    return {
        "compute": compute,
        "storage": storage,
        "license_or_capacity": license_,
        "network": n(net, "egress_gb_per_year", "network") * n(net, "price_per_egress_gb", "network"),
        "operations": n(ops, "fte_ratio", "operations") * loaded_fte_cost,
        "support": n(sup, "support_per_year", "support"),
        "migration_one_time": n(mig, "migration_hours", "migration") * n(mig, "cost_per_migration_hour", "migration"),
    }


def _positive(block: dict, key: str, where: str) -> float:
    v = _num(block[key], f"{where}.{key}")
    if v == 0:
        raise InputError(f"{where}.{key}: must be greater than 0")
    return v


def discounted_total(items: dict, discount_rate: float, horizon_years: int) -> float:
    """TCO = sum_{t=1..T} C_t / (1+r)^t, migration counted in year 1."""
    recurring = sum(v for k, v in items.items() if k != "migration_one_time")
    total = 0.0
    for t in range(1, horizon_years + 1):
        c_t = recurring + (items["migration_one_time"] if t == 1 else 0.0)
        total += c_t / (1 + discount_rate) ** t
    return total


def validate_against_parameters(inputs: dict, parameters: dict) -> None:
    known_paths = set((parameters.get("meta") or {}).get("paths") or {})
    unknown = set(inputs.get("paths") or {}) - known_paths
    if unknown:
        raise InputError(f"unknown path ids in inputs: {sorted(unknown)}; known: {sorted(known_paths)}")
    scenario = inputs.get("scenario")
    scenarios = set(parameters.get("scenarios") or {})
    if scenario is not None and scenario not in scenarios:
        raise InputError(f"scenario {scenario!r} not in parameters.yaml scenarios {sorted(scenarios)}")


def read_shared(inputs: dict) -> tuple[float, float, int]:
    shared = inputs.get("shared")
    if not isinstance(shared, dict):
        raise InputError("missing 'shared' block with " + ", ".join(SHARED))
    missing = [k for k in SHARED if shared.get(k) is None]
    if missing:
        raise InputError("missing shared inputs: " + ", ".join(missing))
    fte = _num(shared["loaded_fte_cost_per_year"], "shared.loaded_fte_cost_per_year")
    r = _num(shared["discount_rate"], "shared.discount_rate")
    t = shared["horizon_years"]
    if isinstance(t, bool) or not isinstance(t, int) or t < 1:
        raise InputError("shared.horizon_years: must be a whole number of years, at least 1")
    return fte, r, t


def compute_all(inputs: dict, parameters: dict, skip_incomplete: bool = False) -> dict:
    """Return {'results': {path: {...}}, 'skipped': {path: [missing]}}."""
    validate_against_parameters(inputs, parameters)
    fte, r, horizon = read_shared(inputs)
    paths = inputs.get("paths") or {}
    if not paths:
        raise InputError("no paths in inputs")
    results, skipped = {}, {}
    for path_id in sorted(paths):
        spec = paths[path_id] or {}
        missing = missing_inputs(path_id, spec)
        if missing:
            if skip_incomplete:
                skipped[path_id] = missing
                continue
            raise InputError(f"path {path_id}: missing inputs: " + ", ".join(missing))
        items = yearly_costs(path_id, spec, fte)
        results[path_id] = {
            "items_per_year": items,
            "tco": discounted_total(items, r, horizon),
        }
    return {"results": results, "skipped": skipped, "horizon_years": horizon, "discount_rate": r}


def _scale(spec: dict, item: str, key: str, factor: float) -> None:
    if key.startswith("workloads[*]."):
        sub = key.split(".", 1)[1]
        for wl in spec[item]["workloads"]:
            wl[sub] = wl[sub] * factor
    else:
        spec[item][key] = spec[item][key] * factor


def sensitivity(inputs: dict, parameters: dict, pct: float, skip_incomplete: bool = False) -> dict:
    """Vary utilisation inputs and ops FTE ratio by +/- pct percent, one at a time."""
    import copy

    base = compute_all(inputs, parameters, skip_incomplete)
    out = {}
    for path_id, res in base["results"].items():
        rows = {}
        for label, targets in (("utilisation", UTILISATION_KEYS[path_id]),
                               ("ops_fte_ratio", [("operations", "fte_ratio")])):
            row = {}
            for sign in (-1, 1):
                mod = copy.deepcopy(inputs)
                mod["paths"] = {path_id: mod["paths"][path_id]}
                for item, key in targets:
                    _scale(mod["paths"][path_id], item, key, 1 + sign * pct / 100)
                row["minus" if sign < 0 else "plus"] = compute_all(mod, parameters)["results"][path_id]["tco"]
            rows[label] = row
        out[path_id] = {"base": res["tco"], "variations": rows}
    return {"pct": pct, "paths": out, "skipped": base["skipped"]}


GROWTH_ITEMS = ("compute", "storage", "network")
GROWTH_MONTHS = (12, 24, 36)


def read_growth(inputs: dict) -> tuple[float, list[str]]:
    """Read the growth block. Both keys are required; nothing is assumed."""
    g = inputs.get("growth")
    if not isinstance(g, dict):
        raise InputError("missing 'growth' block with monthly_growth_pct and applies_to")
    missing = [k for k in ("monthly_growth_pct", "applies_to") if g.get(k) is None]
    if missing:
        raise InputError("missing growth inputs: " + ", ".join(missing))
    pct = g["monthly_growth_pct"]
    if isinstance(pct, bool) or not isinstance(pct, (int, float)):
        raise InputError(f"growth.monthly_growth_pct: expected a number, got {pct!r}")
    if pct <= -100:
        raise InputError("growth.monthly_growth_pct: must be greater than -100")
    items = g["applies_to"]
    if not isinstance(items, list) or not items:
        raise InputError("growth.applies_to: expected a non-empty list")
    bad = [i for i in items if i not in GROWTH_ITEMS]
    if bad:
        raise InputError(f"growth.applies_to: unknown items {bad}; allowed: {list(GROWTH_ITEMS)}")
    return float(pct), list(items)


def growth_projection(inputs: dict, parameters: dict, skip_incomplete: bool = False) -> dict:
    """Project yearly run-rate at months 12, 24 and 36 with compound monthly growth.

    Items listed in growth.applies_to grow by (1 + g)^m; other recurring items
    stay flat. Also returns the undiscounted cumulative cost over each horizon,
    summed month by month (monthly cost = yearly run-rate / 12), with migration
    added once.
    """
    pct, grow_items = read_growth(inputs)
    base = compute_all(inputs, parameters, skip_incomplete)
    g = pct / 100
    out = {}
    for path_id, res in base["results"].items():
        items = res["items_per_year"]
        growing = sum(items[i] for i in grow_items)
        flat = sum(v for k, v in items.items() if k not in grow_items and k != "migration_one_time")
        run_rate = {m: flat + growing * (1 + g) ** m for m in GROWTH_MONTHS}
        cumulative = {}
        for horizon in GROWTH_MONTHS:
            total = sum((flat + growing * (1 + g) ** m) / 12 for m in range(horizon))
            cumulative[horizon] = total + items["migration_one_time"]
        out[path_id] = {"run_rate_month_0": flat + growing, "run_rate": run_rate, "cumulative": cumulative}
    return {"monthly_growth_pct": pct, "applies_to": grow_items, "paths": out, "skipped": base["skipped"]}


def _fmt(v: float) -> str:
    return f"{v:,.2f}"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("inputs", type=Path, help="YAML file with your inputs (see tco/examples)")
    ap.add_argument("--parameters", type=Path, default=DEFAULT_PARAMETERS)
    ap.add_argument("--skip-incomplete", action="store_true", help="skip paths with missing inputs instead of failing")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--sensitivity", type=float, metavar="PCT", help="vary utilisation and ops FTE ratio by +/- PCT percent")
    mode.add_argument("--growth", action="store_true", help="project run-rate and cumulative cost at 12, 24 and 36 months using the growth block")
    args = ap.parse_args(argv)
    try:
        parameters = load_yaml(args.parameters)
        inputs = load_yaml(args.inputs)
        label = inputs.get("label")
        currency = inputs.get("currency", "(currency not set)")
        print("Example calculation, not a quote or a measurement.")
        if label:
            print(f"Inputs label: {label}")
        if args.growth:
            res = growth_projection(inputs, parameters, args.skip_incomplete)
            print(f"Growth: {res['monthly_growth_pct']}% per month on {', '.join(res['applies_to'])} ({currency}, undiscounted)")
            for p, d in res["paths"].items():
                print(f"  {p}: yearly run-rate now {_fmt(d['run_rate_month_0'])}")
                for m in GROWTH_MONTHS:
                    print(f"     month {m:>2}: run-rate {_fmt(d['run_rate'][m])}   cumulative {_fmt(d['cumulative'][m])}")
            skipped = res["skipped"]
        elif args.sensitivity is not None:
            res = sensitivity(inputs, parameters, args.sensitivity, args.skip_incomplete)
            print(f"Sensitivity: +/- {res['pct']}% ({currency}, discounted TCO)")
            for p, d in res["paths"].items():
                print(f"  {p}: base {_fmt(d['base'])}")
                for name, row in d["variations"].items():
                    print(f"     {name:<14} -{res['pct']}%: {_fmt(row['minus'])}   +{res['pct']}%: {_fmt(row['plus'])}")
            skipped = res["skipped"]
        else:
            res = compute_all(inputs, parameters, args.skip_incomplete)
            print(f"Horizon {res['horizon_years']} years, discount rate {res['discount_rate']} ({currency})")
            for p, d in res["results"].items():
                print(f"  {p}: discounted TCO {_fmt(d['tco'])}")
                for k, v in d["items_per_year"].items():
                    print(f"     {k:<20} {_fmt(v)}")
            skipped = res["skipped"]
        for p, miss in skipped.items():
            print(f"  {p}: skipped, missing inputs: {', '.join(miss)}")
    except (InputError, OSError, yaml.YAMLError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
