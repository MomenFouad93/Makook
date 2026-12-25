"""Build compass/index.html (one offline file). Run: python compass/src/build.py
Reuses the original engine and .xlsx reader unchanged; reads, never writes, files outside compass/."""
import base64, io, os, re, zipfile
S = os.path.dirname(os.path.abspath(__file__)); C = os.path.dirname(S); R = os.path.dirname(C)
rd = lambda *p: open(os.path.join(*p), encoding='utf-8').read()
eng = rd(R, 'engine', 'src', 'engine.js').replace('if (typeof module !== "undefined") module.exports = UDI;\n', '')
ui = rd(R, 'engine', 'src', 'ui_template.html')
xl = ui[ui.index('async function readXlsx(buf)'):ui.index('/* ================================================================ run pipeline')]
ex = re.search(r'<script id="udi-example" type="application/json">(.*?)</script>', rd(R, 'app', 'UDI_Demo.html'), re.S).group(1)
def template():
    """The blank template without the vendor name in one source note (the original file is not changed)."""
    src = zipfile.ZipFile(os.path.join(R, 'templates', 'UDI_Input_Template_BLANK.xlsx')); out = io.BytesIO()
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for i in src.infolist():
            z.writestr(i, src.read(i).replace(b'Sphera / group EHS', b'Group EHS'), zipfile.ZIP_DEFLATED)
    return out.getvalue()
bl = base64.b64encode(template()).decode()
h = rd(S, 'app.html')
for k, v in {'__EXAMPLE__': ex, '__BLANK__': bl, '/*__ENGINE__*/': eng, '/*__PLANNER__*/': rd(S, 'planner.js'), '/*__XLSX__*/': xl}.items():
    assert h.count(k) == 1, k
    h = h.replace(k, v)
open(os.path.join(C, 'index.html'), 'w', encoding='utf-8').write(h)
print('compass/index.html %.2f MB' % (len(h.encode()) / 1e6))
