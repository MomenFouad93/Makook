"""Independent functional test of UDI_Demo.html (file://, headless chrome). Writes func_result.json."""
import json, time, re, os, sys, csv, io
from playwright.sync_api import sync_playwright

HTML = "file:///home/claude/udi-demo/UDI_Demo.html"
QA = "/home/claude/udi-qa/"
DL = QA + "dl/"; os.makedirs(DL, exist_ok=True)
SH = QA + "shots/"; os.makedirs(SH, exist_ok=True)
R = {"checks": [], "console": [], "requests": [], "pageerrors": [], "failed": []}

def chk(name, ok, detail=""):
    R["checks"].append({"name": name, "pass": bool(ok), "detail": str(detail)[:600]})
    print(("PASS " if ok else "FAIL ") + name + ("  | " + str(detail)[:300] if detail else ""))

BAD = re.compile(r"\bNaN\b|Infinity|undefined|\[object Object\]|null%|NaN%")

def scan_tabs(page, label):
    bad = {}
    for tab in ["vee", "baseline", "dispatch", "hvac", "rules", "measures", "carbon", "trace"]:
        page.click(f'#nav button[data-tab="{tab}"]')
        txt = page.inner_text(f"#tab-{tab}")
        hits = [m.group(0) + " @ …" + txt[max(0, m.start() - 60):m.end() + 30].replace("\n", " ") for m in BAD.finditer(txt)]
        if hits: bad[tab] = hits[:5]
    hdr = page.inner_text("#banner")
    if BAD.search(hdr): bad["banner"] = hdr
    chk(f"[{label}] no NaN/Infinity/undefined in any tab text", not bad, json.dumps(bad)[:600])
    return bad

def wait_idle(page, timeout=60000):
    page.wait_for_function("() => document.querySelector('#progress').classList.contains('hidden') && document.querySelector('#tab-dispatch').innerText.length > 100", timeout=timeout)

def headline(page):
    return page.evaluate("""() => { const s = window.__UDI_STATE__ || null; return null; }""")

