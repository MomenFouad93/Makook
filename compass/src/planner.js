/* Day-ahead planner on top of the UDI engine (engine/src/engine.js, unchanged).
 * 1. forecast  : hourly cooling / air / heat demand from the site's own history (ridge-stabilised least squares)
 * 2. plan      : engine unit commitment (exact DP) for 24 h on forecast x (1 + margin); cost evaluated on the forecast
 * 3. usual     : the combination the operators most often ran at a similar load, priced on the same forecast      */
var PLAN = (function () {
  var DEM = { ch: "cooling_load_kWth", cp: "air_demand_m3min", bl: "heat_load_kWth" };
  var SYSN = { ch: "chillers", cp: "compressors", bl: "boilers" };

  /* ---------- weather */
  function es(T) { return 6.112 * Math.exp(17.62 * T / (243.12 + T)); }               // hPa, Magnus
  function stull(T, RH) {                                                            // wet bulb, Stull 2011
    return T * Math.atan(0.151977 * Math.sqrt(RH + 8.313659)) + Math.atan(T + RH) - Math.atan(RH - 1.676331) + 0.00391838 * Math.pow(RH, 1.5) * Math.atan(0.023101 * RH) - 4.686035;
  }
  function weather(tmin, tmax, rh) {                                                 // min 05:00, max 15:00
    var mean = (tmin + tmax) / 2, e = es(mean) * rh / 100, db = [], wb = [];
    for (var h = 0; h < 24; h++) {
      var x = h >= 5 && h <= 15 ? -Math.cos(Math.PI * (h - 5) / 10) : Math.cos(Math.PI * ((h > 15 ? h - 15 : h + 9)) / 14);
      var T = mean + (tmax - tmin) / 2 * x; db.push(T);
      wb.push(Math.min(T, stull(T, Math.max(5, Math.min(99, 100 * e / es(T))))));
    }
    return { db: db, wb: wb };
  }

  /* ---------- forecast model */
  function feat(db, wb, p, h) {
    var c = Math.max(0, db - 15), k = Math.max(0, 18 - db), a = 2 * Math.PI * h / 24;
    return [1, c, wb, k, p, p * c, p * wb, p * k, Math.sin(a), Math.cos(a), Math.sin(2 * a), Math.cos(2 * a), p * Math.sin(a), p * Math.cos(a)];
  }
  function solve(X, y) {
    var m = X[0].length, n = X.length, s = new Array(m).fill(0), i, j, r;
    for (i = 0; i < n; i++) for (j = 0; j < m; j++) s[j] = Math.max(s[j], Math.abs(X[i][j]));
    for (j = 0; j < m; j++) if (!s[j]) s[j] = 1;
    var A = []; for (j = 0; j < m; j++) A.push(new Float64Array(m + 1));
    for (i = 0; i < n; i++) for (j = 0; j < m; j++) { var xj = X[i][j] / s[j]; if (!xj) continue; A[j][m] += xj * y[i]; for (r = 0; r < m; r++) A[j][r] += xj * X[i][r] / s[r]; }
    for (j = 0; j < m; j++) A[j][j] += 1e-6 * n;
    for (j = 0; j < m; j++) {
      var pv = j; for (r = j + 1; r < m; r++) if (Math.abs(A[r][j]) > Math.abs(A[pv][j])) pv = r;
      var t = A[j]; A[j] = A[pv]; A[pv] = t;
      for (r = 0; r < m; r++) if (r !== j) { var f = A[r][j] / A[j][j]; if (f) for (i = j; i <= m; i++) A[r][i] -= f * A[j][i]; }
    }
    return A.map(function (row, q) { return row[m] / row[q] / s[q]; });
  }
  function dot(a, b) { var s = 0; for (var i = 0; i < a.length; i++) s += a[i] * b[i]; return s; }
  /** Fits on all hours; error is reported on weeks the fit never saw (every 4th week held out). */
  function train(M, cleaned) {
    var H = M.hourly, n = H.n, X = [], out = {}, t;
    for (t = 0; t < n; t++) X.push(feat(cleaned.outdoor_DB_C[t], cleaned.outdoor_WB_C[t], H.prod[t], H.h[t]));
    Object.keys(DEM).forEach(function (k) {
      var y = cleaned[DEM[k]], X1 = [], y1 = [], te = [];
      for (t = 0; t < n; t++) { if (Math.floor(t / 168) % 4 === 3) te.push(t); else { X1.push(X[t]); y1.push(y[t]); } }
      var b = solve(X1, y1), se = 0, sm = 0, bias = 0, under = [];
      te.forEach(function (i) { var f = Math.max(0, dot(b, X[i])), e = f - y[i]; se += e * e; sm += y[i]; bias += e; if (f > 0) under.push(y[i] / f - 1); });
      under.sort(function (a, c) { return a - c; });
      out[k] = { beta: solve(X, y), cv: sm > 0 ? Math.sqrt(se / te.length) / (sm / te.length) : null, bias: sm > 0 ? bias / sm : null, p90: under.length ? under[Math.floor(0.9 * under.length)] : null, nTest: te.length };
    });
    return out;
  }

  /* ---------- defaults for a calendar date, from the same season in the data */
  function defaults(M, cleaned, date) {
    var H = M.hourly, doy = function (m, d) { return Math.round((Date.UTC(2001, m - 1, Math.min(d, m === 2 ? 28 : 31)) - Date.UTC(2001, 0, 1)) / 864e5); };
    var d0 = doy(date.m, date.d), days = {}, t;
    for (t = 0; t < H.n; t++) {
      var dd = Math.abs(doy(H.mo[t], H.d[t]) - d0); dd = Math.min(dd, 365 - dd);
      var key = H.ts[t].slice(0, 10), o = days[key] || (days[key] = { dd: dd, dow: H.dow[t], lo: 99, hi: -99, rh: 0, n: 0, p: [] });
      var T = cleaned.outdoor_DB_C[t], W = cleaned.outdoor_WB_C[t];
      o.lo = Math.min(o.lo, T); o.hi = Math.max(o.hi, T); o.n++;
      o.rh += Math.max(5, Math.min(100, 100 * (es(W) - 0.000665 * 1013 * (T - W)) / es(T))); if (H.prod[t]) o.p.push(H.h[t]);
    }
    var all = Object.keys(days).map(function (k) { return days[k]; }), min = Math.min.apply(null, all.map(function (o) { return o.dd; }));
    var near = all.filter(function (o) { return o.dd <= Math.max(7, min + 7); });
    var avg = function (f) { return near.reduce(function (a, o) { return a + f(o); }, 0) / near.length; };
    var same = all.filter(function (o) { return o.dow === date.dow; }), prod = same.filter(function (o) { return o.p.length > 0; });
    var on = prod.length >= same.length / 2 && prod.length > 0, st = [], en = [];
    (prod.length ? prod : all.filter(function (o) { return o.p.length; })).forEach(function (o) { st.push(Math.min.apply(null, o.p)); en.push(Math.max.apply(null, o.p) + 1); });
    var med = function (a, d) { a.sort(function (x, y) { return x - y; }); return a.length ? a[a.length >> 1] : d; };
    return { far: min > 21, tmin: Math.round(avg(function (o) { return o.lo; })), tmax: Math.round(avg(function (o) { return o.hi; })), rh: Math.round(avg(function (o) { return o.rh / o.n; })), prod: on, start: med(st, 6), end: med(en, 22) };
  }

  /* ---------- plan */
  function planDay(M, cleaned, D, model, inp) {
    var w = weather(inp.tmin, inp.tmax, inp.rh), n = 24, prod = new Uint8Array(24), h;
    for (h = 0; h < 24; h++) prod[h] = inp.prod && (inp.end > inp.start ? h >= inp.start && h < inp.end : h >= inp.start || h < inp.end) ? 1 : 0;
    var fc = { ch: [], cp: [], bl: [] }, need = {};
    for (h = 0; h < 24; h++) { var x = feat(w.db[h], w.wb[h], prod[h], h); ["ch", "cp", "bl"].forEach(function (k) { fc[k].push(Math.max(0, dot(model[k].beta, x))); }); }
    var price = [], pname = []; for (h = 0; h < 24; h++) { var pr = UDI.priceAt(M.tariff, inp.dow, h); price.push(pr.price); pname.push(pr.name); }
    var M2 = Object.assign({}, M, { hourly: { n: n, prod: prod, chon: [], cpon: [], blon: [], hasOn: { ch: false, cp: false, bl: false } } });
    var zero = new Float64Array(24), cl = function (f) { return { outdoor_WB_C: Float64Array.from(w.wb), cooling_load_kWth: Float64Array.from(f.ch), air_demand_m3min: Float64Array.from(f.cp), heat_load_kWth: Float64Array.from(f.bl), chiller_plant_kWe_actual: zero, compressor_kWe_actual: zero, boiler_gas_kWh_actual: zero }; };
    ["ch", "cp", "bl"].forEach(function (k) { need[k] = fc[k].map(function (v) { return v * (1 + inp.margin / 100); }); });
    var opt = { np1: inp.np1 === undefined ? "workbook" : inp.np1 ? "force" : "off", pressure: false };
    var sysF = UDI.makeSystems(M2, cl(fc), opt), sysN = UDI.makeSystems(M2, cl(need), opt), out = { w: w, prod: prod, price: price, pname: pname, sys: {}, cost: 0, usual: 0, co2: 0, co2u: 0, kwh: 0 };
    ["ch", "cp", "bl"].forEach(function (k) {
      var s = sysF[SYSN[k]], sn = sysN[SYSN[k]], K = s.k, hist = D.systems[k], gas = s.carrier === "gas";
      var pArr = Float64Array.from(price, function (v) { return gas ? M.site.gas_price_per_MWh / 1000 : v; }), ef = hist.ef;
      var r = UDI.commit(sn, pArr), mask = Array.from(r.maskT), uo = usualMasks(M, hist, prod, s), usual = uo && uo.masks, q = new Float64Array(K), rows = [], tot = 0, totU = 0, kwh = 0, kwhU = 0;
      var hold = k === "bl" && inp.standby; if (hold) {                                // no run record: assume every boiler is kept hot
        var all = usual ? usual.reduce(function (a, m) { return a | m; }, 0) : (1 << K) - 1; if (usual) usual = usual.map(function () { return all; });
        var short = need[k].some(function (v, i) { var c = 0; for (var j = 0; j < K; j++) if (all & (1 << j)) c += s.cap(j, i); return c < v - 1e-9; });
        mask = mask.map(function (m) { return short ? all | m : all; });                 // usual boilers cannot carry load + margin: add what the optimum adds
      }
      var starts = 0, su = 0, suU = 0;
      s.np1 = false;                                                                 // reserve already guaranteed by the mask
      for (h = 0; h < 24; h++) {
        var P = UDI.allocate(s, h, mask[h], s.demand[h], q, r.method), Q = Array.from(q);
        if (!(P < Infinity)) { P = 0; for (var u = 0; u < K; u++) if (mask[h] & (1 << u)) { Q[u] = s.cap(u, h); P += s.power(u, Q[u], h); } }
        var U = usual ? actualRule(s, h, usual[h]) : null;
        rows.push({ mask: mask[h], q: Q, p: P, plr: plr(s, h, mask[h], Q), um: usual ? usual[h] : 0, more: usual && !hold ? uo.mix[h].reduce(function (a, x) { return a + (bits(x.m) > bits(mask[h]) ? x.w : 0); }, 0) : 0, uq: U ? U.q : null, up: U ? U.p : null, uplr: U ? plr(s, h, usual[h], U.q) : null });
        tot += P * pArr[h]; kwh += P; if (U) { var pu = 0; if (hold) pu = U.p; else uo.mix[h].forEach(function (x) { pu += x.w * actualRule(s, h, x.m).p; }); totU += pu * pArr[h]; kwhU += pu; rows[h].pu = pu; }
        if (h) for (u = 0; u < K; u++) { var b = 1 << u; if ((mask[h] & b) && !(mask[h - 1] & b)) { starts++; su += s.units[u].su || 0; rows[h].su = (rows[h].su || 0) + (s.units[u].su || 0); } }
      }
      // start-ups of usual operation: the recorded average per day (not guessed from the combinations)
      if (usual && !hold) suU = hist.actStarts / (M.hourly.n / 24) * s.units.reduce(function (a, x) { return a + (x.su || 0); }, 0) / K;
      out.sys[k] = { sys: s, rows: rows, fc: fc[k], need: need[k], cost: tot + su, usual: usual ? totU + suU : null, run: tot, runU: usual ? totU : null, kwh: kwh, kwhU: usual ? kwhU : null, starts: starts, unmet: r.unmetHours, hold: !!hold, segs: segments(rows), pArr: pArr };
      out.cost += tot + su; var u0 = usual ? totU + suU : tot + su; out.usual += r.unmetHours ? Math.min(u0, tot + su) : u0;   // no saving is claimed on a load the plant cannot carry
      out.co2 += kwh * ef; out.co2u += (usual ? kwhU : kwh) * ef;
    });
    out.saving = out.usual - out.cost;
    return out;
  }
  function plr(s, t, m, q) { var a = 0, c = 0; for (var u = 0; u < s.k; u++) if (m & (1 << u)) { a += q[u]; c += s.cap(u, t); } return c ? a / c : 0; }
  /** Load split by the site's recorded control rule (same rule the engine calibrates on). */
  function actualRule(s, t, m) {
    var q = new Array(s.k).fill(0), rem = s.demand[t], cs = 0, u, p = 0;
    for (u = 0; u < s.k; u++) if (m & (1 << u)) cs += s.cap(u, t);
    for (u = 0; u < s.k; u++) if (m & (1 << u)) { q[u] = s.split === "sequence" ? Math.min(rem, s.cap(u, t)) : s.cap(u, t) * Math.min(1, cs ? s.demand[t] / cs : 0); rem -= q[u]; p += s.power(u, q[u], t); }
    return { q: q, p: p };
  }
  /** What the operators ran in the 60 historical hours with the same production state and the closest load:
   *  masks = most frequent combination (shown), mix = all of them with their share (priced, so unit rotation is not mistaken for waste). */
  function usualMasks(M, hist, prod, sn) {
    if (!hist.sys.hasOn) return null;
    var H = M.hourly, d = hist.sys.demand, lists = [[], []], t;
    for (t = 0; t < H.n; t++) if (hist.actMask[t]) lists[H.prod[t]].push(t);
    lists.forEach(function (l) { l.sort(function (a, b) { return d[a] - d[b]; }); });
    var mix = [], masks = Array.from(prod, function (p, h) {
      var l = lists[p].length ? lists[p] : lists[1 - p]; var full = (1 << sn.k) - 1; if (!l.length) { mix.push([{ m: full, w: 1 }]); return full; }
      var v = sn.demand[h], lo = 0, hi = l.length; while (lo < hi) { var mid = (lo + hi) >> 1; if (d[l[mid]] < v) lo = mid + 1; else hi = mid; }
      var a = Math.max(0, Math.min(l.length - 60, lo - 30)), c = {}, best = 0, bn = 0;
      for (var i = a; i < Math.min(l.length, a + 60); i++) { var m = hist.actMask[l[i]], cap = 0; for (var u = 0; u < sn.k; u++) if (m & (1 << u)) cap += sn.cap(u, h); if (cap < v - 1e-9) continue; c[m] = (c[m] || 0) + 1; if (c[m] > bn) { bn = c[m]; best = m; } }
      var tot = 0, ks = Object.keys(c); ks.forEach(function (m) { tot += c[m]; });
      mix.push(ks.length ? ks.map(function (m) { return { m: +m, w: c[m] / tot }; }) : [{ m: full, w: 1 }]);
      return best || full;
    });
    return { masks: masks, mix: mix };
  }
  function bits(m) { var n = 0; while (m) { n += m & 1; m >>= 1; } return n; }
  function segments(rows) {
    var out = [], h = 0;
    while (h < 24) { var e = h + 1; while (e < 24 && rows[e].mask === rows[h].mask) e++; var a = 0, c = 0, x = 0, y = 0, z = 0, um = {}, bm = 0, bn = 0; for (var i = h; i < e; i++) { a += rows[i].plr; c += rows[i].more; x += rows[i].p; y += rows[i].up || 0; var m = rows[i].um; um[m] = (um[m] || 0) + 1; if (um[m] > bn) { bn = um[m]; bm = m; } } for (i = h; i < e; i++) if (rows[i].um === bm) z += rows[i].uplr || 0; out.push({ from: h, to: e, mask: rows[h].mask, plr: a / (e - h), um: bm, uplr: bn ? z / bn : 0, mono: bn === e - h, more: c / (e - h), dp: y ? (y - x) / y : 0 }); h = e; }
    return out;
  }
  return { weather: weather, stull: stull, train: train, defaults: defaults, planDay: planDay, feat: feat, actualRule: actualRule };
})();
if (typeof module !== "undefined") module.exports = PLAN;
