// Runs the engine EXTRACTED FROM THE DELIVERED UDI_Demo.html on the embedded example and dumps reference results.
const fs = require('fs');
const html = fs.readFileSync('/home/claude/udi-demo/UDI_Demo.html', 'utf8');
const eng = html.match(/<script id="udi-engine">([\s\S]*?)<\/script>/)[1];
const raw = JSON.parse(html.match(/<script id="udi-example" type="application\/json">([\s\S]*?)<\/script>/)[1]);
const UDI = new Function(eng + '\nreturn UDI;')();
(async () => {
  const b = UDI.buildModel(raw); const M = b.model; const V = UDI.vee(M); const B = UDI.baseline(M);
  const out = { fp: M.fingerprint, baseline: {} };
  for (const k of ['elec', 'gas']) { const o = B[k]; out.baseline[k] = { drivers: o.drivers, beta: o.beta, se: o.se, t: o.t, p: o.p, R2: o.R2, adjR2: o.adjR2, F: o.F, pF: o.pF, cvrmse: o.cvrmse, nmbe: o.nmbe, enpi: o.report.enpi, fit: o.fitMonths }; }
  const H = M.hourly; const price = new Float64Array(H.n); for (let t = 0; t < H.n; t++) price[t] = UDI.priceAt(M.tariff, H.dow[t], H.h[t]).price;
  const sys = UDI.makeSystems(M, V.cleaned, { np1: 'workbook', pressure: false });
  out.days = {};
  for (const day of process.argv.slice(2)) {
    let t0 = H.ts.findIndex(s => s.startsWith(day)); out.days[day] = {};
    for (const k of ['chillers', 'compressors', 'boilers']) {
      const s = sys[k]; const w = UDI.windowSys(s, t0, t0 + 24);
      const pArr = s.carrier === 'gas' ? new Float64Array(24).fill(M.site.gas_price_per_MWh / 1000) : price.subarray(t0, t0 + 24);
      const tA = Date.now(); const r = UDI.commit(w, pArr); const ms = Date.now() - tA;
      let energy = 0; for (let t = 0; t < 24; t++) energy += r.optTot[t] * pArr[t];
      out.days[day][k] = { objective: r.objective, energyCost: energy, startupCost: r.suCost, starts: r.starts, masks: Array.from(r.maskT).map(m => UDI.idsOf(w, m).join('+')), ms, method: r.method };
    }
  }
  // portfolio
  const HV = UDI.hvac(M, { price, n: H.n }, {}); const RU = UDI.rules(M, V, await UDI.dispatch(M, V.cleaned, {}), HV);
  const MS = UDI.measures(M, RU, {});
  out.portfolio = { pE: MS.pE, npv: MS.list.map(m => [m.id, m.npv, m.co2]), npvOpt: MS.npvOpt.ids, npvVal: MS.npvOpt.npv, co2Opt: MS.co2Opt.ids, co2Val: MS.co2Opt.co2, nodes: MS.npvOpt.nodes };
  const MS1 = UDI.measures(M, RU, { maxGate: 'G1' }); out.portfolioG1 = MS1.npvOpt.ids;
  const MS3 = UDI.measures(M, RU, { budget: 3e6 }); out.portfolio3M = MS3.npvOpt.ids;
  // tiny p-value probes for the CDF check
  out.probes = [[2.0, 9], [0.5, 3], [4.2, 21], [1.0, 1]].map(([t, df]) => [t, df, UDI.tPvalue2(t, df)]);
  out.fprobes = [[51.1, 2, 9], [3.2, 1, 20], [0.7, 4, 10]].map(([F, a, c]) => [F, a, c, UDI.fPvalue(F, a, c)]);
  console.log(JSON.stringify(out));
})();