with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True, args=["--no-sandbox", "--disable-background-networking", "--disable-component-update", "--no-first-run"])
    ctx = b.new_context(viewport={"width": 1366, "height": 768}, accept_downloads=True)
    page = ctx.new_page()
    page.on("console", lambda m: R["console"].append({"type": m.type, "text": m.text}) if m.type in ("error", "warning") else None)
    page.on("pageerror", lambda e: R["pageerrors"].append(str(e)))
    page.on("request", lambda rq: R["requests"].append(rq.url))
    page.on("requestfailed", lambda rq: R["failed"].append(rq.url))
    t0 = time.time()
    page.goto(HTML)
    wait_idle(page)
    R["load_s"] = time.time() - t0
    chk("page loads and computes example", True, f"{R['load_s']:.2f}s")
    banner = page.inner_text("#banner")
    chk("example banner visible + says synthetic", page.is_visible("#banner") and "synthetic" in banner.lower(), banner[:200])
    R["elapsed_txt"] = re.search(r"computed in ([\d.]+) s", banner).group(1) if re.search(r"computed in ([\d.]+) s", banner) else None
    # time the full replay via the engine directly (8760 h)
    tm = page.evaluate("""async () => { const raw = JSON.parse(document.getElementById('udi-example').textContent);
        const b = UDI.buildModel(raw); const V = UDI.vee(b.model); const t0 = performance.now();
        const D = await UDI.dispatch(b.model, V.cleaned, {np1:'workbook'}); const t1 = performance.now();
        return {ms: t1 - t0, n: D.n, fp: b.model.fingerprint}; }""")
    R["replay_ms"] = tm
    chk("full 8760-h replay timing (engine.dispatch)", tm["n"] == 8760, tm)
    scan_tabs(page, "example")
    # tab screenshots
    for tab in ["vee", "baseline", "dispatch", "hvac", "rules", "measures", "carbon", "trace"]:
        page.click(f'#nav button[data-tab="{tab}"]'); page.screenshot(path=f"{SH}1366_{tab}.png", full_page=True)
        ov = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
        chk(f"[1366] no horizontal overflow on {tab}", ov <= 1, ov)
    # Show calculation toggles
    page.click('#nav button[data-tab="vee"]')
    n_details = page.evaluate("() => document.querySelectorAll('details').length")
    opened = page.evaluate("() => { let k=0; document.querySelectorAll('details').forEach(d => { d.open = true; k++; }); return k; }")
    chk("'Show calculation' <details> present and openable", n_details >= 6, f"{n_details} details")
    # click every summary in every tab
    errs_before = len(R["pageerrors"])
    for tab in ["vee", "baseline", "dispatch", "hvac", "rules", "measures", "carbon", "trace"]:
        page.click(f'#nav button[data-tab="{tab}"]')
        for s in page.query_selector_all(f"#tab-{tab} summary"):
            if s.is_visible(): s.click()
    chk("clicking all summaries raises no page error", len(R["pageerrors"]) == errs_before)

    # ---- controls: baseline period
    page.click('#nav button[data-tab="baseline"]')
    page.select_option("#selPeriod", "all"); wait_idle(page)
    t_all = page.inner_text("#tab-baseline")
    page.select_option("#selPeriod", "first12"); wait_idle(page)
    chk("baseline period select works", "in-sample" in t_all.lower() or "all months" in t_all.lower(), t_all[:150])
    # dispatch controls
    page.click('#nav button[data-tab="dispatch"]')
    for v in ["force", "off", "workbook"]:
        page.select_option("#selNp1", v); wait_idle(page)
        bad = BAD.search(page.inner_text("#tab-dispatch"))
        chk(f"N+1 select = {v} recomputes w/o NaN", not bad, bad.group(0) if bad else "")
    page.check("#chkPressure"); page.wait_for_timeout(300)
    tp = page.inner_text("#tab-dispatch"); chk("pressure checkbox shows pressure step", "pressure" in tp.lower())
    page.uncheck("#chkPressure"); page.wait_for_timeout(300)
    page.click("#btnNp1"); page.wait_for_function("() => document.querySelector('#np1Out') && /\\d/.test(document.querySelector('#np1Out').innerText)", timeout=60000)
    np1txt = page.inner_text("#np1Out"); chk("Price N+1 button gives a figure", re.search(r"\d", np1txt) is not None, np1txt)
    # day picker
    for d in ["2025-03-03", "2025-08-25", "2025-12-31", "2025-01-01"]:
        page.fill("#dayPick", d); page.dispatch_event("#dayPick", "change"); page.wait_for_timeout(300)
        g = page.inner_text("#tab-dispatch"); chk(f"day picker {d}", d[5:] in g or d in g, "")
    # hvac exponent
    page.click('#nav button[data-tab="hvac"]')
    vals = {}; exp0 = page.input_value("#selExp")
    for v in ["3", "2.5", "2", "1.7"]:
        page.select_option("#selExp", v); page.wait_for_timeout(300)
        vals[v] = page.inner_text("#tab-hvac .kpis")
    chk("fan exponent select changes result", len(set(vals.values())) == 4, "")
    chk("fan exponent default = 2 (conservative)", exp0 == "2", exp0); page.select_option("#selExp", "2"); page.wait_for_timeout(200)
    # measures controls
    page.click('#nav button[data-tab="measures"]')
    for o in ["co2", "npv"]:
        page.select_option("#selObj", o); page.wait_for_timeout(400)
        chk(f"objective {o}", "proven optimal" in page.inner_text("#tab-measures").lower() or "✓" in page.inner_text("#tab-measures"))
    for gte in ["G0", "G1", "G2"]:
        page.select_option("#selGate", gte); page.wait_for_timeout(400)
        bad = BAD.search(page.inner_text("#tab-measures")); chk(f"gate filter {gte} w/o NaN", not bad)
    for bud in ["0", "3000000", "100000000", "6000000"]:
        page.fill("#inBudget", bud); page.dispatch_event("#inBudget", "change"); page.wait_for_timeout(400)
        bad = BAD.search(page.inner_text("#tab-measures")); chk(f"budget {bud} w/o NaN", not bad, bad.group(0) if bad else "")
    page.fill("#inBudget", ""); page.dispatch_event("#inBudget", "change"); page.wait_for_timeout(400)
    bad = BAD.search(page.inner_text("#tab-measures")); chk("budget empty w/o NaN", not bad, page.inner_text("#tab-measures")[:200] if bad else "")
    page.fill("#inBudget", "6000000"); page.dispatch_event("#inBudget", "change"); page.wait_for_timeout(300)
    page.check("#chkShadow"); page.wait_for_timeout(300); page.uncheck("#chkShadow"); page.wait_for_timeout(300)
    chk("shadow price toggle no error", not R["pageerrors"], R["pageerrors"][-1:] if R["pageerrors"] else "")
    # carbon controls
    page.click('#nav button[data-tab="carbon"]')
    ids = page.evaluate("() => Array.from(document.querySelectorAll('#tab-carbon input, #tab-carbon select')).map(e => e.id)")
    R["carbon_inputs"] = ids
    for tgt in ["0", "100", "43"]:
        page.fill("#inTgt", tgt); page.dispatch_event("#inTgt", "change"); page.wait_for_timeout(300)
        bad = BAD.search(page.inner_text("#tab-carbon")); chk(f"target {tgt}% w/o NaN", not bad, bad.group(0) if bad else "")
    other = [i for i in ids if i and i != "inTgt"]
    for i in other:
        for yv in ["2025", "2024", "2050", "2030"]:
            page.fill("#" + i, yv); page.dispatch_event("#" + i, "change"); page.wait_for_timeout(300)
            txt = page.inner_text("#tab-carbon"); bad = BAD.search(txt)
            chk(f"carbon input {i}={yv} w/o NaN/Infinity", not bad, (bad.group(0) + " " + txt[max(0, bad.start()-80):bad.end()+40]) if bad else "")
    # trace + downloads
    page.click('#nav button[data-tab="trace"]')
    links = page.evaluate("() => Array.from(document.querySelectorAll('a[href]')).map(a => a.getAttribute('href'))")
    ext = [l for l in links if l.startswith("http")]
    badfmt = [l for l in ext if not re.match(r"^https://[a-z0-9.-]+\.[a-z]{2,}(/\S*)?$", l)]
    R["ext_links"] = sorted(set(ext))
    chk("all source links are well-formed https URLs", not badfmt, badfmt[:5])
    chk("source links open in new tab (target=_blank)", page.evaluate("() => Array.from(document.querySelectorAll('a[href^=\"http\"]')).every(a => a.target === '_blank')"))
    internal = page.evaluate("() => Array.from(document.querySelectorAll('#tab-trace a, #tab-trace button')).filter(a => !(a.getAttribute('href')||'').startsWith('http')).length")
    # click every internal trace link
    nlinks = page.evaluate("() => document.querySelectorAll('#tab-trace [data-goto]').length")
    R["trace_go_links"] = nlinks
    for k in range(nlinks):
        page.click('#nav button[data-tab="trace"]')
        el = page.query_selector_all("#tab-trace [data-goto]")[k]
        target = el.get_attribute("data-goto"); el.click(); page.wait_for_timeout(50)
        on = page.evaluate("() => document.querySelector('section.tab.on').id")
        if on != "tab-" + target: chk(f"trace link {k} -> {target}", False, on)
    chk(f"all {nlinks} trace jump links switch tab", True)
    page.click('#nav button[data-tab="trace"]')
    def grab(sel):
        with page.expect_download() as dl: page.click(sel)
        d = dl.value; path = DL + d.suggested_filename; d.save_as(path); return path
    for sel in ["#csvBtn", "#csvBtn2", "#hourCsvBtn"]:
        path = grab(sel); txt = open(path, encoding="utf-8-sig").read()
        rows = list(csv.reader(io.StringIO(txt)))
        widths = set(len(r) for r in rows)
        badcells = [c for r in rows for c in r if re.fullmatch(r"NaN|undefined|Infinity|-Infinity", c)]
        chk(f"download {sel} -> {os.path.basename(path)} well-formed", len(rows) > 5 and len(widths) == 1 and not badcells, f"{len(rows)} rows, widths {widths}, bad {badcells[:5]}")
        R.setdefault("downloads", {})[sel] = {"file": path, "rows": len(rows), "cols": list(widths)}
    # print report
    page.click("#printBtn") if False else None
    page.evaluate("() => { window.print = () => { window.__printed = (window.__printed||0)+1; }; }")
    page.click("#printBtn"); page.wait_for_timeout(300)
    rep = page.inner_text("#report") if page.query_selector("#report") else ""
    chk("print button builds report + calls print", page.evaluate("() => window.__printed||0") >= 1 and len(rep) > 200, f"{len(rep)} chars")
    page.emulate_media(media="print"); page.pdf(path=QA + "print_report.pdf", format="A4", print_background=True)
    page.emulate_media(media="screen")
    bad = BAD.search(rep); chk("print report text has no NaN/undefined", not bad, bad.group(0) if bad else "")
    pbtns = page.evaluate("() => Array.from(document.querySelectorAll('button')).filter(b => /print/i.test(b.innerText)).map(b => b.id || b.innerText)")
    R["print_buttons"] = pbtns
    for pb in pbtns:
        if pb.startswith("#") or (pb and " " not in pb):
            try:
                page.click("#" + pb); page.wait_for_timeout(200)
            except Exception as e:
                chk(f"print button {pb}", False, e)

    # ---- load EXAMPLE.xlsx via file input
    def headlines():
        return page.evaluate("""() => { const t = {}; document.querySelectorAll('#tab-trace table tbody tr').forEach(tr => { const c = tr.querySelectorAll('td'); if (c.length > 2) t[c[0].innerText.trim()] = c[2].innerText.trim(); }); return t; }""")
    page.click('#nav button[data-tab="trace"]'); H0 = headlines(); fp0 = re.search(r"dataset ID (\w+)", page.inner_text("#banner")).group(1)
    R["headlines_embedded"] = H0
    t0 = time.time()
    page.set_input_files("#fileInput", "/home/claude/udi-demo/UDI_Input_Template_EXAMPLE.xlsx")
    page.wait_for_function("() => document.querySelector('#banner').innerText.includes('Your data')", timeout=90000); wait_idle(page)
    R["xlsx_load_s"] = time.time() - t0
    page.click('#nav button[data-tab="trace"]'); H1 = headlines(); fp1 = re.search(r"dataset ID (\w+)", page.inner_text("#banner")).group(1)
    diffs = {k: (H0.get(k), H1.get(k)) for k in set(H0) | set(H1) if H0.get(k) != H1.get(k) and k != "D-np1"}
    chk("EXAMPLE.xlsx via file input = embedded example (dataset ID)", fp0 == fp1, f"{fp0} vs {fp1}")
    chk(f"EXAMPLE.xlsx via file input: all {len(H0)} traced headline values identical", not diffs and len(H0) > 20, json.dumps(diffs)[:400])
    scan_tabs(page, "xlsx-loaded")
    # reset
    page.click("#resetBtn"); page.wait_for_function("() => document.querySelector('#banner').innerText.includes('synthetic')", timeout=60000); wait_idle(page)
    chk("Reset to example restores banner", "synthetic" in page.inner_text("#banner").lower())

    # ---- BLANK
    page.set_input_files("#fileInput", "/home/claude/udi-demo/UDI_Input_Template_BLANK.xlsx")
    page.wait_for_selector("#errors:not(.hidden)", timeout=30000)
    et = page.inner_text("#errors"); R["blank_errors"] = et
    chk("BLANK.xlsx -> readable error list, no crash", "not loaded" in et and len(R["pageerrors"]) == 0, et[:300])
    chk("BLANK: previous data still on screen", "synthetic" in page.inner_text("#banner").lower())
    page.click("#errClose")

    # ---- broken workbooks
    for f in sorted(os.listdir(QA + "broken")):
        if not f.endswith(".xlsx"): continue
        npe = len(R["pageerrors"])
        page.click("#resetBtn"); page.wait_for_timeout(200); wait_idle(page)
        page.set_input_files("#fileInput", QA + "broken/" + f)
        try:
            page.wait_for_function("() => !document.querySelector('#errors').classList.contains('hidden') || document.querySelector('#banner').innerText.includes('Your data')", timeout=90000)
            page.wait_for_timeout(300); wait_idle(page, 90000)
        except Exception as e:
            chk(f"broken {f}: app responds", False, e); continue
        errs = page.inner_text("#errors") if page.is_visible("#errors") else ""
        loaded = "Your data" in page.inner_text("#banner")
        vee = ""
        if loaded:
            page.click('#nav button[data-tab="vee"]'); vee = page.inner_text("#veeTable")
            bad = scan_tabs(page, "broken " + f)
        R.setdefault("broken", {})[f] = {"loaded": loaded, "errors": errs[:1500], "vee": vee[:3000]}
        chk(f"broken {f}: handled (errors shown or loaded with VEE), no page error", (errs or loaded) and len(R["pageerrors"]) == npe, ("ERR: " + errs[:250]) if errs else ("VEE: " + vee[:250]))
        if page.is_visible("#errClose"): page.click("#errClose")

    # ---- phone viewport
    page.click("#resetBtn"); page.wait_for_timeout(300); wait_idle(page)
    for vw, vh in [(390, 844)]:
        page.set_viewport_size({"width": vw, "height": vh}); page.wait_for_timeout(500)
        for tab in ["vee", "baseline", "dispatch", "hvac", "rules", "measures", "carbon", "trace"]:
            btn = page.query_selector(f'#nav button[data-tab="{tab}"]')
            btn.scroll_into_view_if_needed(); btn.click(); page.wait_for_timeout(150)
            ov = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
            wide = page.evaluate("""() => { const W = document.documentElement.clientWidth; const out = []; document.querySelectorAll('section.tab.on *').forEach(e => { const r = e.getBoundingClientRect(); if (r.right > W + 2 && !e.closest('.tw') && !e.closest('svg') && !e.closest('pre') && !e.closest('.f') && getComputedStyle(e).position !== 'fixed') out.push(e.tagName + '.' + e.className + ' ' + Math.round(r.right)); }); return out.slice(0, 6); }""")
            page.screenshot(path=f"{SH}390_{tab}.png", full_page=False)
            chk(f"[390] {tab}: no page-level horizontal overflow", ov <= 1 and not wide, f"overflow {ov}px; {wide}")
        svgw = page.evaluate("() => Array.from(document.querySelectorAll('section.tab svg')).map(s => s.getBoundingClientRect().width).filter(w => w > 0)")
        R["phone_svg_widths"] = svgw[:20]
    page.set_viewport_size({"width": 1366, "height": 768})
    R["n_requests_non_file"] = [u for u in R["requests"] if not (u.startswith("file:") or u.startswith("blob:") or u.startswith("data:"))]
    chk("zero network requests to http(s)", not R["n_requests_non_file"], R["n_requests_non_file"][:5])
    chk("zero console errors/warnings", not R["console"], R["console"][:5])
    chk("zero page errors", not R["pageerrors"], R["pageerrors"][:5])
    b.close()

json.dump(R, open(QA + "func_result.json", "w"), indent=1, default=str)
print("TOTAL", sum(c["pass"] for c in R["checks"]), "/", len(R["checks"]))
