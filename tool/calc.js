/* lakehouse-decision-kit: calculation logic for the static tool.
 * Mirrors tco/calculator.py. No defaults: missing inputs raise InputError.
 * Works in the browser (window.DecisionKit) and in Node (module.exports).
 * Output is an example calculation, not a quote or a measurement.
 */
(function (root) {
  "use strict";

  const REQUIRED = {
    A: {
      compute: ["nodes", "hardware_cost_per_node", "hardware_lifetime_years",
        "kwh_per_node_per_year", "tariff_per_kwh", "colo_per_year"],
      storage: ["tb_raw", "encoding_factor", "disk_cost_per_tb", "disk_lifetime_years"],
      license: ["support_contract_per_year"],
    },
    B: {
      compute: ["capacity_cu", "hours_per_year", "price_per_cu_hour"],
      storage: ["gb", "price_per_gb_month"],
      license: ["pro_or_ppu_users", "price_per_user_per_year"],
    },
    C: {
      compute: ["workloads", "vm_hours_per_year", "price_per_vm_hour"],
      storage: ["gb", "price_per_gb_month"],
      license: ["commit_discount_per_year"],
    },
    D: {
      compute: ["emr_hours_per_year", "price_emr_per_hour", "price_ec2_per_hour",
        "athena_tb_scanned_per_year", "price_per_tb_scanned",
        "redshift_rpu_hours_per_year", "price_per_rpu_hour"],
      storage: ["gb", "price_per_gb_month", "other_storage_items_per_year"],
      license: ["commit_discount_per_year"],
    },
    E: {
      compute: ["bq_tib_processed_per_year", "price_per_tib",
        "bq_slot_hours_per_year", "price_per_slot_hour",
        "spark_dcu_hours_per_year", "price_per_dcu_hour"],
      storage: ["gb", "price_per_gb_month", "other_storage_items_per_year"],
      license: ["commit_discount_per_year"],
    },
  };
  const COMMON = {
    network: ["egress_gb_per_year", "price_per_egress_gb"],
    operations: ["fte_ratio"],
    support: ["support_per_year"],
    migration: ["migration_hours", "cost_per_migration_hour"],
  };
  const WORKLOAD_KEYS = ["dbu_per_hour", "hours_per_year", "price_per_dbu"];
  const SHARED = ["loaded_fte_cost_per_year", "discount_rate", "horizon_years"];
  const UTILISATION_KEYS = {
    A: [["compute", "nodes"]],
    B: [["compute", "hours_per_year"]],
    C: [["compute", "vm_hours_per_year"], ["compute", "workloads[*].hours_per_year"]],
    D: [["compute", "emr_hours_per_year"], ["compute", "athena_tb_scanned_per_year"],
      ["compute", "redshift_rpu_hours_per_year"]],
    E: [["compute", "bq_tib_processed_per_year"], ["compute", "bq_slot_hours_per_year"],
      ["compute", "spark_dcu_hours_per_year"]],
  };
  const GROWTH_ITEMS = ["compute", "storage", "network"];
  const GROWTH_MONTHS = [12, 24, 36];
  const ITEM_ORDER = ["compute", "storage", "license_or_capacity", "network",
    "operations", "support", "migration_one_time"];

  class InputError extends Error {}

  const isObj = (v) => v !== null && typeof v === "object" && !Array.isArray(v);
  const isNil = (v) => v === null || v === undefined;

  function num(v, where) {
    if (typeof v !== "number" || !Number.isFinite(v)) {
      throw new InputError(`${where}: expected a number, got ${JSON.stringify(v)}`);
    }
    if (v < 0) throw new InputError(`${where}: negative values are not allowed (${v})`);
    return v;
  }

  function positive(block, key, where) {
    const v = num(block[key], `${where}.${key}`);
    if (v === 0) throw new InputError(`${where}.${key}: must be greater than 0`);
    return v;
  }

  function missingInputs(pathId, spec) {
    const missing = [];
    const items = Object.assign({}, REQUIRED[pathId], COMMON);
    for (const [item, keys] of Object.entries(items)) {
      const block = spec[item];
      if (!isObj(block)) { missing.push(`${item} (whole block)`); continue; }
      for (const k of keys) if (isNil(block[k])) missing.push(`${item}.${k}`);
    }
    if (pathId === "C") {
      const wls = isObj(spec.compute) ? spec.compute.workloads : undefined;
      if (Array.isArray(wls)) {
        if (wls.length === 0) missing.push("compute.workloads (empty list)");
        wls.forEach((wl, i) => {
          for (const k of WORKLOAD_KEYS) {
            if (!isObj(wl) || isNil(wl[k])) missing.push(`compute.workloads[${i}].${k}`);
          }
        });
      } else if (!isNil(wls)) {
        missing.push("compute.workloads (must be a list)");
      }
    }
    return missing;
  }

  function yearlyCosts(pathId, spec, loadedFteCost) {
    const w = `paths.${pathId}`;
    const c = spec.compute, s = spec.storage, lic = spec.license;
    const n = (block, key, item) => num(block[key], `${w}.${item}.${key}`);
    let compute, storage, license;
    if (pathId === "A") {
      compute = n(c, "nodes", "compute") *
        (n(c, "hardware_cost_per_node", "compute") / positive(c, "hardware_lifetime_years", w) +
          n(c, "kwh_per_node_per_year", "compute") * n(c, "tariff_per_kwh", "compute")) +
        n(c, "colo_per_year", "compute");
      storage = n(s, "tb_raw", "storage") * n(s, "encoding_factor", "storage") *
        n(s, "disk_cost_per_tb", "storage") / positive(s, "disk_lifetime_years", w);
      license = n(lic, "support_contract_per_year", "license");
    } else if (pathId === "B") {
      compute = n(c, "capacity_cu", "compute") * n(c, "hours_per_year", "compute") *
        n(c, "price_per_cu_hour", "compute");
      storage = n(s, "gb", "storage") * n(s, "price_per_gb_month", "storage") * 12;
      license = n(lic, "pro_or_ppu_users", "license") * n(lic, "price_per_user_per_year", "license");
    } else if (pathId === "C") {
      compute = c.workloads.reduce((acc, wl, i) =>
        acc + num(wl.dbu_per_hour, `${w}.compute.workloads[${i}].dbu_per_hour`) *
        num(wl.hours_per_year, `${w}.compute.workloads[${i}].hours_per_year`) *
        num(wl.price_per_dbu, `${w}.compute.workloads[${i}].price_per_dbu`), 0) +
        n(c, "vm_hours_per_year", "compute") * n(c, "price_per_vm_hour", "compute");
      storage = n(s, "gb", "storage") * n(s, "price_per_gb_month", "storage") * 12;
      license = -n(lic, "commit_discount_per_year", "license");
    } else if (pathId === "D") {
      compute = n(c, "emr_hours_per_year", "compute") *
        (n(c, "price_emr_per_hour", "compute") + n(c, "price_ec2_per_hour", "compute")) +
        n(c, "athena_tb_scanned_per_year", "compute") * n(c, "price_per_tb_scanned", "compute") +
        n(c, "redshift_rpu_hours_per_year", "compute") * n(c, "price_per_rpu_hour", "compute");
      storage = n(s, "gb", "storage") * n(s, "price_per_gb_month", "storage") * 12 +
        n(s, "other_storage_items_per_year", "storage");
      license = -n(lic, "commit_discount_per_year", "license");
    } else if (pathId === "E") {
      compute = n(c, "bq_tib_processed_per_year", "compute") * n(c, "price_per_tib", "compute") +
        n(c, "bq_slot_hours_per_year", "compute") * n(c, "price_per_slot_hour", "compute") +
        n(c, "spark_dcu_hours_per_year", "compute") * n(c, "price_per_dcu_hour", "compute");
      storage = n(s, "gb", "storage") * n(s, "price_per_gb_month", "storage") * 12 +
        n(s, "other_storage_items_per_year", "storage");
      license = -n(lic, "commit_discount_per_year", "license");
    } else {
      throw new InputError(`unknown path ${pathId}`);
    }
    const net = spec.network, ops = spec.operations, sup = spec.support, mig = spec.migration;
    return {
      compute, storage, license_or_capacity: license,
      network: n(net, "egress_gb_per_year", "network") * n(net, "price_per_egress_gb", "network"),
      operations: n(ops, "fte_ratio", "operations") * loadedFteCost,
      support: n(sup, "support_per_year", "support"),
      migration_one_time: n(mig, "migration_hours", "migration") * n(mig, "cost_per_migration_hour", "migration"),
    };
  }

  function discountedTotal(items, r, horizon) {
    let recurring = 0;
    for (const k of ITEM_ORDER) if (k !== "migration_one_time") recurring += items[k];
    let total = 0;
    for (let t = 1; t <= horizon; t++) {
      const ct = recurring + (t === 1 ? items.migration_one_time : 0);
      total += ct / Math.pow(1 + r, t);
    }
    return total;
  }

  function readShared(inputs) {
    const sh = inputs.shared;
    if (!isObj(sh)) throw new InputError("missing 'shared' block with " + SHARED.join(", "));
    const missing = SHARED.filter((k) => isNil(sh[k]));
    if (missing.length) throw new InputError("missing shared inputs: " + missing.join(", "));
    const fte = num(sh.loaded_fte_cost_per_year, "shared.loaded_fte_cost_per_year");
    const r = num(sh.discount_rate, "shared.discount_rate");
    const t = sh.horizon_years;
    if (!Number.isInteger(t) || t < 1) {
      throw new InputError("shared.horizon_years: must be a whole number of years, at least 1");
    }
    return [fte, r, t];
  }

  function computeAll(inputs, meta, skipIncomplete) {
    meta = meta || {};
    const known = meta.paths || Object.keys(REQUIRED);
    const paths = inputs.paths || {};
    const unknown = Object.keys(paths).filter((p) => !known.includes(p));
    if (unknown.length) throw new InputError(`unknown path ids in inputs: ${unknown.sort().join(", ")}`);
    if (!isNil(inputs.scenario) && meta.scenarios && !meta.scenarios.includes(inputs.scenario)) {
      throw new InputError(`scenario ${JSON.stringify(inputs.scenario)} not in parameters.yaml scenarios`);
    }
    const [fte, r, horizon] = readShared(inputs);
    if (!Object.keys(paths).length) throw new InputError("no paths in inputs");
    const results = {}, skipped = {};
    for (const pathId of Object.keys(paths).sort()) {
      const spec = paths[pathId] || {};
      const missing = missingInputs(pathId, spec);
      if (missing.length) {
        if (skipIncomplete) { skipped[pathId] = missing; continue; }
        throw new InputError(`path ${pathId}: missing inputs: ${missing.join(", ")}`);
      }
      const items = yearlyCosts(pathId, spec, fte);
      results[pathId] = { items_per_year: items, tco: discountedTotal(items, r, horizon) };
    }
    return { results, skipped, horizon_years: horizon, discount_rate: r };
  }

  function scale(spec, item, key, factor) {
    if (key.startsWith("workloads[*].")) {
      const sub = key.split(".")[1];
      for (const wl of spec[item].workloads) wl[sub] = wl[sub] * factor;
    } else {
      spec[item][key] = spec[item][key] * factor;
    }
  }

  const clone = (o) => JSON.parse(JSON.stringify(o));

  function sensitivity(inputs, meta, pct, skipIncomplete) {
    const base = computeAll(inputs, meta, skipIncomplete);
    const out = {};
    for (const [pathId, res] of Object.entries(base.results)) {
      const rows = {};
      const groups = [["utilisation", UTILISATION_KEYS[pathId]], ["ops_fte_ratio", [["operations", "fte_ratio"]]]];
      for (const [label, targets] of groups) {
        const row = {};
        for (const sign of [-1, 1]) {
          const mod = clone(inputs);
          mod.paths = { [pathId]: mod.paths[pathId] };
          for (const [item, key] of targets) scale(mod.paths[pathId], item, key, 1 + sign * pct / 100);
          row[sign < 0 ? "minus" : "plus"] = computeAll(mod, meta).results[pathId].tco;
        }
        rows[label] = row;
      }
      out[pathId] = { base: res.tco, variations: rows };
    }
    return { pct, paths: out, skipped: base.skipped };
  }

  function readGrowth(inputs) {
    const g = inputs.growth;
    if (!isObj(g)) throw new InputError("missing 'growth' block with monthly_growth_pct and applies_to");
    const missing = ["monthly_growth_pct", "applies_to"].filter((k) => isNil(g[k]));
    if (missing.length) throw new InputError("missing growth inputs: " + missing.join(", "));
    const pct = g.monthly_growth_pct;
    if (typeof pct !== "number" || !Number.isFinite(pct)) {
      throw new InputError(`growth.monthly_growth_pct: expected a number, got ${JSON.stringify(pct)}`);
    }
    if (pct <= -100) throw new InputError("growth.monthly_growth_pct: must be greater than -100");
    const items = g.applies_to;
    if (!Array.isArray(items) || !items.length) throw new InputError("growth.applies_to: expected a non-empty list");
    const bad = items.filter((i) => !GROWTH_ITEMS.includes(i));
    if (bad.length) throw new InputError(`growth.applies_to: unknown items ${bad.join(", ")}`);
    return [pct, items];
  }

  function growthProjection(inputs, meta, skipIncomplete) {
    const [pct, growItems] = readGrowth(inputs);
    const base = computeAll(inputs, meta, skipIncomplete);
    const g = pct / 100;
    const out = {};
    for (const [pathId, res] of Object.entries(base.results)) {
      const items = res.items_per_year;
      const growing = growItems.reduce((a, i) => a + items[i], 0);
      let flat = 0;
      for (const k of ITEM_ORDER) if (!growItems.includes(k) && k !== "migration_one_time") flat += items[k];
      const runRate = {}, cumulative = {};
      for (const m of GROWTH_MONTHS) runRate[m] = flat + growing * Math.pow(1 + g, m);
      for (const h of GROWTH_MONTHS) {
        let total = 0;
        for (let m = 0; m < h; m++) total += (flat + growing * Math.pow(1 + g, m)) / 12;
        cumulative[h] = total + items.migration_one_time;
      }
      out[pathId] = { run_rate_month_0: flat + growing, run_rate: runRate, cumulative };
    }
    return { monthly_growth_pct: pct, applies_to: growItems, paths: out, skipped: base.skipped };
  }

  /* Weighted scoring. scorecard: [{path_id, criterion_id, score, evidence_tag, sources, basis}]
   * weights: {criterion_id: number}, vetoed: {path_id: reason or ""}.
   * TBD cells are not counted; coverage shows how much weight was actually scored. */
  function scorePaths(scorecard, weights, vetoed) {
    const sum = Object.values(weights).reduce((a, b) => a + b, 0);
    const byPath = {};
    for (const row of scorecard) {
      const p = (byPath[row.path_id] = byPath[row.path_id] || { scored: 0, coverage: 0, cells: [], tags: {} });
      p.cells.push(row);
      const w = weights[row.criterion_id];
      if (typeof w !== "number") throw new InputError(`missing weight for ${row.criterion_id}`);
      if (typeof row.score === "number") {
        p.scored += w * row.score;
        p.coverage += w;
        p.tags[row.evidence_tag] = (p.tags[row.evidence_tag] || 0) + 1;
      }
    }
    const out = {};
    for (const [pathId, p] of Object.entries(byPath)) {
      const veto = vetoed && vetoed[pathId];
      out[pathId] = {
        vetoed: Boolean(veto), veto_reason: veto || "",
        weighted_score: veto ? null : p.scored,
        max_possible_for_scored: p.coverage * 5,
        weight_coverage: p.coverage,
        tags: p.tags,
        tbd: p.cells.filter((c) => typeof c.score !== "number").map((c) => c.criterion_id),
      };
    }
    return { weight_sum: sum, weights_ok: Math.abs(sum - 100) < 1e-9, paths: out };
  }

  const api = { InputError, REQUIRED, COMMON, GROWTH_MONTHS, ITEM_ORDER, missingInputs, yearlyCosts,
    discountedTotal, computeAll, sensitivity, growthProjection, scorePaths };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.DecisionKit = api;
})(typeof window !== "undefined" ? window : this);
