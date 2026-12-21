"""Extract the app's computed state (embedded example) for independent comparison. Writes app_state.json."""
import json
from playwright.sync_api import sync_playwright
DAYS = ["2025-03-03", "2025-08-25"]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True, args=["--no-sandbox", "--disable-background-networking"])
    page = b.new_page()
    page.goto("file:///home/claude/udi-demo/UDI_Demo.html")
    page.wait_for_function("() => window.__UDI_READY === true", timeout=60000)
    st = page.evaluate("""async (DAYS) => {
      const S = window.UDI_UI.state, M = S.M, D = S.D, H = M.hourly;
      const A = x => Array.from(x);
      const out = { fp: M.fingerprint, B: {}, D: {}, HV: null, MS: null, CB: null, RU: null, price: A(D.price), ts: H.ts.slice() };
      for (const k of ['elec','gas']) { const o = S.B[k]; out.B[k] = { beta: o.beta, se: o.se, p: o.p, R2: o.R2, adjR2: o.adjR2, F: o.F, pF: o.pF, cvrmse: o.cvrmse, nmbe: o.nmbe, drivers: o.drivers, n: o.n, gates: o.gates.map(g => [g.test, g.value, g.pass]), report: o.report, note: o.note || null }; }
      for (const k of ['ch','cp','bl']) { const s = D.systems[k];
        out.D[k] = { tot: s.tot, calib: s.calib, method: s.r.method, NS: s.r.NS, starts: s.r.starts, actStarts: s.actStarts, suCost: s.r.suCost, objective: s.r.objective, unmet: s.r.unmetHours, relaxed: s.r.relaxed,
          optTot: A(s.r.optTot), actP: A(s.actP), maskT: A(s.r.maskT), actMask: A(s.actMask), optQ: A(s.r.optQ), staticP: A(s.r.staticP), conv: s.r.conv, pArr0: s.pArr[0] }; }
      out.D.total = D.total; out.D.pressure = { savedKWh: D.pressure.savedKWh, savedC: D.pressure.savedC, info: D.pressure.info };
      out.HV = { tot: S.HV.tot, nonProd: S.HV.nonProd, starts: S.HV.starts, pNP: S.HV.pNP, pP: S.HV.pP, rows: S.HV.rows.map(r => ({ id: r.z.id, setKWh: r.setKWh, hours: r.hours, pRest: r.pRest, minOpKWh: r.minOpKWh, shadow: r.shadow, gate: r.gate, sfp: r.sfp })) };
      const hv2 = UDI.hvac(M, D, { exponent: 2 }), hv17 = UDI.hvac(M, D, { exponent: 1.7 }); out.HV2 = hv2.tot.setKWh; out.HV17 = hv17.tot.setKWh; out.HV3 = UDI.hvac(M, D, { exponent: 3 }).tot.setKWh;
      out.MS = { pE: S.MS.pE, budget: S.MS.budget, list: S.MS.list.map(m => ({ id: m.id, crf: m.crf, npv: m.npv, mac: m.mac, co2: m.co2, benefit: m.benefit, payback: m.payback })), npvOpt: { ids: S.MS.npvOpt.ids, npv: S.MS.npvOpt.npv, co2: S.MS.npvOpt.co2, capex: S.MS.npvOpt.capex, nodes: S.MS.npvOpt.nodes }, co2Opt: { ids: S.MS.co2Opt.ids, npv: S.MS.co2Opt.npv, co2: S.MS.co2Opt.co2 }, npvBrute: S.MS.npvBrute.ids, co2Brute: S.MS.co2Brute.ids };
      out.CB = { rows: S.CB.rows, target: S.CB.target, projected: S.CB.projected, gap: S.CB.gap, dispCO2: S.CB.dispCO2, portCO2: S.CB.portCO2, closedPct: S.CB.closedPct };
      out.RU = S.RU.list.map(r => ({ id: r.id, kpi: r.kpi, kpiTxt: r.kpiTxt, status: r.status, low: r.low, typ: r.typ, high: r.high, typC: r.typC, co2: r.co2, gate: r.gate })); out.RUrefs = S.RU.refs; out.pAvg = S.RU.pAvg;
      out.V = { summary: S.V.summary, checks: S.V.checks.map(c => [c.status, c.check, c.scope, String(c.value)]) };
      out.cleaned_wb = A(S.V.cleaned.outdoor_WB_C);
      // engine re-run on the two test days only (free initial state, same as a 24 h MILP)
      out.win = {};
      for (const day of DAYS) { const t0 = H.ts.findIndex(x => x.startsWith(day)); const sysAll = UDI.makeSystems(M, S.V.cleaned, { np1: 'workbook', pressure: false });
        out.win[day] = { t0 };
        for (const k of ['chillers','compressors','boilers']) { const w = UDI.windowSys(sysAll[k], t0, t0 + 24); const pr = k === 'boilers' ? new Float64Array(24).fill(M.site.gas_price_per_MWh / 1000) : D.price.subarray(t0, t0 + 24);
          const r = UDI.commit(w, pr); let cost = 0, kwh = 0; for (let t = 0; t < 24; t++) { cost += r.optTot[t] * pr[t]; kwh += r.optTot[t]; }
          out.win[day][k] = { objective: r.objective, cost, kwh, suCost: r.suCost, starts: r.starts, mask: A(r.maskT), optTot: A(r.optTot), ids: Array.from(r.maskT, m => UDI.idsOf(w, m).join('+')) }; } }
      return out; }""", DAYS)
    json.dump(st, open("/home/claude/udi-qa/app_state.json", "w"))
    print(st["fp"], st["D"]["total"], st["MS"]["npvOpt"])
    b.close()
