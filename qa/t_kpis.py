import json
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True, args=["--no-sandbox","--disable-background-networking"])
    page = b.new_page(viewport={"width":1366,"height":768}); page.goto("file:///home/claude/udi-demo/UDI_Demo.html")
    page.wait_for_function("() => window.__UDI_READY === true", timeout=60000)
    r = page.evaluate("""() => { const o = {}; for (const s of document.querySelectorAll('section.tab')) { o[s.id] = { kpis: Array.from(s.querySelectorAll('.kpi')).map(k => k.innerText.replace(/\\n+/g,' | ')), calc: Array.from(s.querySelectorAll('details')).map(d => (d.querySelector('summary')||{}).innerText), src: Array.from(s.querySelectorAll('a[href^="http"]')).length, h3: Array.from(s.querySelectorAll('h3')).map(h => h.innerText) }; }
      o.trace = Array.from(document.querySelectorAll('#traceTable tbody tr')).map(tr => Array.from(tr.querySelectorAll('td')).map(td => td.innerText).slice(0,7).join(' ¦ '));
      o.thUnits = Array.from(document.querySelectorAll('th')).map(t => t.innerText).filter((v,i,a)=>a.indexOf(v)===i);
      return o; }""")
    # sensitivity: compressor start cost 50 EGP + 4 h min up
    sens = page.evaluate("""() => { const S = window.UDI_UI.state, M = S.M; const out = {};
       for (const [su, up] of [[0,2],[50,2],[200,4]]) { const M2 = Object.assign({}, M, { compressors: M.compressors.map(c => Object.assign({}, c, { su, up })) });
         const sys = UDI.makeSystems(M2, S.V.cleaned, { np1: 'workbook', pressure: false }).compressors; const r = UDI.commit(sys, S.D.price);
         let kwh = 0, c = 0; for (let t = 0; t < r.optTot.length; t++) { kwh += r.optTot[t]; c += r.optTot[t] * S.D.price[t]; }
         const act = S.D.systems.cp.tot.model; out[su + '/' + up] = { kwh, cost: c, starts: r.starts, gapKWh: act - kwh, gapPct: (act - kwh) / act }; }
       // boiler gap if B2 must stay on (hot standby): force both on, optimal split
       const sysB = UDI.makeSystems(M, S.V.cleaned, { np1: 'workbook', pressure: false }).boilers; let kb = 0; const q = new Float64Array(2);
       for (let t = 0; t < sysB.demand.length; t++) kb += UDI.allocate(sysB, t, 3, sysB.demand[t], q, 'enum');
       out.boilerBothOnOptimalSplit = { kwh: kb, gapKWh: S.D.systems.bl.tot.model - kb, gapPct: (S.D.systems.bl.tot.model - kb) / S.D.systems.bl.tot.model };
       return out; }""")
    r["sens"] = sens
    json.dump(r, open("kpis.json","w"), indent=1, ensure_ascii=False)
    b.close()
for k, v in r.items():
    if k.startswith("tab-"): print(k, "\n  KPIs:", v["kpis"], "\n  calc:", v["calc"], "src links:", v["src"])
print("TRACE"); [print(" ", t[:230]) for t in r["trace"]]
print("SENS", json.dumps(r["sens"], indent=1))
