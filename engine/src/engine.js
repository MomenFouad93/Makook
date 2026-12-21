/* ===ENGINE-START=== */
"use strict";
/* UDI engine: deterministic, offline. No DOM access in this block (testable in node). */
var UDI = (function () {
  const VERSION = "1.0.0-demo";
  const SRC = {
    iso50001ready: "https://bptraining.ornl.gov/wp-content/uploads/2021/02/2017_04_19-50001-Ready-MV-Protocol.pdf",
    lbnlmv: "https://bies.lbl.gov/sites/default/files/LBNL%20Guidance%20on%20M&V%202.0%20savings%20claims%202019-06-30.pdf",
    cusum: "https://en.wikipedia.org/wiki/CUSUM",
    eplus: "https://bigladdersoftware.com/epx/docs/9-6/engineering-reference/chillerheaterperformance-electric-eir.html",
    affinity: "https://en.wikipedia.org/wiki/Affinity_laws",
    ispe2021: "https://ispe.org/pharmaceutical-engineering/september-october-2021/pharmaceutical-cleanroom-design-iso-14644-16",
    ispe2023: "https://ispe.org/pharmaceutical-engineering/july-august-2023/air-change-rate-reduction-during-operation-success",
    eca: "https://www.gmp-compliance.org/gmp-news/can-the-ventilation-of-gmp-clean-rooms-be-switched-off-overnight",
    cac7: "https://www.compressedairchallenge.org/data/sites/1/media/library/factsheets2026/fact-sheet-7-compressed-air-system-leaks_updated2026.pdf",
    cac8: "https://www.compressedairchallenge.org/data/sites/1/media/library/factsheets2026/fact-sheet-8-packaged-compressor-efficiency-ratings_updated2026.pdf",
    doeair: "https://www.energy.gov/sites/prod/files/2016/03/f30/Improving%20Compressed%20Air%20Sourcebook%20version%203.pdf",
    atlas: "https://atlascopco.com/content/dam/atlas-copco/local-countries/egypt/documents/Optimizer%204.0%20Leaflet.pdf",
    lbnl57260: "https://www.osti.gov/servlets/purl/929403",
    lbnlchiller: "https://datacenters.lbl.gov/sites/default/files/Design%20Brief_Chiller%20Efficiency.pdf",
    noaa: "https://www.ncei.noaa.gov/pub/data/EngineeringWeatherData_CDROM/engwx/cairo_eg.pdf",
    ispepw: "https://ispe.org/node/265231",
    romaco: "https://www.romaco.com/files/website/07_Partner-References-Publications/Publications/2024/Files/EN_ERS-Tecpharm_Express-Pharma_September-2024-1.pdf",
    eeca: "https://www.eeca.govt.nz/assets/EECA-Resources/Product-regulations/High-temperature-heat-pumps-guidance.pdf",
    pv: "https://www.greenpeace.org/static/planet4-mena-stateless/2026/11/d42c5d7d-decentralized-renewable-energy-final-oct-26-2026.pdf",
    ghgp: "https://dart.deloitte.com/USDART/home/publications/deloitte/additional-deloitte-guidance/greenhouse-gas-protocol-reporting-considerations/chapter-5-ghg-protocol-scope-2/5-6-process-for-calculating-ghg",
    ifi: "https://unfccc.int/sites/default/files/resource/Harmonized_Grid_Emission_factor_data_set.pdf",
    oracle: "https://docs.oracle.com/en/industries/energy-water/meter-data-management/254/mdm-user-guides/Topics/D1_AG_Configuring_VEE_Rules.html",
    nist: "https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir6994.pdf",
    sbti: "https://files.sciencebasedtargets.org/production/files/Corporate-Net-Zero-Standard-V2-Criteria.pdf",
    gasprice: "https://egyptoil-gas.com/news/egypt-raises-industrial-gas-price-floor-to-6-50-mmbtu/",
    diesel: "https://egyptianstreets.com/2026/12/10/egypt-raises-fuel-prices-by-up-to-19-in-second-increase-of-2026/",
    highs: "https://en.wikipedia.org/wiki/HiGHS_optimization_solver",
    bee: "https://beeindia.gov.in/sites/default/files/Pharma_Sector_Energy_and_Resource_Mapping.pdf",
    macc: "https://www.mckinsey.com/capabilities/sustainability/how-we-help-clients/catalyst-zero/automating-macc-generation"
  };

  /* ---------------------------------------------------------------- numerics */
  function lgamma(x) {
    const c = [0.99999999999980993, 676.5203681218851, -1259.1392167224028, 771.32342877765313, -176.61502916214059,
      12.507343278686905, -0.13857109526572012, 9.9843695780195716e-6, 1.5056327351493116e-7];
    if (x < 0.5) return Math.log(Math.PI / Math.abs(Math.sin(Math.PI * x))) - lgamma(1 - x);
    x -= 1; let a = c[0]; const t = x + 7.5;
    for (let i = 1; i < 9; i++) a += c[i] / (x + i);
    return 0.5 * Math.log(2 * Math.PI) + (x + 0.5) * Math.log(t) - t + Math.log(a);
  }
  function betacf(a, b, x) {
    const FPMIN = 1e-300; const qab = a + b, qap = a + 1, qam = a - 1;
    let c = 1, d = 1 - qab * x / qap; if (Math.abs(d) < FPMIN) d = FPMIN; d = 1 / d; let h = d;
    for (let m = 1; m <= 500; m++) {
      const m2 = 2 * m; let aa = m * (b - m) * x / ((qam + m2) * (a + m2));
      d = 1 + aa * d; if (Math.abs(d) < FPMIN) d = FPMIN; c = 1 + aa / c; if (Math.abs(c) < FPMIN) c = FPMIN; d = 1 / d; h *= d * c;
      aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2));
      d = 1 + aa * d; if (Math.abs(d) < FPMIN) d = FPMIN; c = 1 + aa / c; if (Math.abs(c) < FPMIN) c = FPMIN; d = 1 / d;
      const del = d * c; h *= del; if (Math.abs(del - 1) < 1e-15) break;
    }
    return h;
  }
  /** Regularised incomplete beta I_x(a,b) (Numerical Recipes 6.4). */
  function betai(a, b, x) {
    if (x <= 0) return 0; if (x >= 1) return 1;
    const bt = Math.exp(lgamma(a + b) - lgamma(a) - lgamma(b) + a * Math.log(x) + b * Math.log(1 - x));
    return x < (a + 1) / (a + b + 2) ? bt * betacf(a, b, x) / a : 1 - bt * betacf(b, a, 1 - x) / b;
  }
  const tPvalue2 = (t, df) => betai(df / 2, 0.5, df / (df + t * t));       // two-sided p for Student t
  const fPvalue = (F, d1, d2) => (F > 0 ? betai(d2 / 2, d1 / 2, d2 / (d2 + d1 * F)) : 1); // upper tail

  function matInv(A) {
    const n = A.length, M = A.map((r, i) => r.concat(Array.from({ length: n }, (_, j) => (i === j ? 1 : 0))));
    for (let c = 0; c < n; c++) {
      let p = c; for (let r = c + 1; r < n; r++) if (Math.abs(M[r][c]) > Math.abs(M[p][c])) p = r;
      if (Math.abs(M[p][c]) < 1e-14) return null;
      [M[c], M[p]] = [M[p], M[c]];
      const v = M[c][c]; for (let j = 0; j < 2 * n; j++) M[c][j] /= v;
      for (let r = 0; r < n; r++) if (r !== c) { const f = M[r][c]; if (f) for (let j = 0; j < 2 * n; j++) M[r][j] -= f * M[c][j]; }
    }
    return M.map(r => r.slice(n));
  }
  /** Ordinary least squares with full ASHRAE-G14 / ISO 50006 statistics. X includes the intercept column. */
  function ols(X, y, names) {
    const n = y.length, k = X[0].length;
    const XtX = Array.from({ length: k }, () => new Array(k).fill(0)), Xty = new Array(k).fill(0);
    for (let i = 0; i < n; i++) for (let a = 0; a < k; a++) { Xty[a] += X[i][a] * y[i]; for (let b = 0; b < k; b++) XtX[a][b] += X[i][a] * X[i][b]; }
    const inv = matInv(XtX); if (!inv) return { error: "Singular X'X: drivers are collinear or constant." };
    const beta = inv.map(r => r.reduce((s, v, j) => s + v * Xty[j], 0));
    const yhat = X.map(r => r.reduce((s, v, j) => s + v * beta[j], 0));
    const ybar = y.reduce((s, v) => s + v, 0) / n;
    let SSE = 0, SST = 0, sumRes = 0;
    for (let i = 0; i < n; i++) { const e = y[i] - yhat[i]; SSE += e * e; SST += (y[i] - ybar) ** 2; sumRes += e; }
    const df = n - k, s2 = SSE / df;
    const se = inv.map((r, j) => Math.sqrt(s2 * r[j]));
    const t = beta.map((b, j) => b / se[j]);
    const p = t.map(v => tPvalue2(Math.abs(v), df));
    const R2 = 1 - SSE / SST, adjR2 = 1 - (1 - R2) * (n - 1) / df;
    const F = ((SST - SSE) / (k - 1)) / s2, pF = fPvalue(F, k - 1, df);
    const rmse = Math.sqrt(s2);
    return { n, k, df, beta, se, t, p, R2, adjR2, F, pF, yhat, ybar, SSE, SST, cvrmse: rmse / ybar, nmbe: sumRes / (df * ybar), names, XtXinv: inv };
  }

  /* ---------------------------------------------------------------- schema */
  const SCHEMA = {
    "01_Site": { cols: ["key", "value", "unit", "source_note"], req: ["key", "value"] },
    "02_Tariff": { cols: ["period_name", "start_hour", "end_hour", "weekdays", "price_per_kWh", "demand_charge_per_kW_month", "source_note"], req: ["period_name"] },
    "03_Monthly": { cols: ["month", "elec_kWh", "gas_MWh", "diesel_L", "water_m3", "production_units", "avg_outdoor_C", "CDD_18", "HDD_18", "working_days"], req: ["month", "elec_kWh", "gas_MWh", "diesel_L", "water_m3", "production_units", "avg_outdoor_C", "CDD_18", "working_days"], opt: ["HDD_18"] },
    "04_Hourly": { cols: ["timestamp", "outdoor_DB_C", "outdoor_WB_C", "production_flag", "cooling_load_kWth", "chiller_plant_kWe_actual", "air_demand_m3min", "compressor_kWe_actual", "heat_load_kWth", "boiler_gas_kWh_actual", "site_elec_kWe_actual", "chillers_on_actual", "compressors_on_actual", "boilers_on_actual"], req: ["timestamp", "outdoor_DB_C", "outdoor_WB_C", "production_flag", "cooling_load_kWth", "chiller_plant_kWe_actual", "air_demand_m3min", "compressor_kWe_actual", "heat_load_kWth", "boiler_gas_kWh_actual", "site_elec_kWe_actual"], opt: ["chillers_on_actual", "compressors_on_actual", "boilers_on_actual"] },
    "05_Chillers": { cols: ["id", "capacity_kWth", "COP_ref", "eir_plr_a", "eir_plr_b", "eir_plr_c", "min_PLR", "cond_temp_coeff_per_K", "ref_ECWT_C", "approach_tower_K", "startup_cost_EGP", "min_up_h", "min_down_h", "n_plus_1_required"] },
    "06_Compressors": { cols: ["id", "type", "rated_flow_m3min", "full_load_kW", "unload_kW", "vsd_min_flow_frac", "vsd_curve_a", "vsd_curve_b", "current_pressure_bar", "min_required_pressure_bar", "leak_fraction_est", "startup_cost_EGP", "min_up_h", "min_down_h"], req: ["id", "type", "rated_flow_m3min", "full_load_kW", "unload_kW", "vsd_min_flow_frac", "vsd_curve_a", "vsd_curve_b", "current_pressure_bar", "min_required_pressure_bar", "leak_fraction_est"], opt: ["startup_cost_EGP", "min_up_h", "min_down_h"] },
    "07_Boilers": { cols: ["id", "capacity_kWth", "eff_100", "eff_75", "eff_50", "eff_25", "min_load_frac", "startup_cost_EGP"] },
    "08_HVAC_Zones": { cols: ["zone_id", "AHU", "grade", "volume_m3", "ACH_current_operation", "ACH_validated_min_operation", "ACH_validated_at_rest", "fan_kW_design", "recovery_time_h", "nonproduction_hours_per_year"], req: ["zone_id", "AHU", "grade", "volume_m3", "ACH_current_operation", "ACH_validated_min_operation", "fan_kW_design", "recovery_time_h"], opt: ["ACH_validated_at_rest", "nonproduction_hours_per_year"] },
    "09_Measures": { cols: ["measure_id", "description", "system", "capex", "annual_elec_kWh_saved", "annual_gas_MWh_saved", "annual_water_m3_saved", "annual_opex_change", "life_yrs", "gmp_gate", "exclusive_group", "requires", "source_basis"], req: ["measure_id", "description", "system", "capex", "life_yrs", "gmp_gate"], opt: ["annual_elec_kWh_saved", "annual_gas_MWh_saved", "annual_water_m3_saved", "annual_opex_change", "exclusive_group", "requires", "source_basis"] }
  };
  const SITE_REQUIRED = ["site_name", "currency", "discount_rate_%", "analysis_life_default_yrs", "capex_budget_per_year", "grid_EF_tCO2_per_MWh", "gas_EF_tCO2_per_MWh", "diesel_EF_kgCO2_per_L", "gas_price_per_MWh", "diesel_price_per_L", "water_price_per_m3", "shadow_CO2_price_per_t", "grid_EF_version", "tariff_version"];
  const SITE_TEXT = new Set(["site_name", "currency", "grid_EF_version", "tariff_version", "production_unit_label", "chiller_actual_split", "compressor_actual_split", "boiler_actual_split", "chw_reset_enabled"]);
  const SITE_DEFAULTS = {
    production_unit_label: "production unit", min_ECWT_C: 20, chiller_cap_derate_per_K: 0.01, chiller_actual_split: "equal_PLR",
    compressor_actual_split: "sequence", boiler_actual_split: "equal_PLR", boiler_cycling_loss: 0.15, pressure_power_pct_per_bar: 7,
    chw_supply_setpoint_C: 6, chw_reset_enabled: "N", roof_area_available_m2: 0, pv_specific_yield_kWh_per_kWp: 1800,
    ro_feed_m3_per_year: 0, "ro_recovery_%": 75, "target_reduction_%": 43, target_year: 2030
  };

  /* ---------------------------------------------------------------- helpers */
  const isNum = v => typeof v === "number" && isFinite(v);
  function toNum(v) {
    if (v === null || v === undefined || v === "") return null;
    if (typeof v === "number") return isFinite(v) ? v : null;
    const s = String(v).trim().replace(/,/g, ""); if (s === "") return null;
    const x = Number(s); return isFinite(x) ? x : NaN;
  }
  const str = v => (v === null || v === undefined ? "" : String(v).trim());
  function excelSerialToParts(x) {
    const ms = Math.round((x - 25569) * 86400) * 1000; const d = new Date(ms);
    return { y: d.getUTCFullYear(), m: d.getUTCMonth() + 1, d: d.getUTCDate(), h: d.getUTCHours(), mi: d.getUTCMinutes() };
  }
  function parseTimestamp(v) {
    if (isNum(v)) return excelSerialToParts(v);
    const s = str(v); const m = s.match(/^(\d{4})-(\d{1,2})-(\d{1,2})[T ](\d{1,2}):(\d{2})/) || s.match(/^(\d{4})-(\d{1,2})-(\d{1,2})$/);
    if (!m) { const m2 = s.match(/^(\d{1,2})\/(\d{1,2})\/(\d{4})\s+(\d{1,2}):(\d{2})/); if (m2) return { y: +m2[3], m: +m2[2], d: +m2[1], h: +m2[4], mi: +m2[5] }; return null; }
    return { y: +m[1], m: +m[2], d: +m[3], h: m[4] ? +m[4] : 0, mi: m[5] ? +m[5] : 0 };
  }
  function parseMonth(v) {
    if (isNum(v)) { const p = excelSerialToParts(v); return p.y + "-" + String(p.m).padStart(2, "0"); }
    const s = str(v); const m = s.match(/^(\d{4})[-\/](\d{1,2})/); if (m) return m[1] + "-" + String(+m[2]).padStart(2, "0");
    return null;
  }
  const DAYS = ["sun", "mon", "tue", "wed", "thu", "fri", "sat"];
  function parseWeekdays(s) {
    s = str(s).toLowerCase(); const set = new Set();
    if (!s || s === "all" || s === "daily") { for (let i = 0; i < 7; i++) set.add(i); return set; }
    for (const part of s.split(/[,;]/)) {
      const p = part.trim(); if (!p) continue; const r = p.split("-").map(x => DAYS.indexOf(x.trim().slice(0, 3)));
      if (r.some(i => i < 0)) return null;
      if (r.length === 1) set.add(r[0]); else { let i = r[0]; for (let g = 0; g < 8; g++) { set.add(i); if (i === r[1]) break; i = (i + 1) % 7; } }
    }
    return set;
  }
  function fnv1a(s) { let h = 0x811c9dc5; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193); } return (h >>> 0).toString(16).padStart(8, "0"); }
  function splitIds(s) { s = str(s); if (!s) return []; return s.split(/[+;,\s]+/).map(x => x.trim()).filter(Boolean); }

  /* ---------------------------------------------------------------- model builder + validation */
  function buildModel(raw) {
    const errors = {}, warnings = {}, info = {};
    const E = (sh, m) => (errors[sh] = errors[sh] || []).push(m);
    const W = (sh, m) => (warnings[sh] = warnings[sh] || []).push(m);
    const sheets = (raw && raw.sheets) || {};
    const T = {};
    for (const [name, sc] of Object.entries(SCHEMA)) {
      const s = sheets[name];
      if (!s) { E(name, "Sheet is missing."); continue; }
      const hdr = s.headers.map(str); const idx = {};
      hdr.forEach((h, i) => { if (h) idx[h] = i; });
      const required = sc.req || sc.cols;
      const missing = required.filter(c => !(c in idx));
      if (missing.length) E(name, "Missing column header(s) in row 1: " + missing.join(", ") + ". Expected: " + sc.cols.join(" | "));
      const extra = hdr.filter(h => h && !sc.cols.includes(h)); if (extra.length) W(name, "Ignored unknown column(s): " + extra.join(", "));
      const rows = (s.rows || []).filter(r => r && r.some(v => v !== null && v !== undefined && String(v).trim() !== ""));
      T[name] = { idx, rows, get: (r, c) => (c in idx ? r[idx[c]] : null) };
      if (!rows.length && name !== "09_Measures") E(name, "No data rows (data must start in row 3).");
    }
    const G = (name) => T[name] || { rows: [], get: () => null };
    // ---- site
    const site = Object.assign({}, SITE_DEFAULTS); const siteSrc = {};
    for (const r of G("01_Site").rows) {
      const k = str(G("01_Site").get(r, "key")); if (!k) continue; const v = G("01_Site").get(r, "value");
      siteSrc[k] = str(G("01_Site").get(r, "source_note"));
      if (v === null || v === undefined || str(v) === "") continue;
      if (SITE_TEXT.has(k)) site[k] = str(v); else { const x = toNum(v); if (x === null || isNaN(x)) E("01_Site", `Key '${k}': value '${v}' is not a number.`); else site[k] = x; }
    }
    for (const k of SITE_REQUIRED) if (site[k] === undefined || site[k] === null) E("01_Site", `Required key '${k}' has no value.`);
    // ---- tariff
    const tariff = { periods: [], demandCharge: 0 };
    for (const r of G("02_Tariff").rows) {
      const g = c => G("02_Tariff").get(r, c); const nm = str(g("period_name"));
      if (nm.toLowerCase() === "demand_charge") { tariff.demandCharge = toNum(g("demand_charge_per_kW_month")) || 0; continue; }
      const sH = toNum(g("start_hour")), eH = toNum(g("end_hour")), pr = toNum(g("price_per_kWh")), days = parseWeekdays(g("weekdays"));
      if (!isNum(sH) || !isNum(eH) || !isNum(pr)) { E("02_Tariff", `Row '${nm}': start_hour, end_hour and price_per_kWh must be numbers.`); continue; }
      if (!days) { E("02_Tariff", `Row '${nm}': weekdays '${g("weekdays")}' not understood (use All, Sun-Thu, Fri,Sat ...).`); continue; }
      tariff.periods.push({ name: nm, start: sH, end: eH, days, daysText: str(g("weekdays")) || "All", price: pr });
    }
    if (!tariff.periods.length) E("02_Tariff", "No tariff period rows.");
    // ---- monthly
    const monthly = [];
    for (const r of G("03_Monthly").rows) {
      const g = c => G("03_Monthly").get(r, c); const mo = parseMonth(g("month"));
      if (!mo) { E("03_Monthly", `Month '${g("month")}' not in YYYY-MM format.`); continue; }
      const rec = { month: mo, y: +mo.slice(0, 4), m: +mo.slice(5, 7) };
      for (const [k, c] of [["elec", "elec_kWh"], ["gas", "gas_MWh"], ["diesel", "diesel_L"], ["water", "water_m3"], ["prod", "production_units"], ["tavg", "avg_outdoor_C"], ["cdd", "CDD_18"], ["hdd", "HDD_18"], ["wd", "working_days"]]) {
        const x = toNum(g(c)); if (x === null) { if (c !== "HDD_18") E("03_Monthly", `${mo}: '${c}' is empty.`); rec[k] = null; } else if (isNaN(x)) { E("03_Monthly", `${mo}: '${c}' is not a number.`); rec[k] = null; } else rec[k] = x;
      }
      monthly.push(rec);
    }
    monthly.sort((a, b) => (a.month < b.month ? -1 : 1));
    if (monthly.length && monthly.length < 12) E("03_Monthly", `Only ${monthly.length} months: at least 12 are needed for an ISO 50006 baseline.`);
    // ---- hourly
    const HR = G("04_Hourly"); const n = HR.rows.length;
    const cols = ["outdoor_DB_C", "outdoor_WB_C", "cooling_load_kWth", "chiller_plant_kWe_actual", "air_demand_m3min", "compressor_kWe_actual", "heat_load_kWth", "boiler_gas_kWh_actual", "site_elec_kWe_actual"];
    const hourly = { n, ts: new Array(n), y: new Int16Array(n), mo: new Int8Array(n), d: new Int8Array(n), h: new Int8Array(n), dow: new Int8Array(n), key: new Float64Array(n), prod: new Uint8Array(n), col: {}, blank: {}, chon: new Array(n), cpon: new Array(n), blon: new Array(n) };
    for (const c of cols) { hourly.col[c] = new Float64Array(n); hourly.blank[c] = []; }
    let badTs = 0, badNum = 0;
    for (let i = 0; i < n; i++) {
      const r = HR.rows[i]; const p = parseTimestamp(HR.get(r, "timestamp"));
      if (!p) { badTs++; if (badTs <= 5) E("04_Hourly", `Row ${i + 3}: timestamp '${HR.get(r, "timestamp")}' not understood.`); continue; }
      hourly.y[i] = p.y; hourly.mo[i] = p.m; hourly.d[i] = p.d; hourly.h[i] = p.h;
      const ms = Date.UTC(p.y, p.m - 1, p.d, p.h, p.mi); hourly.key[i] = ms; hourly.dow[i] = new Date(ms).getUTCDay();
      hourly.ts[i] = `${p.y}-${String(p.m).padStart(2, "0")}-${String(p.d).padStart(2, "0")} ${String(p.h).padStart(2, "0")}:00`;
      const pf = toNum(HR.get(r, "production_flag")); hourly.prod[i] = pf ? 1 : 0;
      if (pf === null || isNaN(pf) || (pf !== 0 && pf !== 1)) { badNum++; if (badNum <= 5) E("04_Hourly", `Row ${i + 3}: production_flag must be 0 or 1.`); }
      for (const c of cols) {
        const x = toNum(HR.get(r, c));
        if (x === null) { hourly.blank[c].push(i); hourly.col[c][i] = NaN; }
        else if (isNaN(x)) { badNum++; if (badNum <= 5) E("04_Hourly", `Row ${i + 3}: '${c}' value '${HR.get(r, c)}' is not a number.`); hourly.col[c][i] = NaN; }
        else hourly.col[c][i] = x;
      }
      hourly.chon[i] = splitIds(HR.get(r, "chillers_on_actual")); hourly.cpon[i] = splitIds(HR.get(r, "compressors_on_actual")); hourly.blon[i] = splitIds(HR.get(r, "boilers_on_actual"));
    }
    if (badTs > 5) E("04_Hourly", `${badTs} unreadable timestamps in total.`);
    for (const c of cols) if (n && HR.idx && (c in HR.idx) && hourly.blank[c].length > 0.5 * n) E("04_Hourly", `Column '${c}' is ${hourly.blank[c].length === n ? "completely empty" : "more than 50% empty (" + hourly.blank[c].length + " of " + n + " rows)"}: VEE cannot estimate that much. Fill it from the BMS/EMS export (enter 0 only if the quantity really is zero).`);
    if (badNum > 5) E("04_Hourly", `${badNum} non-numeric values in total.`);
    hourly.hasOn = { ch: hourly.chon.some(a => a.length), cp: hourly.cpon.some(a => a.length), bl: hourly.blon.some(a => a.length) };
    if (n && n < 24 * 28) E("04_Hourly", `Only ${n} hourly rows: at least 4 weeks needed, 8,760 recommended.`);
    // ---- equipment
    function eq(name, fn) { const out = []; const ids = new Set(); for (const r of G(name).rows) { const g = c => G(name).get(r, c); const o = fn(g); if (!o) continue; if (ids.has(o.id)) E(name, `Duplicate id '${o.id}'.`); ids.add(o.id); out.push(o); } return out; }
    function need(sh, id, o, keys) { for (const k of keys) if (!isNum(o[k])) E(sh, `${id}: '${k}' must be a number.`); }
    const chillers = eq("05_Chillers", g => {
      const id = str(g("id")); if (!id) return null;
      const o = { id, cap: toNum(g("capacity_kWth")), cop: toNum(g("COP_ref")), a: toNum(g("eir_plr_a")), b: toNum(g("eir_plr_b")), c: toNum(g("eir_plr_c")), minPLR: toNum(g("min_PLR")), coeff: toNum(g("cond_temp_coeff_per_K")), ref: toNum(g("ref_ECWT_C")), appr: toNum(g("approach_tower_K")), su: toNum(g("startup_cost_EGP")) || 0, up: Math.max(1, Math.round(toNum(g("min_up_h")) || 1)), down: Math.max(1, Math.round(toNum(g("min_down_h")) || 1)), np1: str(g("n_plus_1_required")).toUpperCase() === "Y" };
      need("05_Chillers", id, o, ["cap", "cop", "a", "b", "c", "minPLR", "coeff", "ref", "appr"]);
      if (isNum(o.a) && isNum(o.b) && isNum(o.c) && Math.abs(o.a + o.b + o.c - 1) > 0.02) W("05_Chillers", `${id}: eir_plr_a+b+c = ${(o.a + o.b + o.c).toFixed(3)} (should be 1.00 so that EIR(1)=1).`);
      return o;
    });
    const compressors = eq("06_Compressors", g => {
      const id = str(g("id")); if (!id) return null; const type = str(g("type")).toUpperCase() === "VSD" ? "VSD" : "Fixed";
      const o = { id, type, flow: toNum(g("rated_flow_m3min")), full: toNum(g("full_load_kW")), unload: toNum(g("unload_kW")), vmin: toNum(g("vsd_min_flow_frac")), va: toNum(g("vsd_curve_a")), vb: toNum(g("vsd_curve_b")), pcur: toNum(g("current_pressure_bar")), pmin: toNum(g("min_required_pressure_bar")), leak: toNum(g("leak_fraction_est")), su: toNum(g("startup_cost_EGP")) || 0, up: Math.max(1, Math.round(toNum(g("min_up_h")) || 2)), down: Math.max(1, Math.round(toNum(g("min_down_h")) || 1)) };
      need("06_Compressors", id, o, type === "VSD" ? ["flow", "full", "vmin", "va", "vb"] : ["flow", "full", "unload"]);
      return o;
    });
    const boilers = eq("07_Boilers", g => {
      const id = str(g("id")); if (!id) return null;
      const o = { id, cap: toNum(g("capacity_kWth")), e100: toNum(g("eff_100")), e75: toNum(g("eff_75")), e50: toNum(g("eff_50")), e25: toNum(g("eff_25")), minL: toNum(g("min_load_frac")), su: toNum(g("startup_cost_EGP")) || 0, up: 2, down: 1 };
      need("07_Boilers", id, o, ["cap", "e100", "e75", "e50", "e25", "minL"]);
      for (const k of ["e100", "e75", "e50", "e25"]) if (isNum(o[k]) && (o[k] <= 0.3 || o[k] > 1.05)) E("07_Boilers", `${id}: ${k}=${o[k]} must be a fraction (e.g. 0.88).`);
      return o;
    });
    const zones = eq("08_HVAC_Zones", g => {
      const id = str(g("zone_id")); if (!id) return null;
      const o = { id, ahu: str(g("AHU")), grade: str(g("grade")).toUpperCase(), vol: toNum(g("volume_m3")), achCur: toNum(g("ACH_current_operation")), achMin: toNum(g("ACH_validated_min_operation")), achRest: toNum(g("ACH_validated_at_rest")), fan: toNum(g("fan_kW_design")), rec: toNum(g("recovery_time_h")) || 0, nph: toNum(g("nonproduction_hours_per_year")) };
      need("08_HVAC_Zones", id, o, ["vol", "achCur", "achMin", "fan"]);
      if (isNum(o.achRest) && isNum(o.achMin) && o.achRest > o.achMin) W("08_HVAC_Zones", `${id}: at-rest ACH above operation minimum.`);
      return o;
    });
    const measures = eq("09_Measures", g => {
      const id = str(g("measure_id")); if (!id) return null;
      const o = { id, desc: str(g("description")), system: str(g("system")), capex: toNum(g("capex")), kwh: toNum(g("annual_elec_kWh_saved")) || 0, gas: toNum(g("annual_gas_MWh_saved")) || 0, water: toNum(g("annual_water_m3_saved")) || 0, opex: toNum(g("annual_opex_change")) || 0, life: toNum(g("life_yrs")), gate: str(g("gmp_gate")).toUpperCase() || "G0", excl: str(g("exclusive_group")), req: str(g("requires")), basis: str(g("source_basis")) };
      need("09_Measures", id, o, ["capex"]); if (!isNum(o.life)) o.life = null;
      return o;
    });
    if (!chillers.length) E("05_Chillers", "At least one chiller row is needed.");
    if (!compressors.length) E("06_Compressors", "At least one compressor row is needed.");
    if (!boilers.length) E("07_Boilers", "At least one boiler row is needed.");
    if (chillers.length > 6) E("05_Chillers", "This demo supports up to 6 chillers.");
    if (compressors.length > 6) E("06_Compressors", "This demo supports up to 6 compressors.");
    if (boilers.length > 5) E("07_Boilers", "This demo supports up to 5 boilers.");
    for (const m of measures) if (m.req && !measures.some(x => x.id === m.req)) E("09_Measures", `${m.id}: requires '${m.req}' which is not in the list.`);
    // ids in on-columns
    const known = { ch: new Set(chillers.map(u => u.id)), cp: new Set(compressors.map(u => u.id)), bl: new Set(boilers.map(u => u.id)) };
    for (const [k, arr, sh] of [["ch", hourly.chon, "chillers_on_actual"], ["cp", hourly.cpon, "compressors_on_actual"], ["bl", hourly.blon, "boilers_on_actual"]]) {
      const bad = new Set(); for (const a of arr) if (a) for (const id of a) if (!known[k].has(id)) bad.add(id);
      if (bad.size) E("04_Hourly", `${sh}: unknown equipment id(s) ${[...bad].slice(0, 5).join(", ")}.`);
    }
    const ok = Object.keys(errors).length === 0;
    // canonical fingerprint (same data -> same ID, whether from xlsx or embedded JSON)
    let fp = "";
    if (ok) {
      const canon = v => (v === null || v === undefined || (typeof v === "string" && v.trim() === "") ? "" : typeof v === "number" ? (+v.toPrecision(12)).toString() : String(v).trim());
      const parts = [];
      for (const name of Object.keys(SCHEMA)) {
        const t = T[name]; const sc = SCHEMA[name];
        for (const r of t.rows) parts.push(sc.cols.map(c => {
          let v = t.get(r, c);
          if (name === "04_Hourly" && c === "timestamp") { const p = parseTimestamp(v); v = p ? `${p.y}-${p.m}-${p.d}-${p.h}` : ""; }
          if (name === "03_Monthly" && c === "month") v = parseMonth(v);
          return canon(v);
        }).join("|"));
      }
      fp = fnv1a(parts.join("\n"));
    }
    return { ok, errors, warnings, info, model: ok ? { site, siteSrc, tariff, monthly, hourly, chillers, compressors, boilers, zones, measures, fingerprint: fp } : null };
  }

  /* ---------------------------------------------------------------- tariff */
  function priceAt(tariff, dow, h) {
    for (const p of tariff.periods) if (p.days.has(dow) && h >= p.start && h < p.end) return { price: p.price, name: p.name };
    return { price: tariff.periods.length ? tariff.periods[tariff.periods.length - 1].price : 0, name: "fallback" };
  }

  /* ---------------------------------------------------------------- VEE (P1) */
  function vee(M) {
    const H = M.hourly, n = H.n, checks = [], hourCols = Object.keys(H.col);
    const add = (check, scope, value, status, rule, detail) => checks.push({ check, scope, value, status, rule, detail: detail || "" });
    // ordering, duplicates, missing timestamps
    const keys = Array.from(H.key); let outOfOrder = 0; for (let i = 1; i < n; i++) if (keys[i] <= keys[i - 1]) outOfOrder++;
    const uniq = new Set(keys); const dups = n - uniq.size;
    const span = n ? Math.round((Math.max(...keys) - Math.min(...keys)) / 3600000) + 1 : 0; const missing = span - uniq.size;
    add("Row count", "04_Hourly", `${n.toLocaleString("en-US")} rows (${(n / 24).toFixed(1)} days)`, n >= 8760 ? "pass" : n >= 24 * 28 ? "warn" : "fail", "≥ 8,760 rows recommended (one year)");
    add("Duplicate timestamps", "04_Hourly", dups, dups ? "fail" : "pass", "0 allowed");
    add("Missing timestamps (gaps in time axis)", "04_Hourly", missing, missing === 0 ? "pass" : missing <= 24 ? "warn" : "fail", "0 pass, ≤24 warn");
    add("Out-of-order rows", "04_Hourly", outOfOrder, outOfOrder ? "warn" : "pass", "rows must be sorted by time");
    // blanks -> interpolate (≤6 h) ; negatives ; spikes ; flat lines
    const cleaned = {}; const flags = { blanks: 0, interp: 0, longGaps: 0, neg: 0, spikes: [], flat: [] };
    for (const c of hourCols) {
      const x = Float64Array.from(H.col[c]); const bl = H.blank[c].concat([]);
      for (let i = 0; i < n; i++) if (isNaN(x[i]) && !bl.includes(i)) bl.push(i);
      bl.sort((a, b) => a - b);
      let runs = 0, longest = 0;
      for (let k = 0; k < bl.length;) {
        let j = k; while (j + 1 < bl.length && bl[j + 1] === bl[j] + 1) j++;
        const a = bl[k] - 1, b = bl[j] + 1, len = j - k + 1; runs++; longest = Math.max(longest, len);
        for (let i = bl[k]; i <= bl[j]; i++) {
          if (a >= 0 && b < n) x[i] = x[a] + (x[b] - x[a]) * (i - a) / (b - a); else x[i] = a >= 0 ? x[a] : b < n ? x[b] : 0;
        }
        k = j + 1;
      }
      cleaned[c] = x;
      if (bl.length) { add("Blank values (estimated by linear interpolation)", c, `${bl.length} cells in ${runs} run(s), longest ${longest} h`, longest > 6 ? "fail" : "warn", "≤ 6 h runs interpolated; longer fails", "Rule: Oracle MDM-style VEE estimation"); flags.blanks += bl.length; }
      let neg = 0; for (let i = 0; i < n; i++) if (x[i] < 0 && c !== "outdoor_DB_C" && c !== "outdoor_WB_C") neg++;
      if (neg) { add("Negative values", c, neg, "fail", "physical quantities ≥ 0"); flags.neg += neg; }
      // spikes vs hour-of-week profile
      const sum = new Float64Array(336), sq = new Float64Array(336), cnt = new Float64Array(336);
      const hk = i => (H.dow[i] * 24 + H.h[i]) * 2 + H.prod[i];   // hour-of-week profile, split by production state
      for (let i = 0; i < n; i++) { const k = hk(i); sum[k] += x[i]; sq[k] += x[i] * x[i]; cnt[k]++; }
      let sp = 0; const spList = [];
      for (let i = 0; i < n; i++) {
        const k = hk(i); if (cnt[k] < 4) continue; const mu = sum[k] / cnt[k]; const sd = Math.sqrt(Math.max(0, sq[k] / cnt[k] - mu * mu));
        if (sd > 0 && Math.abs(x[i] - mu) > 3 * sd) { sp++; if (spList.length < 6) spList.push(`${H.ts[i]} (${x[i].toFixed(1)} vs μ ${mu.toFixed(1)}, σ ${sd.toFixed(1)})`); }
      }
      if (sp) { add("Spikes > 3σ of hour-of-week profile (same production state)", c, `${sp} h (${(100 * sp / n).toFixed(2)}%)`, sp / n > 0.01 ? "fail" : "warn", "flagged, not altered", spList.join("; ")); flags.spikes.push({ c, n: sp }); }
      // flat lines while producing
      if (!c.startsWith("outdoor")) {
        let fl = 0, run = 1; const flList = [];
        for (let i = 1; i <= n; i++) {
          if (i < n && x[i] === x[i - 1] && H.prod[i] && H.prod[i - 1]) run++;
          else { if (run >= 6) { fl += run; if (flList.length < 4) flList.push(`${H.ts[i - run]} → ${run} h at ${x[i - 1]}`); } run = 1; }
        }
        if (fl) { add("Flat-line ≥ 6 h while production_flag = 1", c, `${fl} h`, "warn", "frozen meter / comms suspected", flList.join("; ")); flags.flat.push({ c, n: fl }); }
      }
    }
    // reconciliation hourly vs monthly bills
    const byMonth = {}; for (let i = 0; i < n; i++) { const k = `${H.y[i]}-${String(H.mo[i]).padStart(2, "0")}`; byMonth[k] = (byMonth[k] || 0) + cleaned.site_elec_kWe_actual[i]; }
    const recon = [];
    for (const r of M.monthly) if (byMonth[r.month] !== undefined) {
      const res = (byMonth[r.month] - r.elec) / r.elec; recon.push({ month: r.month, hourly: byMonth[r.month], bill: r.elec, res });
    }
    const worst = recon.reduce((a, r) => Math.max(a, Math.abs(r.res)), 0);
    add("Hourly Σ site_elec vs monthly elec_kWh", `${recon.length} months overlap`, recon.length ? `max |residual| ${(100 * worst).toFixed(2)}%` : "no overlap", !recon.length ? "warn" : worst <= 0.02 ? "pass" : worst <= 0.05 ? "warn" : "fail", "|Σhourly − bill| / bill ≤ 2% pass, ≤ 5% warn");
    // monthly sheet sanity
    let mneg = 0; for (const r of M.monthly) for (const k of ["elec", "gas", "diesel", "water", "prod"]) if (r[k] < 0) mneg++;
    add("Monthly values non-negative", "03_Monthly", mneg, mneg ? "fail" : "pass", "all ≥ 0");
    const mm = M.monthly.map(r => r.month); let mgap = 0; for (let i = 1; i < mm.length; i++) { const a = M.monthly[i - 1], b = M.monthly[i]; if ((b.y * 12 + b.m) - (a.y * 12 + a.m) !== 1) mgap++; }
    add("Monthly series continuous", "03_Monthly", `${M.monthly.length} months, ${mgap} break(s)`, mgap ? "warn" : "pass", "consecutive months");
    const summary = { pass: checks.filter(c => c.status === "pass").length, warn: checks.filter(c => c.status === "warn").length, fail: checks.filter(c => c.status === "fail").length };
    return { checks, cleaned, recon, summary, flags };
  }

  /* ---------------------------------------------------------------- baseline (P2, P3) */
  function baseline(M, opt) {
    opt = opt || {}; const mon = M.monthly; const nAll = mon.length;
    const period = opt.period || "first12";
    const fitIdx = period === "all" || nAll < 24 ? mon.map((_, i) => i) : mon.slice(0, 12).map((_, i) => i);
    const res = {};
    function fit(key, drivers, label) {
      const rows = fitIdx.filter(i => drivers.every(d => isNum(mon[i][d])) && isNum(mon[i][key]));
      if (rows.length < drivers.length + 2) return { error: "Not enough months with all drivers." };
      for (const d of drivers) { const v = rows.map(i => mon[i][d]); if (Math.max(...v) - Math.min(...v) < 1e-9) return { error: `Driver '${d}' has no variance in the baseline period.` }; }
      const X = rows.map(i => [1].concat(drivers.map(d => mon[i][d]))); const y = rows.map(i => mon[i][key]);
      const o = ols(X, y, ["intercept"].concat(drivers)); if (o.error) return o;
      o.label = label; o.drivers = drivers; o.fitMonths = rows.map(i => mon[i].month);
      o.pred = mon.map(r => drivers.every(d => isNum(r[d])) ? o.beta[0] + drivers.reduce((s, d, j) => s + o.beta[j + 1] * r[d], 0) : null);
      o.actual = mon.map(r => r[key]);
      let cs = 0; o.cusum = mon.map((r, i) => (o.pred[i] === null ? null : (cs += r[key] - o.pred[i])));
      const pv = o.p.slice(1);
      o.gates = [
        { std: "DOE 50001 Ready", test: "Model F-test p < 0.10", value: o.pF, pass: o.pF < 0.10, fmt: "p" },
        { std: "DOE 50001 Ready", test: "Each driver p < 0.20", value: Math.max(...pv), pass: pv.every(p => p < 0.20), fmt: "p" },
        { std: "DOE 50001 Ready", test: "At least one driver p < 0.10", value: Math.min(...pv), pass: pv.some(p => p < 0.10), fmt: "p" },
        { std: "DOE 50001 Ready", test: "R² ≥ 0.50", value: o.R2, pass: o.R2 >= 0.5, fmt: "r" },
        { std: "DOE 50001 Ready", test: "≥ 12 months of data", value: o.n, pass: o.n >= 12, fmt: "n" },
        { std: "LBNL M&V 2.0", test: "R² > 0.70", value: o.R2, pass: o.R2 > 0.7, fmt: "r" },
        { std: "LBNL M&V 2.0", test: "CV(RMSE) < 25%", value: o.cvrmse, pass: o.cvrmse < 0.25, fmt: "pct" },
        { std: "LBNL M&V 2.0", test: "|NMBE| < 0.5%", value: o.nmbe, pass: Math.abs(o.nmbe) < 0.005, fmt: "pct" }
      ];
      o.passAll = o.gates.every(g => g.pass);
      // reporting period = months after the fit window (or the last 12 if fit on all)
      const lastFit = Math.max(...rows); const rep = period === "all" || nAll < 24 ? mon.slice(-12).map((_, j) => nAll - 12 + j) : mon.map((_, i) => i).filter(i => i > lastFit).slice(-12);
      const sa = rep.reduce((s, i) => s + mon[i][key], 0), sp = rep.reduce((s, i) => s + (o.pred[i] || 0), 0);
      o.report = { months: rep.map(i => mon[i].month), actual: sa, adjusted: sp, enpi: sa / sp, savings: sp - sa, inSample: period === "all" || nAll < 24 };
      const base12 = fitIdx.slice(-12); const bA = base12.reduce((s, i) => s + mon[i][key], 0), bP = base12.reduce((s, i) => s + mon[i].prod, 0);
      const rP = rep.reduce((s, i) => s + mon[i].prod, 0);
      o.intensity = { base: bA / bP, report: sa / rP };
      return o;
    }
    res.elec = fit("elec", ["cdd", "prod"], "Electricity (kWh) = b0 + b1·CDD18 + b2·Production");
    const hasHdd = mon.every(r => isNum(r.hdd));
    res.gas = fit("gas", hasHdd ? ["hdd", "prod"] : ["tavg", "prod"], hasHdd ? "Gas (MWh) = b0 + b1·HDD18 + b2·Production" : "Gas (MWh) = b0 + b1·T_avg + b2·Production");
    if (res.gas && !res.gas.error) {
      const bad = res.gas.p.slice(1).map((p, j) => (p >= 0.2 ? res.gas.drivers[j] : null)).filter(Boolean);
      if (bad.length) {   // ISO 50006: drop non-significant drivers, refit
        const keep = res.gas.drivers.filter(d => !bad.includes(d)); if (keep.length) { const g2 = fit("gas", keep, "Gas (MWh) = b0 + " + keep.map((d, j) => `b${j + 1}·${d.toUpperCase()}`).join(" + ")); if (!g2.error) { g2.note = `Driver(s) ${bad.join(", ")} dropped (p ≥ 0.20) and model refitted.`; res.gas = g2; } }
      }
    }
    res.period = period;
    return res;
  }

  /* ---------------------------------------------------------------- equipment physics */
  function boilerEff(u, plr) {
    if (plr <= 0.25) return u.e25;
    if (plr <= 0.5) return u.e25 + (u.e50 - u.e25) * (plr - 0.25) / 0.25;
    if (plr <= 0.75) return u.e50 + (u.e75 - u.e50) * (plr - 0.5) / 0.25;
    if (plr <= 1) return u.e75 + (u.e100 - u.e75) * (plr - 0.75) / 0.25;
    return u.e100;
  }

  /** Build a "system" object: units, per-hour demand and a unit cost function power(u,Q,t). */
  function makeSystems(M, cleaned, opt) {
    const H = M.hourly, n = H.n, S = M.site;
    const WB = cleaned.outdoor_WB_C;
    // ---- chillers
    const ch = M.chillers, kc = ch.length;
    const capA = new Float64Array(n * kc), Kf = new Float64Array(n * kc), ecwt = new Float64Array(n * kc);
    for (let t = 0; t < n; t++) for (let u = 0; u < kc; u++) {
      const c = ch[u]; const e = Math.max(S.min_ECWT_C, WB[t] + c.appr);
      const f = 1 + c.coeff * (e - c.ref); const ca = c.cap * (1 - S.chiller_cap_derate_per_K * Math.max(0, e - c.ref));
      ecwt[t * kc + u] = e; capA[t * kc + u] = ca; Kf[t * kc + u] = ca / c.cop * f;
    }
    const np1 = opt.np1 === "force" ? true : opt.np1 === "off" ? false : ch.some(c => c.np1);
    const chillers = {
      key: "ch", name: "Chiller plant", carrier: "elec", unitLabel: "kWe", units: ch, k: kc, demand: cleaned.cooling_load_kWth, measured: cleaned.chiller_plant_kWe_actual,
      on: H.chon, hasOn: H.hasOn.ch, split: S.chiller_actual_split, np1,
      cap: (u, t) => capA[t * kc + u],
      power: (u, Q, t) => { const c = ch[u], i = t * kc + u; let p = Q / capA[i]; if (p < c.minPLR) p = c.minPLR; return Kf[i] * (c.a + c.b * p + c.c * p * p); },
      ecwt: (u, t) => ecwt[t * kc + u]
    };
    // ---- compressors
    const cp = M.compressors, kk = cp.length;
    const pcur = Math.max(...cp.map(c => c.pcur || 0)), pmin = Math.max(...cp.map(c => c.pmin || 0));
    const leakFrac = (() => { const v = cp.map(c => c.leak).filter(isNum); return v.length ? v.reduce((a, b) => a + b, 0) / v.length : 0; })();
    let prodAir = 0, prodN = 0; for (let t = 0; t < n; t++) if (H.prod[t]) { prodAir += cleaned.air_demand_m3min[t]; prodN++; }
    const meanProdAir = prodN ? prodAir / prodN : 0; const leakFlow = leakFrac * meanProdAir;
    const dBar = opt.pressure && pcur > pmin ? pcur - pmin : 0;
    const pFactor = 1 - (S.pressure_power_pct_per_bar / 100) * dBar;
    const leakNew = leakFlow * (pmin + 1.013) / (pcur + 1.013);
    const airD = Float64Array.from(cleaned.air_demand_m3min, v => (dBar > 0 ? Math.max(0, v - (leakFlow - leakNew)) : v));
    const compressors = {
      key: "cp", name: "Compressed air", carrier: "elec", unitLabel: "kWe", units: cp, k: kk, demand: airD, measured: cleaned.compressor_kWe_actual,
      on: H.cpon, hasOn: H.hasOn.cp, split: S.compressor_actual_split, np1: false,
      cap: (u) => cp[u].flow,
      power: (u, Q) => { const c = cp[u]; if (c.type === "VSD") { let f = Q / c.flow; if (f < c.vmin) f = c.vmin; return pFactor * c.full * (c.va + c.vb * f); } return pFactor * (c.unload + (c.full - c.unload) * Math.min(1, Q / c.flow)); },
      pressure: { pcur, pmin, dBar, pFactor, leakFrac, leakFlow, leakNew, meanProdAir }
    };
    // ---- boilers
    const bl = M.boilers, kb = bl.length, L = S.boiler_cycling_loss;
    const boilers = {
      key: "bl", name: "Boilers", carrier: "gas", unitLabel: "kW gas", units: bl, k: kb, demand: cleaned.heat_load_kWth, measured: cleaned.boiler_gas_kWh_actual,
      on: H.blon, hasOn: H.hasOn.bl, split: S.boiler_actual_split, np1: false,
      cap: (u) => bl[u].cap,
      power: (u, Q) => { const b = bl[u], qmin = b.minL * b.cap; if (Q >= qmin) return Q / boilerEff(b, Q / b.cap); const fmin = qmin / boilerEff(b, b.minL); return fmin * (L + (1 - L) * Q / qmin); }
    };
    return { chillers, compressors, boilers };
  }

  /** Convexity check of each unit's cost curve on a 1% grid (hour 0 parameters). */
  function convexity(sys) {
    const out = [];
    for (let u = 0; u < sys.k; u++) {
      const cap = sys.cap(u, 0); let ok = true, worst = 0; const P = [];
      for (let i = 0; i <= 100; i++) P.push(sys.power(u, cap * i / 100, 0));
      const scale = Math.max(...P.map(Math.abs)) || 1;
      for (let i = 1; i < 100; i++) { const d2 = P[i + 1] - 2 * P[i] + P[i - 1]; if (d2 < -1e-9 * scale) { ok = false; worst = Math.min(worst, d2); } }
      out.push({ id: sys.units[u].id, convex: ok, worst });
    }
    return out;
  }

  /** Optimal load split for one combination (bit mask) in hour t. Returns total cost-power or Infinity. q receives per-unit loads. */
  function allocate(sys, t, mask, D, q, method) {
    const k = sys.k; const list = []; let capSum = 0, capMax = 0;
    for (let u = 0; u < k; u++) { q[u] = 0; if (mask & (1 << u)) { list.push(u); const c = sys.cap(u, t); capSum += c; if (c > capMax) capMax = c; } }
    if (!list.length) return D <= 1e-9 ? 0 : Infinity;
    if (capSum < D - 1e-9) return Infinity;
    if (sys.np1 && capSum - capMax < D - 1e-9) return Infinity;
    const m = list.length;
    if (method === "greedy" || m === 1) {
      if (m === 1) { const u = list[0]; q[u] = D; return sys.power(u, D, t); }
      const step = new Float64Array(m), cur = new Float64Array(m), Pc = new Float64Array(m), r = new Float64Array(m), cap = new Float64Array(m);
      for (let i = 0; i < m; i++) { const u = list[i]; cap[i] = sys.cap(u, t); step[i] = cap[i] / 100; Pc[i] = sys.power(u, 0, t); r[i] = (sys.power(u, step[i], t) - Pc[i]) / step[i]; }
      let rem = D;
      while (rem > 1e-9) {
        let bi = -1, br = Infinity; for (let i = 0; i < m; i++) if (r[i] < br) { br = r[i]; bi = i; }
        if (bi < 0) return Infinity;
        const room = cap[bi] - cur[bi]; const d = Math.min(step[bi], rem, room);
        cur[bi] += d; rem -= d; const u = list[bi]; Pc[bi] = sys.power(u, cur[bi], t);
        const room2 = cap[bi] - cur[bi];
        if (room2 <= 1e-9) r[bi] = Infinity; else { const s = Math.min(step[bi], room2); r[bi] = (sys.power(u, cur[bi] + s, t) - Pc[bi]) / s; }
      }
      let tot = 0; for (let i = 0; i < m; i++) { q[list[i]] = cur[i]; tot += Pc[i]; }
      return tot;
    }
    // non-convex: exhaustive 1% grid on the first m-1 units, last unit takes the remainder (m <= 3), else DP on a 100-step grid
    if (m <= 3) {
      let best = Infinity; const bq = new Float64Array(m); const c = list.map(u => sys.cap(u, t));
      const rec = (i, left, acc, qs) => {
        if (i === m - 1) { if (left < -1e-9 || left > c[i] + 1e-9) return; const v = acc + sys.power(list[i], Math.max(0, left), t); if (v < best) { best = v; for (let j = 0; j < m - 1; j++) bq[j] = qs[j]; bq[m - 1] = Math.max(0, left); } return; }
        for (let g = 0; g <= 100; g++) { const qi = c[i] * g / 100; if (qi > left + 1e-9) break; qs[i] = qi; rec(i + 1, left - qi, acc + sys.power(list[i], qi, t), qs); }
      };
      rec(0, D, 0, new Float64Array(m));
      // also try the mirror (last unit on grid) for 2 units to sharpen resolution
      if (m === 2) for (let g = 0; g <= 100; g++) { const q2 = c[1] * g / 100, q1 = D - q2; if (q1 < -1e-9 || q1 > c[0] + 1e-9) continue; const v = sys.power(list[0], Math.max(0, q1), t) + sys.power(list[1], q2, t); if (v < best) { best = v; bq[0] = Math.max(0, q1); bq[1] = q2; } }
      for (let i = 0; i < m; i++) q[list[i]] = bq[i];
      return best;
    }
    const N = 100, dq = D / N; let prev = new Float64Array(N + 1).fill(Infinity); prev[0] = 0; const choice = [];
    for (let i = 0; i < m; i++) {
      const u = list[i], cap = sys.cap(u, t), nx = new Float64Array(N + 1).fill(Infinity), ch = new Int16Array(N + 1);
      for (let s = 0; s <= N; s++) if (prev[s] < Infinity) for (let j = 0; s + j <= N && j * dq <= cap + 1e-9; j++) { const v = prev[s] + sys.power(u, j * dq, t); if (v < nx[s + j]) { nx[s + j] = v; ch[s + j] = j; } }
      choice.push(ch); prev = nx;
    }
    if (prev[N] === Infinity) return Infinity;
    let s = N; for (let i = m - 1; i >= 0; i--) { const j = choice[i][s]; q[list[i]] = j * dq; s -= j; }
    return prev[N];
  }

  /** Allocation that reproduces the ACTUAL control rule for the recorded on-set. */
  function allocActual(sys, t, ids, q) {
    const k = sys.k; for (let u = 0; u < k; u++) q[u] = 0;
    const list = ids.map(id => sys.units.findIndex(x => x.id === id)).filter(u => u >= 0);
    const D = sys.demand[t]; if (!list.length) return { cost: NaN, mask: 0, over: D > 0 };
    let mask = 0; for (const u of list) mask |= 1 << u;
    const caps = list.map(u => sys.cap(u, t)); const capSum = caps.reduce((a, b) => a + b, 0); let over = false;
    if (sys.split === "sequence") { let rem = D; list.forEach((u, i) => { const x = Math.min(rem, caps[i]); q[u] = x; rem -= x; }); over = rem > 1e-6; }
    else { const plr = Math.min(1, D / capSum); over = D > capSum + 1e-6; list.forEach((u, i) => (q[u] = plr * caps[i])); }
    let cost = 0; for (const u of list) cost += sys.power(u, q[u], t);
    return { cost, mask, over };
  }

  /** Exact unit commitment over the whole horizon: per-hour optimal dispatch for every on/off combination,
   *  then a dynamic-programming (Viterbi) pass with start-up costs and minimum up/down times. */
  function commit(sys, priceArr, progress) {
    const n = sys.demand.length, k = sys.k, M = 1 << k, units = sys.units;
    const conv = convexity(sys); const method = conv.every(c => c.convex) ? "greedy" : "enum";
    const costT = new Float64Array(n * M), powT = new Float64Array(n * M), q = new Float64Array(k);
    let unmetHours = 0;
    for (let t = 0; t < n; t++) {
      const D = sys.demand[t]; let any = false;
      for (let m = 0; m < M; m++) { const p = allocate(sys, t, m, D, q, method); powT[t * M + m] = p; costT[t * M + m] = p * priceArr[t]; if (p < Infinity) any = true; }
      if (!any) { unmetHours++; let p = 0; for (let u = 0; u < k; u++) p += sys.power(u, sys.cap(u, t), t); powT[t * M + M - 1] = p; costT[t * M + M - 1] = p * priceArr[t] + 1e9; }
      if (progress && (t % 730 === 0)) progress(t / n);
    }
    // ---- state space: per unit, on-counter 1..UT or off-counter 1..DT
    const UT = units.map(u => u.up || 1), DT = units.map(u => u.down || 1), base = units.map((_, u) => UT[u] + DT[u]);
    let NS = 1; for (const b of base) NS *= b;
    const decode = (s) => { const st = []; for (let u = 0; u < k; u++) { st.push(s % base[u]); s = Math.floor(s / base[u]); } return st; };
    const encode = (st) => { let s = 0, mul = 1; for (let u = 0; u < k; u++) { s += st[u] * mul; mul *= base[u]; } return s; };
    const maskOf = new Int32Array(NS); for (let s = 0; s < NS; s++) { const st = decode(s); let m = 0; st.forEach((v, u) => { if (v < UT[u]) m |= 1 << u; }); maskOf[s] = m; }
    const nextS = new Int32Array(NS * M).fill(-1), suC = new Float64Array(NS * M), nSU = new Int8Array(NS * M);
    for (let s = 0; s < NS; s++) {
      const st = decode(s);
      for (let m = 0; m < M; m++) {
        const ns = []; let ok = true, sc = 0, cnt = 0;
        for (let u = 0; u < k; u++) {
          const on = st[u] < UT[u], c = on ? st[u] + 1 : st[u] - UT[u] + 1, want = !!(m & (1 << u));
          if (on && want) ns.push(Math.min(c + 1, UT[u]) - 1);
          else if (on && !want) { if (c < UT[u]) { ok = false; break; } ns.push(UT[u]); }
          else if (!on && want) { if (c < DT[u]) { ok = false; break; } ns.push(0); sc += units[u].su || 0; cnt++; }
          else ns.push(UT[u] + Math.min(c + 1, DT[u]) - 1);
        }
        if (ok) { nextS[s * M + m] = encode(ns); suC[s * M + m] = sc; nSU[s * M + m] = cnt; }
      }
    }
    // ---- Viterbi
    const bp = new Int32Array(n * NS); let cur = new Float64Array(NS).fill(Infinity), nxt = new Float64Array(NS);
    let relaxed = 0;
    for (let m = 0; m < M; m++) { const c = costT[m]; if (c < Infinity) { const st = []; for (let u = 0; u < k; u++) st.push(m & (1 << u) ? UT[u] - 1 : UT[u] + DT[u] - 1); const s = encode(st); if (c < cur[s]) { cur[s] = c; bp[s] = -1; } } }
    for (let t = 1; t < n; t++) {
      nxt.fill(Infinity); const off = t * M, bo = t * NS;
      for (let s = 0; s < NS; s++) { const cs = cur[s]; if (cs === Infinity) continue; const so = s * M;
        for (let m = 0; m < M; m++) { const c = costT[off + m]; if (c === Infinity) continue; const ns = nextS[so + m]; if (ns < 0) continue; const v = cs + c + suC[so + m]; if (v < nxt[ns]) { nxt[ns] = v; bp[bo + ns] = s; } } }
      let any = false; for (let s = 0; s < NS; s++) if (nxt[s] < Infinity) { any = true; break; }
      if (!any) { // relax dynamics for this hour (flagged)
        relaxed++; let bestPrev = 0; for (let s = 1; s < NS; s++) if (cur[s] < cur[bestPrev]) bestPrev = s;
        for (let m = 0; m < M; m++) { const c = costT[off + m]; if (c === Infinity) continue; const st = []; for (let u = 0; u < k; u++) st.push(m & (1 << u) ? 0 : UT[u]); const ns = encode(st); const v = cur[bestPrev] + c; if (v < nxt[ns]) { nxt[ns] = v; bp[bo + ns] = bestPrev; } }
      }
      const tmp = cur; cur = nxt; nxt = tmp;
      if (progress && (t % 730 === 0)) progress(1 + t / n);
    }
    let sBest = 0; for (let s = 1; s < NS; s++) if (cur[s] < cur[sBest]) sBest = s;
    const objective = cur[sBest];
    const maskT = new Int32Array(n); let s = sBest;
    for (let t = n - 1; t >= 0; t--) { maskT[t] = maskOf[s]; s = t > 0 ? bp[t * NS + s] : s; }
    // ---- recompute allocation for the chosen path + static (hour-by-hour) optimum for explanations
    const optQ = new Float64Array(n * k), optP = new Float64Array(n * k), optTot = new Float64Array(n), staticMask = new Int32Array(n), staticP = new Float64Array(n);
    let starts = 0, suCost = 0;
    for (let t = 0; t < n; t++) {
      const m = maskT[t]; allocate(sys, t, m, sys.demand[t], q, method); let tot = 0;
      for (let u = 0; u < k; u++) { optQ[t * k + u] = q[u]; const p = m & (1 << u) ? sys.power(u, q[u], t) : 0; optP[t * k + u] = p; tot += p; }
      optTot[t] = tot;
      if (t > 0) for (let u = 0; u < k; u++) if ((m & (1 << u)) && !(maskT[t - 1] & (1 << u))) { starts++; suCost += units[u].su || 0; }
      let bm = 0, bc = Infinity; for (let mm = 0; mm < M; mm++) if (costT[t * M + mm] < bc) { bc = costT[t * M + mm]; bm = mm; }
      staticMask[t] = bm; staticP[t] = powT[t * M + bm];
    }
    return { method, conv, NS, M, maskT, optQ, optP, optTot, staticMask, staticP, objective, starts, suCost, unmetHours, relaxed, powT };
  }

  /** View of a system restricted to hours [t0, t1) (used by the independent MILP cross-check). */
  function windowSys(sys, t0, t1) {
    return Object.assign({}, sys, { demand: sys.demand.subarray(t0, t1), cap: (u, t) => sys.cap(u, t + t0), power: (u, Q, t) => sys.power(u, Q, t + t0), ecwt: sys.ecwt ? (u, t) => sys.ecwt(u, t + t0) : undefined });
  }
  function minFeasibleCount(sys, t) { const k = sys.k; const caps = []; for (let u = 0; u < k; u++) caps.push(sys.cap(u, t)); caps.sort((a, b) => b - a); let s = 0; for (let i = 0; i < k; i++) { s += caps[i]; if (s >= sys.demand[t] - 1e-9 && (!sys.np1 || s - caps[0] >= sys.demand[t] - 1e-9)) return i + 1; } return k; }

  /* ---------------------------------------------------------------- dispatch replay (the engine) */
  async function dispatch(M, cleaned, opt, onProgress) {
    opt = opt || {}; const H = M.hourly, n = H.n, S = M.site;
    const price = new Float64Array(n), pname = new Array(n);
    for (let t = 0; t < n; t++) { const p = priceAt(M.tariff, H.dow[t], H.h[t]); price[t] = p.price; pname[t] = p.name; }
    const gasPkWh = S.gas_price_per_MWh / 1000;
    const sysAll = makeSystems(M, cleaned, { np1: opt.np1 || "workbook", pressure: false });
    const order = [sysAll.chillers, sysAll.compressors, sysAll.boilers];
    const out = { price, pname, systems: {}, n };
    const tick = () => new Promise(r => setTimeout(r, 0));
    let stage = 0; const stages = order.length + 1;
    for (const sys of order) {
      const pArr = sys.carrier === "gas" ? new Float64Array(n).fill(gasPkWh) : price;
      const ef = sys.carrier === "gas" ? S.gas_EF_tCO2_per_MWh / 1000 : S.grid_EF_tCO2_per_MWh / 1000;
      if (onProgress) onProgress(stage / stages, `Optimising ${sys.name}…`); await tick();
      const r = commit(sys, pArr, f => onProgress && onProgress((stage + f / 2) / stages, `Optimising ${sys.name}…`));
      // modelled actual
      const k = sys.k, q = new Float64Array(k), actQ = new Float64Array(n * k), actP = new Float64Array(n), actMask = new Int32Array(n);
      let over = 0, missing = 0, actStarts = 0;
      for (let t = 0; t < n; t++) {
        if (!sys.hasOn) { actP[t] = NaN; continue; }
        const a = allocActual(sys, t, sys.on[t] || [], q); actP[t] = a.cost; actMask[t] = a.mask; if (a.over) over++; if (!a.mask) missing++;
        for (let u = 0; u < k; u++) actQ[t * k + u] = q[u];
        if (t > 0) for (let u = 0; u < k; u++) if ((a.mask & (1 << u)) && !(actMask[t - 1] & (1 << u))) actStarts++;
      }
      // same units as actually ran, optimal load split only (separates "load split" from "commitment" in the gap)
      let splitP = 0, splitC = 0;
      if (sys.hasOn) for (let t = 0; t < n; t++) { if (!actMask[t]) continue; let p = allocate(sys, t, actMask[t], sys.demand[t], q, r.method); if (!(p < Infinity) || p > actP[t]) p = actP[t]; splitP += actP[t] - p; splitC += (actP[t] - p) * pArr[t]; }
      // calibration: model on actual pattern vs measured
      let se = 0, sm = 0, smod = 0, cnt = 0;
      for (let t = 0; t < n; t++) if (isFinite(actP[t]) && isFinite(sys.measured[t])) { const e = actP[t] - sys.measured[t]; se += e * e; sm += sys.measured[t]; smod += actP[t]; cnt++; }
      const calib = cnt && sm > 0 ? { cvrmse: Math.sqrt(se / cnt) / (sm / cnt), bias: (smod - sm) / sm, n: cnt } : null;
      // monthly / annual
      const months = []; const mIdx = {}; const agg = (key, t, v) => { const mk = `${H.y[t]}-${String(H.mo[t]).padStart(2, "0")}`; if (!(mk in mIdx)) { mIdx[mk] = months.length; months.push({ month: mk, meas: 0, model: 0, opt: 0, measC: 0, modelC: 0, optC: 0 }); } const o = months[mIdx[mk]]; o[key] += v; };
      for (let t = 0; t < n; t++) {
        agg("meas", t, sys.measured[t]); agg("measC", t, sys.measured[t] * pArr[t]);
        if (sys.hasOn) { agg("model", t, actP[t]); agg("modelC", t, actP[t] * pArr[t]); }
        agg("opt", t, r.optTot[t]); agg("optC", t, r.optTot[t] * pArr[t]);
      }
      const tot = months.reduce((a, o) => { for (const kk of ["meas", "model", "opt", "measC", "modelC", "optC"]) a[kk] += o[kk]; return a; }, { meas: 0, model: 0, opt: 0, measC: 0, modelC: 0, optC: 0 });
      const ref = sys.hasOn ? "model" : "meas";
      tot.gapKWh = tot[ref] - tot.opt; tot.gapC = tot[ref + "C"] - tot.optC; tot.gapCO2 = tot.gapKWh * ef; tot.gapPct = tot.gapKWh / tot[ref];
      tot.splitGapKWh = splitP; tot.splitGapC = splitC; tot.calibResKWh = tot.meas - tot.model; tot.calibResC = tot.measC - tot.modelC;
      out.systems[sys.key] = { sys, r, actQ, actP, actMask, calib, months, tot, over, missing, actStarts, pArr, ef, ref };
      stage++;
    }
    // pressure scenario (compressors) and N+1 policy cost (chillers): exact re-runs
    if (onProgress) onProgress(stage / stages, "Scenarios: pressure reduction…"); await tick();
    const sysP = makeSystems(M, cleaned, { np1: opt.np1 || "workbook", pressure: true }).compressors;
    if (sysP.pressure.dBar > 0) {
      const rp = commit(sysP, price); let kwh = 0, c = 0; for (let t = 0; t < n; t++) { kwh += rp.optTot[t]; c += rp.optTot[t] * price[t]; }
      const base = out.systems.cp.tot; out.pressure = { info: sysP.pressure, kwh, cost: c, savedKWh: base.opt - kwh, savedC: base.optC - c, savedCO2: (base.opt - kwh) * S.grid_EF_tCO2_per_MWh / 1000 };
    } else out.pressure = { info: sysP.pressure, savedKWh: 0, savedC: 0, savedCO2: 0 };
    if (opt.np1Compare) {
      const alt = makeSystems(M, cleaned, { np1: sysAll.chillers.np1 ? "off" : "force" }).chillers; const ra = commit(alt, price);
      let kwh = 0, c = 0; for (let t = 0; t < n; t++) { kwh += ra.optTot[t]; c += ra.optTot[t] * price[t]; }
      out.np1 = { enforced: sysAll.chillers.np1, altKWh: kwh, altC: c, unmet: ra.unmetHours };
    }
    // totals
    const T = { modelC: 0, optC: 0, measC: 0, gapC: 0, gapCO2: 0, gapElecKWh: 0, gapGasKWh: 0 };
    for (const k of ["ch", "cp", "bl"]) { const s = out.systems[k]; T.measC += s.tot.measC; T.modelC += s.tot[s.ref + "C"]; T.optC += s.tot.optC; T.gapC += s.tot.gapC; T.gapCO2 += s.tot.gapCO2; if (s.sys.carrier === "gas") T.gapGasKWh += s.tot.gapKWh; else T.gapElecKWh += s.tot.gapKWh; }
    T.gapPct = T.gapC / T.modelC; out.total = T;
    // top hours by gap with reasons
    const gapH = new Float64Array(n);
    for (const k of ["ch", "cp", "bl"]) { const s = out.systems[k]; if (!s.sys.hasOn) continue; for (let t = 0; t < n; t++) gapH[t] += (s.actP[t] - s.r.optTot[t]) * s.pArr[t]; }
    const idx = Array.from({ length: n }, (_, i) => i).sort((a, b) => gapH[b] - gapH[a]).slice(0, 20);
    out.topHours = idx.map(t => ({ t, ts: H.ts[t], gap: gapH[t], reasons: ["ch", "cp", "bl"].map(k => explainHour(out.systems[k], t)).filter(Boolean) }));
    out.gapH = gapH;
    if (onProgress) onProgress(1, "Done");
    return out;
  }

  function idsOf(sys, mask) { const a = []; for (let u = 0; u < sys.k; u++) if (mask & (1 << u)) a.push(sys.units[u].id); return a; }
  function explainHour(S, t) {
    const sys = S.sys, k = sys.k; if (!sys.hasOn) return null;
    const gap = (S.actP[t] - S.r.optTot[t]) * S.pArr[t]; if (gap < 0.5) return null;
    const am = S.actMask[t], om = S.r.maskT[t];
    const avgPLR = (mask, Q) => { let qs = 0, cs = 0; for (let u = 0; u < k; u++) if (mask & (1 << u)) { qs += Q[t * k + u]; cs += sys.cap(u, t); } return cs ? qs / cs : 0; };
    const na = idsOf(sys, am), no = idsOf(sys, om);
    let txt = `${sys.name}: ${na.length} on (${na.join("+")}) at avg ${(100 * avgPLR(am, S.actQ)).toFixed(0)}% → ${no.length} (${no.join("+")}) at ${(100 * avgPLR(om, S.r.optQ)).toFixed(0)}%`;
    if (am === om) txt = `${sys.name}: same units (${na.join("+")}), better load split`;
    return { sys: sys.key, gap, text: txt };
  }
  /** Binding constraints in hour t of the optimal plan. */
  function bindingAt(S, t) {
    const sys = S.sys, k = sys.k, r = S.r, m = r.maskT[t], out = [];
    const cnt = idsOf(sys, m).length; if (cnt === minFeasibleCount(sys, t)) out.push(sys.np1 ? "N+1" : "capacity");
    if (m !== r.staticMask[t]) out.push("min up/down or start-up cost");
    for (let u = 0; u < k; u++) if (m & (1 << u)) { const c = sys.units[u]; const qq = r.optQ[t * k + u], cap = sys.cap(u, t); const mn = c.minPLR !== undefined ? c.minPLR : c.vmin !== undefined && c.type === "VSD" ? c.vmin : c.minL !== undefined ? c.minL : 0; if (mn && qq < mn * cap - 1e-6) { out.push(`${c.id} below min load`); } if (qq > cap - 1e-6) out.push(`${c.id} at full capacity`); }
    return out;
  }

  /* ---------------------------------------------------------------- HVAC setback (P5, P8) */
  function hvac(M, D, opt) {
    opt = opt || {}; const nExp = opt.exponent || 3; const H = M.hourly, n = H.n, S = M.site;
    let nonProd = 0, starts = 0, sumPnp = 0, sumPp = 0, prodH = 0;
    for (let t = 0; t < n; t++) { if (!H.prod[t]) { nonProd++; sumPnp += D.price[t]; } else { prodH++; sumPp += D.price[t]; } if (t > 0 && H.prod[t] && !H.prod[t - 1]) starts++; }
    const pNP = nonProd ? sumPnp / nonProd : 0, pP = prodH ? sumPp / prodH : 0, pAll = (sumPnp + sumPp) / n;
    const scale = 8760 / n; const efE = S.grid_EF_tCO2_per_MWh / 1000;
    const rows = M.zones.map(z => {
      const nph = isNum(z.nph) ? z.nph : nonProd * scale; const startsY = starts * scale;
      const hours = Math.max(0, nph - startsY * (z.rec || 0));
      const hasRest = isNum(z.achRest);
      const pRest = hasRest ? z.fan * Math.pow(z.achRest / z.achCur, nExp) : null;
      const setKWh = hasRest ? (z.fan - pRest) * hours : 0;
      const opHours = hasRest ? 8760 - hours : 8760;
      const pMinOp = z.fan * Math.pow(z.achMin / z.achCur, nExp);
      const minOpKWh = z.achCur > z.achMin ? (z.fan - pMinOp) * opHours : 0;
      const pricOp = hasRest ? pP : pAll;
      const shadow = nExp * z.fan * Math.pow(z.achMin, nExp - 1) / Math.pow(z.achCur, nExp) * opHours * pricOp;  // EGP per ACH per year at the validated minimum
      const v = z.achCur * z.vol / 3600;
      return { z, hasRest, nph, hours, pRest, setKWh, setC: setKWh * pNP, setCO2: setKWh * efE, gate: hasRest ? "G1" : "G2", pMinOp, minOpKWh, minOpC: minOpKWh * pricOp, opHours, shadow, flow: v, sfp: z.fan / v };
    });
    const tot = rows.reduce((a, r) => ({ setKWh: a.setKWh + r.setKWh, setC: a.setC + r.setC, setCO2: a.setCO2 + r.setCO2, minOpKWh: a.minOpKWh + r.minOpKWh, minOpC: a.minOpC + r.minOpC }), { setKWh: 0, setC: 0, setCO2: 0, minOpKWh: 0, minOpC: 0 });
    return { rows, tot, nonProd: nonProd * scale, starts: starts * scale, pNP, pP, pAll, exponent: nExp };
  }

  /* ---------------------------------------------------------------- rule library */
  function rules(M, V, D, HV) {
    const H = M.hourly, n = H.n, S = M.site, C = V.cleaned, out = [];
    const efE = S.grid_EF_tCO2_per_MWh / 1000, efG = S.gas_EF_tCO2_per_MWh / 1000, gasP = S.gas_price_per_MWh / 1000;
    let pSum = 0; for (let t = 0; t < n; t++) pSum += D.price[t] * C.site_elec_kWe_actual[t];
    let eSum = 0; for (let t = 0; t < n; t++) eSum += C.site_elec_kWe_actual[t];
    const pAvg = pSum / eSum; const sc = 8760 / n;
    const fx = (v, d) => (isFinite(v) ? v.toFixed(d) : "n/a");   // text guard: never print NaN/Infinity
    const sum = (a, f) => { let s = 0; for (let t = 0; t < n; t++) if (!f || f(t)) s += a[t]; return s; };
    const chK = sum(C.chiller_plant_kWe_actual) * sc, cpK = sum(C.compressor_kWe_actual) * sc, gasK = sum(C.boiler_gas_kWh_actual) * sc, heatK = sum(C.heat_load_kWth) * sc, coolK = sum(C.cooling_load_kWth) * sc;
    const R = (o) => { o.lowC = o.low * (o.carrier === "gas" ? gasP : o.carrier === "water" ? S.water_price_per_m3 : pAvg); o.typC = o.typ * (o.carrier === "gas" ? gasP : o.carrier === "water" ? S.water_price_per_m3 : pAvg); o.highC = o.high * (o.carrier === "gas" ? gasP : o.carrier === "water" ? S.water_price_per_m3 : pAvg); o.co2 = o.carrier === "gas" ? o.typ * efG : o.carrier === "water" ? 0 : o.typ * efE; out.push(o); };
    // CHW-01 plant kW/TR
    const kwtr = coolK > 0 ? chK / (coolK / 3.517) : NaN;
    const tgt = [0.8, 0.7, 0.6].map(x => (isFinite(kwtr) ? Math.max(0, 1 - x / kwtr) * chK : 0));
    R({ id: "CHW-01", name: "Chiller plant efficiency (kW/TR, chillers only)", kpi: kwtr, kpiTxt: isFinite(kwtr) ? kwtr.toFixed(3) + " kW/TR" : "n/a (no cooling load in 04_Hourly)", band: "≤0.60 excellent · 0.60–0.80 good · 0.80–1.00 typical · >1.00 poor (bands are for the whole plant incl. CHW/CW pumps and towers; this KPI is chillers only, so it reads optimistic)", status: !isFinite(kwtr) ? "n/a" : kwtr <= 0.6 ? "excellent" : kwtr <= 0.8 ? "good" : kwtr <= 1 ? "typical" : "poor", low: tgt[0], typ: tgt[1], high: tgt[2], carrier: "elec", gate: "G0", formula: "kW/TR = Σ chiller kWe / (Σ cooling kWth / 3.517); saving = (1 − target/actual) × chiller kWh for targets 0.8 / 0.7 / 0.6", src: [SRC.lbnlchiller, SRC.bee] });
    // CHW-02 CHW reset
    const capInst = M.chillers.reduce((a, c) => a + c.cap, 0); let lowLoadK = 0; for (let t = 0; t < n; t++) if (C.cooling_load_kWth[t] < 0.6 * capInst) lowLoadK += C.chiller_plant_kWe_actual[t]; lowLoadK *= sc;
    const resetOn = String(S.chw_reset_enabled).toUpperCase() === "Y"; const dF = 2 * 1.8;
    R({ id: "CHW-02", name: "CHW supply temperature reset", kpi: S.chw_supply_setpoint_C, kpiTxt: `fixed ${S.chw_supply_setpoint_C} °C, reset ${resetOn ? "ON" : "OFF"}`, band: "Reset 2 K at part load, off-coil limited 10–12 °C (dew point)", status: resetOn ? "good" : "gap", low: resetOn ? 0 : 0.01 * dF * lowLoadK, typ: resetOn ? 0 : 0.02 * dF * lowLoadK, high: resetOn ? 0 : 0.03 * dF * lowLoadK, carrier: "elec", gate: "G1", formula: "saving = (1 / 2 / 3 %·°F⁻¹) × 3.6 °F × chiller kWh in hours with load < 60% of installed capacity", src: [SRC.lbnl57260] });
    // CHW-03 tower approach / ECWT
    let ecwtLow = 0, ecwtTyp = 0, ecwtHigh = 0; const bad = [];
    const sch = D.systems.ch; M.chillers.forEach((c, u) => { if (c.appr > 4) { bad.push(`${c.id} ${c.appr} K`); let kw = 0; for (let t = 0; t < n; t++) { const e = sch.sys.ecwt(u, t); if (e > S.min_ECWT_C + 1e-6 && (sch.actMask[t] & (1 << u))) kw += sch.sys.power(u, sch.actQ[t * sch.sys.k + u], t); } const s = c.coeff * (c.appr - 4) * kw * sc; ecwtLow += 0.5 * s; ecwtTyp += 0.75 * s; ecwtHigh += s; } });
    R({ id: "CHW-03", name: "Condenser water: tower approach → ECWT", kpi: Math.max(...M.chillers.map(c => c.appr)), kpiTxt: bad.length ? bad.join(", ") : "all ≤ 4 K", band: `approach ≤ 4 K; Cairo design WB 24.4 °C → ECWT 27–29 °C in summer`, status: bad.length ? "gap" : "good", low: ecwtLow, typ: ecwtTyp, high: ecwtHigh, carrier: "elec", gate: "G0", formula: "saving = coeff × (approach − 4 K) × that chiller's kWh (actual pattern) in hours where ECWT > min_ECWT; 50/75/100% realisation", src: [SRC.noaa, SRC.lbnl57260] });
    // CHW-04 staging
    const plr = (() => { let a = 0, c = 0, b = 0, d = 0; const k = sch.sys.k; for (let t = 0; t < n; t++) for (let u = 0; u < k; u++) { const cap = sch.sys.cap(u, t); if (sch.actMask[t] & (1 << u)) { a += sch.actQ[t * k + u] / cap; c++; } if (sch.r.maskT[t] & (1 << u)) { b += sch.r.optQ[t * k + u] / cap; d++; } } return { act: c ? a / c : NaN, opt: d ? b / d : NaN }; })();
    const g = sch.tot.gapKWh * sc;
    R({ id: "CHW-04", name: "Chiller staging & load split", kpi: plr.act, kpiTxt: `avg running PLR ${fx(100 * plr.act, 0)}% (optimal ${fx(100 * plr.opt, 0)}%)`, band: "Run the fewest, most efficient units near their best PLR (from tab 3 optimum)", status: g > 0.03 * chK ? "gap" : "good", low: 0.6 * g, typ: 0.8 * g, high: g, carrier: "elec", gate: "G0", formula: "saving = modelled-actual − optimal chiller kWh (tab 3) × 60/80/100% realisation", src: [SRC.eplus] });
    // CA-01 leaks
    let np = 0, npn = 0, pp = 0, ppn = 0; for (let t = 0; t < n; t++) { if (H.prod[t]) { pp += C.air_demand_m3min[t]; ppn++; } else { np += C.air_demand_m3min[t]; npn++; } }
    const leakEst = npn && ppn && pp > 0 ? (np / npn) / (pp / ppn) : NaN;
    const leakS = x => (isFinite(leakEst) ? Math.max(0, leakEst - x) * cpK : 0);
    R({ id: "CA-01", name: "Compressed-air leakage", kpi: leakEst, kpiTxt: `${fx(100 * leakEst, 0)}% (no-production flow ÷ production flow); sheet estimate ${(100 * (D.systems.cp.sys.pressure.leakFrac || 0)).toFixed(0)}%`, band: "< 10% good (< 5% with ultrasonic programme) · > 20% poor", status: !isFinite(leakEst) ? "n/a" : leakEst < 0.1 ? "good" : leakEst < 0.2 ? "typical" : "poor", low: 0.5 * leakS(0.10), typ: 0.75 * leakS(0.10), high: leakS(0.10), carrier: "elec", gate: "G0", formula: "leak% ≈ mean air flow with production_flag=0 ÷ mean flow with flag=1; saving = (leak% − 10%) × compressor kWh × 50/75/100%", src: [SRC.cac7] });
    // CA-02 pressure
    const pi = D.systems.cp.sys.pressure; const dB = Math.max(0, pi.pcur - pi.pmin);
    R({ id: "CA-02", name: "Header pressure above requirement", kpi: dB, kpiTxt: `${pi.pcur} bar set vs ${pi.pmin} bar needed (Δ ${dB.toFixed(1)} bar)`, band: "≈ 7% power per bar; 1 bar ≈ 13% less leakage", status: dB > 0.3 ? "gap" : "good", low: 0.05 * dB * cpK, typ: 0.07 * dB * cpK, high: (0.07 * dB + 0.13 * dB * (isFinite(leakEst) ? leakEst : 0)) * cpK, carrier: "elec", gate: "G0", formula: "saving = 5 / 7 / (7 + 13·leak%) %·bar⁻¹ × Δbar × compressor kWh", src: [SRC.atlas, SRC.doeair] });
    // CA-03 specific power
    let kwP = 0, flP = 0; for (let t = 0; t < n; t++) if (H.prod[t]) { kwP += C.compressor_kWe_actual[t]; flP += C.air_demand_m3min[t]; }
    const spw = flP > 0 ? kwP / flP : NaN; const spS = x => (isFinite(spw) ? Math.max(0, 1 - x / spw) * cpK : 0);
    R({ id: "CA-03", name: "Compressed-air specific power", kpi: spw, kpiTxt: `${fx(spw, 2)} kW/(m³/min) in production hours`, band: "≤ 5.5 good · 5.5–7.0 typical · > 7.0 poor (CAGI, converted)", status: !isFinite(spw) ? "n/a" : spw <= 5.5 ? "good" : spw <= 7 ? "typical" : "poor", low: spS(7.0), typ: spS(6.2), high: spS(5.5), carrier: "elec", gate: "G0", formula: "SP = Σ kW / Σ m³/min (production hours); saving = (1 − target/SP) × compressor kWh, targets 7.0 / 6.2 / 5.5", src: [SRC.cac8] });
    // CA-04 heat recovery
    let coinc = 0; for (let t = 0; t < n; t++) if (C.heat_load_kWth[t] > 0.8 * C.compressor_kWe_actual[t]) coinc++;
    const effB = gasK > 0 && heatK > 0 ? heatK / gasK : NaN; const rec = isFinite(effB) ? Math.min(0.8 * cpK, 0.3 * heatK) * coinc / n / effB : 0;
    R({ id: "CA-04", name: "Compressor heat recovery to boiler feed / hot water", kpi: coinc / n, kpiTxt: `${(100 * coinc / n).toFixed(0)}% of hours have a coincident heat sink`, band: "≈ 80% of compressor input is recoverable as heat", status: "opportunity", low: 0.25 * rec, typ: 0.4 * rec, high: 0.6 * rec, carrier: "gas", gate: "G0", formula: "gas saved = min(0.8 × compressor kWh, 30% of heat demand as low-grade sink) × coincidence ÷ boiler η × 25/40/60% utilisation", src: [SRC.doeair] });
    // BLR-01 seasonal efficiency
    const blS = x => (isFinite(effB) ? Math.max(0, 1 - effB / x) * gasK : 0);
    R({ id: "BLR-01", name: "Boiler seasonal efficiency (heat out ÷ gas in)", kpi: effB, kpiTxt: `${fx(100 * effB, 1)}% (GCV)`, band: "≥ 88% good · 80–88% typical · < 80% poor; 1% fuel per 15% excess air, 1% per 45 °F stack", status: !isFinite(effB) ? "n/a" : effB >= 0.88 ? "good" : effB >= 0.8 ? "typical" : "poor", low: blS(0.86), typ: blS(0.88), high: blS(0.9), carrier: "gas", gate: "G0", formula: "η = Σ heat_load / Σ boiler gas; saving = (1 − η/η_target) × gas kWh, targets 86 / 88 / 90%", src: [SRC.lbnl57260] });
    // BLR-02 low-load cycling
    const sbl = D.systems.bl; let cyc = 0; const kb = sbl.sys.k;
    for (let t = 0; t < n; t++) { let any = false; for (let u = 0; u < kb; u++) if (sbl.actMask[t] & (1 << u)) { if (sbl.actQ[t * kb + u] < M.boilers[u].minL * M.boilers[u].cap - 1e-6) any = true; } if (any) cyc++; }
    const gb = sbl.tot.gapKWh * sc;
    R({ id: "BLR-02", name: "Boiler low-load cycling / too many boilers on", kpi: cyc / n, kpiTxt: `${(100 * cyc / n).toFixed(0)}% of hours with a boiler below its turndown`, band: "< 5% good · > 20% poor", status: cyc / n < 0.05 ? "good" : cyc / n < 0.2 ? "typical" : "poor", low: 0.6 * gb, typ: 0.8 * gb, high: gb, carrier: "gas", gate: "G0", formula: "saving = modelled-actual − optimal boiler gas (tab 3) × 60/80/100%", src: [SRC.lbnl57260] });
    // HVAC-01 ACH vs grade range
    const top = g => (g === "C" ? 40 : 20); let a1 = 0, a2 = 0; const hi = [];
    for (const z of M.zones) if (z.achCur > top(z.grade)) { hi.push(`${z.id} ${z.achCur}/h`); a1 += z.fan * (1 - Math.pow(top(z.grade) / z.achCur, 2)) * 8760; a2 += z.fan * (1 - Math.pow(top(z.grade) / z.achCur, 3)) * 8760; }
    R({ id: "HVAC-01", name: "Air-change rate above ISPE range for grade", kpi: hi.length, kpiTxt: hi.length ? hi.join(", ") : "all zones within range", band: "ISPE: Grade C 20–40 /h · D / CNC 6–20 /h (Genentech: −14% site energy)", status: hi.length ? "gap" : "good", low: 0.5 * a1, typ: a1, high: a2, carrier: "elec", gate: "G2", formula: "fan kWh saved = fan_kW × (1 − (ACH_top/ACH)^n) × 8,760 h, n = 2 (typ) / 3 (high)", src: [SRC.ispe2023, SRC.ispe2021] });
    // HVAC-02 setback
    const sRest = M.zones.filter(z => isNum(z.achRest)).length;
    const hv2 = hvac(M, D, { exponent: 2 }).tot.setKWh, hv3 = hvac(M, D, { exponent: 3 }).tot.setKWh;
    R({ id: "HVAC-02", name: "Non-production setback to validated at-rest state", kpi: HV.nonProd, kpiTxt: `${Math.round(HV.nonProd).toLocaleString("en-US")} non-production h/yr; ${sRest}/${M.zones.length} zones have a validated at-rest state`, band: "≈ 50% flow → ~69% fan energy; switching off is not allowed (ECA)", status: "opportunity", low: 0.5 * hv2, typ: hv2, high: hv3, carrier: "elec", gate: "G1", formula: "Σ zones with at-rest state: fan_kW × (1 − (ACH_rest/ACH_op)^n) × setback h; n = 2 typ, 3 high (tab 4)", src: [SRC.eca, SRC.ispe2021] });
    // HVAC-04 reheat + cooling
    const hs = Float64Array.from(C.heat_load_kWth).sort(); const p10 = hs[Math.floor(0.1 * hs.length)];
    let reheat = 0, rh = 0; for (let t = 0; t < n; t++) if (C.outdoor_DB_C[t] >= 24 && C.cooling_load_kWth[t] > 0) { reheat += Math.max(0, C.heat_load_kWth[t] - p10); rh++; }
    reheat *= sc; const rhG = isFinite(effB) ? reheat / effB : 0;
    R({ id: "HVAC-04", name: "Simultaneous cooling and reheat (summer)", kpi: reheat, kpiTxt: `${Math.round(reheat / 1000).toLocaleString("en-US")} MWh_th heat above base load in ${Math.round(rh * sc).toLocaleString("en-US")} h with DB ≥ 24 °C`, band: "3.4 kWh_th + 0.56 kWh_e per °C per 10,000 m³/h of reheat (ISPE 2021)", status: reheat > 0.05 * heatK ? "gap" : "good", low: 0.2 * rhG, typ: 0.4 * rhG, high: 0.6 * rhG, carrier: "gas", gate: "G1", formula: "reheat = Σ max(0, heat − P10(heat)) for DB ≥ 24 °C; gas saved = reheat ÷ η × 20/40/60% (dehumidification control / HR chiller)", src: [SRC.ispe2021, SRC.eeca] });
    // PRC-02 idle
    let ip = 0, ipn = 0, in0 = 0, inn = 0; for (let t = 0; t < n; t++) { if (H.prod[t]) { ip += C.site_elec_kWe_actual[t]; ipn++; } else { in0 += C.site_elec_kWe_actual[t]; inn++; } }
    const idle = inn && ipn && ip > 0 ? (in0 / inn) / (ip / ipn) : NaN, idleK = in0 * sc;
    R({ id: "PRC-02", name: "Idle (non-production) electricity", kpi: idle, kpiTxt: `${fx(100 * idle, 0)}% of production-hour load; ${Math.round(idleK / 1000).toLocaleString("en-US")} MWh/yr idle`, band: "< 40% good · 40–60% typical · > 60% poor (our inference, not a published benchmark)", status: !isFinite(idle) ? "n/a" : idle < 0.4 ? "good" : idle < 0.6 ? "typical" : "poor", low: 0.05 * idleK, typ: 0.1 * idleK, high: 0.15 * idleK, carrier: "elec", gate: "G0", formula: "idle ratio = mean kW (flag 0) ÷ mean kW (flag 1); saving = idle kWh × 5/10/15% (shutdown checklists)", src: [] });
    // PV-01
    const day = []; for (let t = 0; t < n; t++) if (H.h[t] >= 10 && H.h[t] < 15) day.push(C.site_elec_kWe_actual[t]); day.sort((a, b) => a - b);
    const p10day = day.length ? day[Math.floor(0.1 * day.length)] : 0; const kwp = Math.min((S.roof_area_available_m2 || 0) / 6.5, p10day);
    const pvK = kwp * (S.pv_specific_yield_kWh_per_kWp || 0);
    R({ id: "PV-01", name: "Rooftop PV potential (self-consumption)", kpi: kwp, kpiTxt: `${Math.round(kwp)} kWp (area ${S.roof_area_available_m2} m² ÷ 6.5, capped at P10 daytime load ${Math.round(p10day)} kW)`, band: "kWp ≤ min(area/6–7, daytime base load, grid cap); net-metering case-by-case (circular 4/2026)", status: kwp > 0 ? "opportunity" : "n/a", low: 0.9 * pvK, typ: pvK, high: 1.1 * pvK, carrier: "elec", gate: "G0", formula: "kWh = kWp × specific yield (±10%)", src: [SRC.pv] });
    // PW-02 RO recovery
    const rr = (S["ro_recovery_%"] || 0) / 100, feed = S.ro_feed_m3_per_year || 0, rej = feed * (1 - rr);
    R({ id: "PW-02", name: "RO recovery / reject reuse", kpi: rr, kpiTxt: `${(100 * rr).toFixed(0)}% recovery, reject ${Math.round(rej).toLocaleString("en-US")} m³/yr`, band: "≥ 75% recovery; recycling concentrate cuts discharge up to 50%", status: rr >= 0.75 ? "good" : "gap", low: rr >= 0.75 ? 0 : 0.25 * rej, typ: rr >= 0.75 ? 0 : 0.4 * rej, high: rr >= 0.75 ? 0 : 0.5 * rej, carrier: "water", gate: "G1", formula: "water saved = feed × (1 − recovery) × 25/40/50%", src: [SRC.ispepw] });
    // ELEC-01 electrification check
    const copHP = 3.0; const ce = efE * 1000 / copHP, cg = efG * 1000 / effB; const pe = pAvg / copHP, pg = gasP / effB;
    out.push({ id: "ELEC-01", name: "Electrify heat? (heat pump COP 3 vs boiler)", kpi: ce / cg, kpiTxt: `${fx(ce, 3)} vs ${fx(cg, 3)} tCO2/MWh_th; ${fx(pe, 2)} vs ${fx(pg, 2)} ${S.currency}/kWh_th`, band: "Electrify when EF_grid/COP < EF_gas/η (carbon) — check cost too", status: !isFinite(cg) ? "n/a" : ce < cg ? (pe < pg ? "opportunity" : "carbon only") : "not yet", low: 0, typ: 0, high: 0, lowC: 0, typC: 0, highC: 0, co2: 0, carrier: "elec", gate: "G1", formula: "carbon: EF_grid/COP vs EF_gas/η ; cost: price_e/COP vs price_gas/η (strategic, no saving booked)", src: [SRC.eeca] });
    return { list: out, pAvg, refs: { chK, cpK, gasK, heatK, coolK, effB } };
  }

  /* ---------------------------------------------------------------- measures, MACC & portfolio */
  function measures(M, RU, opt) {
    opt = opt || {}; const S = M.site; const r = S["discount_rate_%"] / 100; const efE = S.grid_EF_tCO2_per_MWh / 1000, efG = S.gas_EF_tCO2_per_MWh;
    const pE = RU.pAvg, pG = S.gas_price_per_MWh, pW = S.water_price_per_m3, shadow = opt.shadow ? S.shadow_CO2_price_per_t : 0;
    const crf = (n) => (r === 0 ? 1 / n : r * Math.pow(1 + r, n) / (Math.pow(1 + r, n) - 1));
    const list = M.measures.map(m => {
      const life = m.life || S.analysis_life_default_yrs; const co2 = m.kwh * efE + m.gas * efG;
      const dE = m.kwh * pE + m.gas * pG + m.water * pW; const benefit = dE - m.opex + shadow * co2;
      const ann = 1 / crf(life); const npv = -m.capex + benefit * ann;
      const mac = co2 > 1e-9 ? (crf(life) * m.capex + m.opex - dE) / co2 : null;
      return Object.assign({}, m, { life, co2, dE, benefit, npv, crf: crf(life), mac, payback: benefit > 0 ? m.capex / benefit : null, annuity: ann });
    });
    const budget = isNum(opt.budget) ? opt.budget : S.capex_budget_per_year;
    const rank = g => ({ G0: 0, G1: 1, G2: 2 }[g] ?? 2), maxG = rank(opt.maxGate || "G2");
    list.forEach(m => (m.allowed = rank(m.gate) <= maxG));
    // a measure is also unavailable if its prerequisite is not allowed
    list.forEach(m => { if (m.req) { const q = list.find(x => x.id === m.req); if (!q || !q.allowed) m.allowed = false; } });
    const cand = list.filter(m => m.allowed);
    const res = { list, cand, budget, shadow, r, pE, maxGate: opt.maxGate || "G2" };
    res.npvOpt = selectPortfolio(cand, budget, "npv");
    res.co2Opt = selectPortfolio(cand, budget, "co2");
    if (cand.length <= 20) { res.npvBrute = bruteForce(cand, budget, "npv"); res.co2Brute = bruteForce(cand, budget, "co2"); }
    return res;
  }
  function feasibleSet(list, x, budget) {
    let cap = 0; const g = {};
    for (let i = 0; i < list.length; i++) if (x[i]) { cap += list[i].capex; if (list[i].excl) { if (g[list[i].excl]) return false; g[list[i].excl] = 1; } if (list[i].req) { const j = list.findIndex(m => m.id === list[i].req); if (j < 0 || !x[j]) return false; } }
    return cap <= budget + 1e-6;
  }
  function bruteForce(list, budget, obj) {
    const n = list.length; let best = -Infinity, bx = 0, cnt = 0;
    for (let s = 0; s < (1 << n); s++) {
      const x = list.map((_, i) => (s >> i) & 1); if (!feasibleSet(list, x, budget)) continue; cnt++;
      const npv = list.reduce((a, m, i) => a + (x[i] ? m.npv : 0), 0); const co2 = list.reduce((a, m, i) => a + (x[i] ? m.co2 : 0), 0);
      if (obj === "co2" && npv < -1e-6) continue; const v = obj === "npv" ? npv : co2 + 1e-9 * npv;
      if (v > best + 1e-9) { best = v; bx = s; }
    }
    return { mask: bx, ids: list.filter((_, i) => (bx >> i) & 1).map(m => m.id), feasibleCount: cnt, total: 1 << n };
  }
  /** Exact 0/1 selection by depth-first branch-and-bound. obj 'npv': max ΣNPV ; 'co2': max ΣtCO2 s.t. ΣNPV ≥ 0. */
  function selectPortfolio(list, budget, obj) {
    const n = list.length; const order = list.map((_, i) => i).sort((a, b) => (obj === "npv" ? list[b].npv - list[a].npv : list[b].co2 - list[a].co2));
    const val = i => (obj === "npv" ? list[i].npv : list[i].co2 + 1e-9 * list[i].npv);
    const sufPos = new Float64Array(n + 1), sufNpv = new Float64Array(n + 1);
    for (let d = n - 1; d >= 0; d--) { sufPos[d] = sufPos[d + 1] + Math.max(0, val(order[d])); sufNpv[d] = sufNpv[d + 1] + Math.max(0, list[order[d]].npv); }
    let best = -Infinity, bestX = null, nodes = 0; const x = new Array(n).fill(0); const usedG = {};
    const idIdx = {}; list.forEach((m, i) => (idIdx[m.id] = i));
    function dfs(d, cap, v, npv) {
      nodes++;
      if (v + sufPos[d] <= best + 1e-9) return;                         // bound on objective
      if (obj === "co2" && npv + sufNpv[d] < -1e-6) return;             // NPV >= 0 cannot be reached
      if (d === n) { if (obj === "co2" && npv < -1e-6) return; if (!list.every((m, i) => !x[i] || !m.req || x[idIdx[m.req]])) return; if (v > best + 1e-9) { best = v; bestX = x.slice(); } return; }
      const i = order[d], m = list[i];
      const canTake = cap + m.capex <= budget + 1e-6 && !(m.excl && usedG[m.excl]) && !(m.req && idIdx[m.req] !== undefined && order.indexOf(idIdx[m.req]) < d && !x[idIdx[m.req]]);
      if (canTake) { x[i] = 1; if (m.excl) usedG[m.excl] = 1; dfs(d + 1, cap + m.capex, v + val(i), npv + m.npv); x[i] = 0; if (m.excl) usedG[m.excl] = 0; }
      // a dependant already chosen forbids dropping its prerequisite
      const dependants = list.some((mm, j) => x[j] && mm.req === m.id);
      if (!dependants) dfs(d + 1, cap, v, npv);
    }
    dfs(0, 0, 0, 0);
    const X = bestX || new Array(n).fill(0);
    const sel = list.filter((_, i) => X[i]);
    return { x: X, ids: sel.map(m => m.id), npv: sel.reduce((a, m) => a + m.npv, 0), capex: sel.reduce((a, m) => a + m.capex, 0), co2: sel.reduce((a, m) => a + m.co2, 0), benefit: sel.reduce((a, m) => a + m.benefit, 0), kwh: sel.reduce((a, m) => a + m.kwh, 0), gas: sel.reduce((a, m) => a + m.gas, 0), water: sel.reduce((a, m) => a + m.water, 0), nodes, space: Math.pow(2, n) };
  }

  /* ---------------------------------------------------------------- carbon (P10) */
  function carbon(M, D, MS, opt) {
    opt = opt || {}; const S = M.site, mon = M.monthly;
    const years = {}; for (const r of mon) { (years[r.y] = years[r.y] || []).push(r); }
    const yr = Object.keys(years).map(Number).sort();
    const rows = yr.map(y => { const a = years[y]; const s = k => a.reduce((x, r) => x + (r[k] || 0), 0);
      const gas = s("gas") * S.gas_EF_tCO2_per_MWh, dsl = s("diesel") * S.diesel_EF_kgCO2_per_L / 1000, s2 = s("elec") / 1000 * S.grid_EF_tCO2_per_MWh;
      return { year: y, months: a.length, elecMWh: s("elec") / 1000, gasMWh: s("gas"), dieselL: s("diesel"), prod: s("prod"), s1gas: gas, s1dsl: dsl, s1: gas + dsl, s2, total: gas + dsl + s2, intensity: (gas + dsl + s2) / s("prod") }; });
    const full = rows.filter(r => r.months === 12); const base = full[0] || rows[0], rep = full[full.length - 1] || rows[rows.length - 1];
    const tgtPct = (opt.targetPct !== undefined ? opt.targetPct : S["target_reduction_%"]) / 100, tgtYear = opt.targetYear || S.target_year;
    const target = base.total * (1 - tgtPct);
    const pathAt = y => base.total - (base.total - target) * (y - base.year) / (tgtYear - base.year);
    const port = opt.portfolio || MS.npvOpt; const dispCO2 = D.total.gapCO2 * (8760 / D.n) + (opt.includePressure ? D.pressure.savedCO2 : 0);
    const proj = rep.total - port.co2 - dispCO2;
    return { rows, base, rep, tgtPct, tgtYear, target, pathRep: pathAt(rep.year), pathAt, portCO2: port.co2, dispCO2, projected: proj, gap: proj - target, closedPct: (rep.total - proj) / Math.max(1e-9, rep.total - target) };
  }

  return { VERSION, SRC, SCHEMA, SITE_REQUIRED, buildModel, vee, baseline, dispatch, hvac, rules, measures, carbon, ols, tPvalue2, fPvalue, betai, priceAt, bindingAt, idsOf, makeSystems, commit, allocate, windowSys, fnv1a, selectPortfolio, bruteForce };
})();
if (typeof module !== "undefined") module.exports = UDI;
/* ===ENGINE-END=== */
