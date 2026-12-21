import json, time, sys, os
from playwright.sync_api import sync_playwright
HTML = "file:///home/claude/udi-demo/UDI_Demo.html"
EX = "/home/claude/udi-demo/UDI_Input_Template_EXAMPLE.xlsx"
BL = "/home/claude/udi-demo/UDI_Input_Template_BLANK.xlsx"
SH = "/home/claude/udi-tests/shots/"
results = {}
HEAD_JS = """() => { const S = window.__UDI_STATE; const sc = 8760 / S.D.n; return {
 fp: S.M.fingerprint, src: S.sourceName, gapC: S.D.total.gapC*sc, gapCO2: S.D.total.gapCO2*sc,
 ch: S.D.systems.ch.tot.gapC, cp: S.D.systems.cp.tot.gapC, bl: S.D.systems.bl.tot.gapC,
 calib: ['ch','cp','bl'].map(k=>S.D.systems[k].calib.cvrmse),
 R2: S.B.elec.R2, beta: S.B.elec.beta, gasR2: S.B.gas.R2, port: S.port.ids, npv: S.port.npv,
 setKWh: S.HV.tot.setKWh, s12: S.CB.rows.map(r=>r.total), rules: S.RU.list.length, elapsed: S.elapsed } }"""
def main():
    errs = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True, args=["--allow-file-access-from-files"])
        ctx = b.new_context(viewport={"width": 1400, "height": 950}, accept_downloads=True)
        pg = ctx.new_page()
        pg.on("console", lambda m: errs.append(("console." + m.type, m.text)) if m.type in ("error", "warning") else None)
        pg.on("pageerror", lambda e: errs.append(("pageerror", str(e))))
        t0 = time.time(); pg.goto(HTML); pg.wait_for_function("window.__UDI_READY === true", timeout=90000)
        results["load_s"] = round(time.time() - t0, 2)
        emb = pg.evaluate(HEAD_JS); results["embedded"] = emb
        assert "Worked example" in pg.inner_text("#banner")
        # every tab
        tabs = pg.eval_on_selector_all("#nav button", "els => els.map(e => e.dataset.tab)")
        for t in tabs:
            pg.click(f"#nav button[data-tab={t}]"); pg.wait_for_timeout(150)
            assert pg.is_visible(f"#tab-{t}"), t
            txt = pg.inner_text(f"#tab-{t}"); assert "What this computes" in txt or t == "trace", t
            pg.screenshot(path=SH + f"{t}.png", full_page=True)
            # open every Show calculation
            n = pg.eval_on_selector_all(f"#tab-{t} details.calc", "els => { els.forEach(e => e.open = true); return els.length }")
            results.setdefault("calc_blocks", {})[t] = n
        # dispatch controls
        pg.click("#nav button[data-tab=dispatch]")
        pg.fill("#dayPick", "2025-01-15"); pg.dispatch_event("#dayPick", "change"); pg.wait_for_timeout(200)
        assert "2025-01-15" in pg.inner_text("#ganttBox")
        pg.click("#btnNp1"); pg.wait_for_function("document.querySelector('#np1Out').innerText.includes('N+1 online reserve costs')", timeout=60000)
        results["np1_text"] = pg.inner_text("#np1Out")
        pg.click("#chkPressure"); pg.wait_for_timeout(200); pg.click("#chkPressure"); pg.wait_for_timeout(200)
        pg.select_option("#selNp1", "force"); pg.wait_for_function("!window.__UDI_STATE.busy && window.__UDI_STATE.D.systems.ch.sys.np1 === true", timeout=60000)
        results["np1_forced_gap"] = pg.evaluate("() => window.__UDI_STATE.D.total.gapC")
        pg.select_option("#selNp1", "workbook"); pg.wait_for_function("!window.__UDI_STATE.busy && window.__UDI_STATE.D.systems.ch.sys.np1 === false", timeout=60000)
        # hvac
        pg.click("#nav button[data-tab=hvac]")
        for v in ["3", "1.7", "2"]:
            pg.select_option("#selExp", v); pg.wait_for_timeout(100)
        # baseline
        pg.click("#nav button[data-tab=baseline]"); pg.select_option("#selPeriod", "all"); pg.wait_for_timeout(100); pg.select_option("#selPeriod", "first12")
        # measures
        pg.click("#nav button[data-tab=measures]")
        pg.select_option("#selObj", "co2"); pg.wait_for_timeout(100); results["pareto"] = pg.evaluate("() => window.__UDI_STATE.port.ids")
        pg.select_option("#selObj", "npv"); pg.select_option("#selGate", "G1"); pg.wait_for_timeout(100); results["g1_only"] = pg.evaluate("() => window.__UDI_STATE.port.ids")
        pg.select_option("#selGate", "G2"); pg.click("#chkShadow"); pg.wait_for_timeout(100); results["shadow"] = pg.evaluate("() => window.__UDI_STATE.port.ids"); pg.click("#chkShadow")
        pg.fill("#inBudget", "3000000"); pg.dispatch_event("#inBudget", "change"); pg.wait_for_timeout(100); results["budget3M"] = pg.evaluate("() => window.__UDI_STATE.port.ids")
        pg.fill("#inBudget", "6000000"); pg.dispatch_event("#inBudget", "change"); pg.wait_for_timeout(100)
        proof = pg.inner_text("#tab-measures .kpis"); results["proof_ok"] = "proven optimal" in proof
        # carbon
        pg.click("#nav button[data-tab=carbon]"); pg.fill("#inTgt", "50"); pg.dispatch_event("#inTgt", "change"); pg.wait_for_timeout(100)
        results["tgt50"] = pg.evaluate("() => window.__UDI_STATE.CB.target")
        pg.fill("#inTgt", "43"); pg.dispatch_event("#inTgt", "change"); pg.fill("#inTgtY", "2030"); pg.dispatch_event("#inTgtY", "change")
        # trace: links + exports + print
        pg.click("#nav button[data-tab=trace]")
        with pg.expect_download() as d1: pg.click("#csvBtn2")
        d1.value.save_as("/home/claude/udi-tests/dl/trace.csv")
        with pg.expect_download() as d2: pg.click("#hourCsvBtn")
        d2.value.save_as("/home/claude/udi-tests/dl/hourly.csv")
        with pg.expect_download() as d3: pg.click("#csvBtn")
        pg.evaluate("() => { window.__printed = 0; window.print = () => { window.__printed++; }; }")
        pg.click("#printBtn"); pg.click("#printBtn2")
        results["printed"] = pg.evaluate("() => window.__printed")
        results["report_len"] = len(pg.inner_text("#report"))
        pg.emulate_media(media="print"); pg.screenshot(path=SH + "print.png", full_page=True); pg.emulate_media(media="screen")
        pg.pdf(path=SH + "report.pdf", format="A4")
        links = pg.eval_on_selector_all("#tab-trace [data-goto]", "els => els.length"); results["trace_rows"] = links
        pg.click("#tab-trace [data-goto='dispatch']"); assert pg.is_visible("#tab-dispatch")
        # load EXAMPLE xlsx
        t1 = time.time(); pg.set_input_files("#fileInput", EX)
        pg.wait_for_function("window.__UDI_STATE.sourceName.endsWith('.xlsx') && !window.__UDI_STATE.busy", timeout=120000)
        results["xlsx_load_s"] = round(time.time() - t1, 2)
        xl = pg.evaluate(HEAD_JS); results["xlsx"] = xl
        results["banner_user"] = pg.inner_text("#banner")
        # load BLANK
        pg.set_input_files("#fileInput", BL); pg.wait_for_selector("#errors:not(.hidden)", timeout=60000)
        results["blank_errors"] = pg.inner_text("#errors")[:1500]
        results["after_blank_src"] = pg.evaluate("() => window.__UDI_STATE.sourceName")
        pg.screenshot(path=SH + "blank_errors.png")
        pg.click("#errClose")
        pg.click("#resetBtn"); pg.wait_for_function("window.__UDI_STATE.isExample && !window.__UDI_STATE.busy", timeout=60000)
        results["after_reset_fp"] = pg.evaluate("() => window.__UDI_STATE.M.fingerprint")
        # phone viewport
        ph = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        ph.on("pageerror", lambda e: errs.append(("pageerror-phone", str(e))))
        ph.goto(HTML); ph.wait_for_function("window.__UDI_READY === true", timeout=90000)
        ph.screenshot(path=SH + "phone_vee.png"); ph.click("#nav button[data-tab=dispatch]"); ph.screenshot(path=SH + "phone_dispatch.png", full_page=False)
        b.close()
    results["errors"] = errs
    same = {k: (emb[k] == xl[k]) for k in emb if k not in ("src", "elapsed")}
    results["same_as_embedded"] = same
    print(json.dumps(results, indent=1, default=str))
main()
