"""Build compass/index.html (one offline file). Run: python compass/src/build.py
Reuses the original engine and .xlsx reader unchanged; reads, never writes, files outside compass/."""
import base64, io, json, os, re, zipfile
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
# Example data: industrial medium-voltage users pay one rate (EgyptERA Apr 2026); the 2.64 peak rate in the original example is for commercial users only
j = json.loads(ex.replace('<\\/', '</')); t = j['sheets']['02_Tariff']['rows']
assert t[0][4] == 2.64; t[0][4] = 2.55; t[0][6] = t[1][6] = 'EgyptERA tariff effective April 2026, medium voltage, other users: 255 Pt/kWh'
for r in j['sheets']['01_Site']['rows']:
    if r[0] == 'tariff_version': r[1] = 'EgyptERA-2026-04 MV'
ex = json.dumps(j, separators=(',', ':'), ensure_ascii=False).replace('</', '<\\/')
# Test lab: workbooks + answer key, each tied to the fingerprint of its data
LAB = os.path.join(C, 'lab'); f64 = lambda n: base64.b64encode(open(os.path.join(LAB, n), 'rb').read()).decode()
key = json.loads(rd(LAB, 'answers.json')); tag = lambda i, n: '<script id="%s" type="text/plain">%s</script>' % (i, f64(n))
labf = '\n'.join([tag('lab%d' % k['no'], k['file']) for k in key] + [tag('labh', 'Hand_Check.xlsx')])
h = rd(S, 'app.html')
for k, v in {'__EXAMPLE__': ex, '__BLANK__': bl, '__LABKEY__': json.dumps(key), '__LABFILES__': labf, '/*__ENGINE__*/': eng, '/*__PLANNER__*/': rd(S, 'planner.js'), '/*__XLSX__*/': xl}.items():
    assert h.count(k) == 1, k
    h = h.replace(k, v)
open(os.path.join(C, 'index.html'), 'w', encoding='utf-8').write(h)
print('compass/index.html %.2f MB' % (len(h.encode()) / 1e6))
