import sys, os, re, json
from playwright.sync_api import sync_playwright
BAD = re.compile(r"\bNaN\b|Infinity|undefined|\[object Object\]")
files = sys.argv[1:] or sorted(f for f in os.listdir("broken") if f.endswith(".xlsx"))
res = {}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True, args=["--no-sandbox","--disable-background-networking"])
    page = b.new_page(viewport={"width":1366,"height":768}); errs=[]; page.on("pageerror", lambda e: errs.append(str(e)))
    page.goto("file:///home/claude/udi-demo/UDI_Demo.html"); page.wait_for_function("() => window.__UDI_READY === true", timeout=60000)
    for f in files:
        page.click("#resetBtn"); page.wait_for_function("() => document.querySelector('#progress').classList.contains('hidden') && document.querySelector('#banner').innerText.includes('synthetic')", timeout=60000)
        page.set_input_files("#fileInput", "broken/" + f)
        page.wait_for_function("() => !document.querySelector('#errors').classList.contains('hidden') || (document.querySelector('#banner').innerText.includes('Your data') && document.querySelector('#progress').classList.contains('hidden'))", timeout=120000)
        loaded = "Your data" in page.inner_text("#banner"); bad = {}
        if loaded:
            for tab in ["vee","baseline","dispatch","hvac","rules","measures","carbon","trace"]:
                page.click(f'#nav button[data-tab="{tab}"]'); t = page.inner_text(f"#tab-{tab}")
                h = [t[max(0,m.start()-70):m.end()+20].replace("\n"," ") for m in BAD.finditer(t)]
                if h: bad[tab] = h[:4]
        res[f] = {"loaded": loaded, "bad": bad, "errors": page.inner_text("#errors")[:400] if not loaded else "", "banner": page.inner_text("#banner")[:300], "pageerrors": list(errs)}
        print(f, "LOADED" if loaded else "REJECTED", json.dumps(bad)[:700] if bad else "clean", ("| " + res[f]["errors"][:200].replace("\n"," ")) if not loaded else "", errs[-1:] if errs else "")
    b.close()
json.dump(res, open("broken_result.json","w"), indent=1)
