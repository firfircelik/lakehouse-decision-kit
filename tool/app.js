/* UI wiring for the static tool. No network calls. */
(function () {
  "use strict";
  const D = window.DECISION_KIT_DATA, K = window.DecisionKit;
  const $ = (id) => document.getElementById(id);
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const fmt = (v) => v === null || v === undefined ? "" : Number(v).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });

  const criteria = [];
  for (const r of D.scorecard) if (!criteria.find((c) => c.id === r.criterion_id)) criteria.push({ id: r.criterion_id, name: r.criterion, w: r.proposed_weight });
  const paths = D.meta.paths, names = D.meta.path_names;

  $("weights").innerHTML = "<tr><th>Criterion</th><th>Proposed</th><th>Weight</th></tr>" + criteria.map((c) =>
    `<tr><td>${esc(c.name)}</td><td class="num">${c.w}</td><td><input type="number" min="0" step="1" data-c="${esc(c.id)}" value="${c.w}"></td></tr>`).join("");
  $("vetoes").innerHTML = "<tr><th>Path</th><th>Vetoed</th><th>Reason</th></tr>" + paths.map((p) =>
    `<tr><td>${p}: ${esc(names[p])}</td><td><input type="checkbox" data-v="${p}"></td><td><input type="text" data-vr="${p}" placeholder="residency or budget"></td></tr>`).join("");
  $("cells").innerHTML = "<tr><th>Path</th><th>Criterion</th><th>Score</th><th>Tag</th><th>Sources</th><th>Basis</th><th>Note</th></tr>" +
    D.scorecard.map((r) => `<tr><td>${r.path_id}</td><td>${esc(r.criterion)}</td><td class="num">${r.score === null ? '<span class="tbd">TBD</span>' : r.score}</td><td>${esc(r.evidence_tag)}</td><td>${esc(r.sources)}</td><td>${esc(r.basis)}</td><td>${esc(r.note)}</td></tr>`).join("");

  function renderScores() {
    const weights = {};
    document.querySelectorAll("[data-c]").forEach((el) => { weights[el.dataset.c] = Number(el.value) || 0; });
    const vetoed = {};
    document.querySelectorAll("[data-v]").forEach((el) => {
      if (el.checked) vetoed[el.dataset.v] = document.querySelector(`[data-vr="${el.dataset.v}"]`).value || "vetoed";
    });
    const res = K.scorePaths(D.scorecard, weights, vetoed);
    $("weight-sum").innerHTML = res.weights_ok ? `<span class="ok">Sum: ${res.weight_sum}</span>` : `<span class="err">Sum: ${res.weight_sum} (must be 100)</span>`;
    $("result").innerHTML = "<tr><th>Path</th><th>Weighted score of scored cells</th><th>Max for scored cells</th><th>Weight coverage</th><th>Evidence</th><th>TBD criteria</th></tr>" +
      paths.map((p) => { const r = res.paths[p]; if (!r) return "";
        return `<tr><td>${p}: ${esc(names[p])}</td><td class="num">${r.vetoed ? "vetoed: " + esc(r.veto_reason) : fmt(r.weighted_score)}</td><td class="num">${fmt(r.max_possible_for_scored)}</td><td class="num">${r.weight_coverage} of ${res.weight_sum}</td><td>${Object.entries(r.tags).map(([t, n]) => `<span class="tag">${esc(t)} x${n}</span>`).join("")}</td><td class="tbd">${r.tbd.map(esc).join(", ")}</td></tr>`; }).join("");
  }
  document.addEventListener("input", (e) => { if (e.target.matches("[data-c],[data-vr]")) renderScores(); });
  document.addEventListener("change", (e) => { if (e.target.matches("[data-v]")) renderScores(); });
  renderScores();

  $("load-example").onclick = () => { $("tco-input").value = JSON.stringify(D.example_inputs, null, 2); };
  function readInputs() { return JSON.parse($("tco-input").value); }
  function guard(fn) { try { fn(); } catch (e) { $("tco-out").innerHTML = `<p class="err">${esc(e.message)}</p>`; } }
  const skipped = (s) => Object.keys(s).length ? "<p>Skipped (missing inputs):</p><ul>" + Object.entries(s).map(([p, m]) => `<li>${p}: ${esc(m.join(", "))}</li>`).join("") + "</ul>" : "";

  $("run-tco").onclick = () => guard(() => {
    const out = K.computeAll(readInputs(), D.meta, $("skip").checked);
    const ids = Object.keys(out.results);
    $("tco-out").innerHTML = `<p>Horizon ${out.horizon_years} years, discount rate ${out.discount_rate}. Example calculation, not a quote.</p><table><tr><th>Item per year</th>${ids.map((p) => `<th>${p}</th>`).join("")}</tr>` +
      K.ITEM_ORDER.map((k) => `<tr><td>${k}</td>${ids.map((p) => `<td class="num">${fmt(out.results[p].items_per_year[k])}</td>`).join("")}</tr>`).join("") +
      `<tr><th>Discounted TCO</th>${ids.map((p) => `<th class="num">${fmt(out.results[p].tco)}</th>`).join("")}</tr></table>` + skipped(out.skipped);
  });
  $("run-sens").onclick = () => guard(() => {
    const pct = Number($("sens-pct").value);
    const out = K.sensitivity(readInputs(), D.meta, pct, $("skip").checked);
    $("tco-out").innerHTML = `<table><tr><th>Path</th><th>Base TCO</th><th>Utilisation -${pct}%</th><th>Utilisation +${pct}%</th><th>Ops FTE -${pct}%</th><th>Ops FTE +${pct}%</th></tr>` +
      Object.entries(out.paths).map(([p, r]) => `<tr><td>${p}</td><td class="num">${fmt(r.base)}</td><td class="num">${fmt(r.variations.utilisation.minus)}</td><td class="num">${fmt(r.variations.utilisation.plus)}</td><td class="num">${fmt(r.variations.ops_fte_ratio.minus)}</td><td class="num">${fmt(r.variations.ops_fte_ratio.plus)}</td></tr>`).join("") + "</table>" + skipped(out.skipped);
  });
  $("run-growth").onclick = () => guard(() => {
    const out = K.growthProjection(readInputs(), D.meta, $("skip").checked);
    const m = K.GROWTH_MONTHS;
    $("tco-out").innerHTML = `<p>Monthly growth ${out.monthly_growth_pct}% on ${esc(out.applies_to.join(", "))}. Undiscounted.</p><table><tr><th>Path</th><th>Run-rate month 0</th>${m.map((x) => `<th>Run-rate month ${x}</th>`).join("")}${m.map((x) => `<th>Cumulative ${x} months</th>`).join("")}</tr>` +
      Object.entries(out.paths).map(([p, r]) => `<tr><td>${p}</td><td class="num">${fmt(r.run_rate_month_0)}</td>${m.map((x) => `<td class="num">${fmt(r.run_rate[x])}</td>`).join("")}${m.map((x) => `<td class="num">${fmt(r.cumulative[x])}</td>`).join("")}</tr>`).join("") + "</table>" + skipped(out.skipped);
  });
})();
