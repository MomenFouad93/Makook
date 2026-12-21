"""Build index.html: one self-contained offline hub holding every document, the demo app and both templates.

Run:  python tools/build_hub.py
Needs: openpyxl (reads the template headers). marked.js is vendored in tools/vendor/.
"""
import base64, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO_URL = 'https://github.com/MomenFouad93/Makook'
DECK_URL = 'https://claude.ai/artifact/U57TJTqcKHYLScSvMerSwz'

DOCS = [
    ('start', 'ابدأ من هنا', 'الأساسيات', 'docs/00-start-here.md'),
    ('study', 'الدراسة الرئيسية: مكوك للمرافق', 'الأساسيات', 'docs/01-study.md'),
    ('costs', 'التشغيل والتكلفة والبنش مارك', 'الأساسيات', 'docs/02-deployment-costs.md'),
    ('build', 'Build notes: المحرك والمعادلات', 'الديمو', 'docs/03-build-notes.md'),
    ('qa', 'QA report: الاختبار المستقل', 'الديمو', 'docs/04-qa-report.md'),
    ('r-makook', 'Makkook AI (مكوك)', 'ملاحظات البحث', 'docs/research/makook_company.md'),
    ('r-mckinsey', 'McKinsey method', 'ملاحظات البحث', 'docs/research/mckinsey_method.md'),
    ('r-algo', 'Algorithms & calculation engine', 'ملاحظات البحث', 'docs/research/algorithms_engine.md'),
    ('r-standards', 'Standards & net zero', 'ملاحظات البحث', 'docs/research/standards_netzero.md'),
    ('r-market', 'Market benchmark', 'ملاحظات البحث', 'docs/research/market_benchmark.md'),
    ('r-data', 'Data integration (BMS/EMS)', 'ملاحظات البحث', 'docs/research/data_integration.md'),
    ('r-pharma', 'Pharma utility best practices', 'ملاحظات البحث', 'docs/research/pharma_best_practices.md'),
    ('r-deploy', 'Deployment, hardware & costs', 'ملاحظات البحث', 'docs/research/deployment_hardware_costs.md'),
    ('r-business', 'Business build costs', 'ملاحظات البحث', 'docs/research/business_build_costs.md'),
]


def rd(p, mode='r'):
    with open(os.path.join(ROOT, p), mode, **({} if 'b' in mode else {'encoding': 'utf-8'})) as f:
        return f.read()


def is_arabic(text):
    ar = len(re.findall(r'[\u0600-\u06FF]', text))
    la = len(re.findall(r'[A-Za-z]', text))
    return ar > la * 0.5


docs = []
for did, title, group, path in DOCS:
    md = rd(path)
    docs.append({'id': did, 'title': title, 'group': group, 'path': path,
                 'dir': 'rtl' if is_arabic(md) else 'ltr', 'md': md})

# template sheet structure (headers + units) from the blank workbook
from openpyxl import load_workbook
wb = load_workbook(os.path.join(ROOT, 'templates', 'UDI_Input_Template_BLANK.xlsx'), read_only=True)
sheets = []
for ws in wb.worksheets:
    rows = list(ws.iter_rows(min_row=1, max_row=2, values_only=True))
    if ws.title.startswith('00') or not rows:
        sheets.append({'name': ws.title, 'cols': []})
        continue
    hdr = []
    for c in rows[0]:  # the engine reads columns up to the first empty header; the side note after the gap is not a column
        if c is None or str(c).strip() == '':
            break
        hdr.append(c)
    units = list(rows[1]) if len(rows) > 1 else []
    sheets.append({'name': ws.title, 'cols': [[str(h), '' if i >= len(units) or units[i] is None else str(units[i])] for i, h in enumerate(hdr)]})

b64 = lambda p: base64.b64encode(rd(p, 'rb')).decode('ascii')
payload = {'docs': docs, 'sheets': sheets, 'repo': REPO_URL, 'deck': DECK_URL}
pj = json.dumps(payload, ensure_ascii=False).replace('</', '<\\/')
marked = rd('tools/vendor/marked.umd.js')
assert '</script' not in marked

tpl = rd('tools/hub_template.html')
out = (tpl.replace('/*__MARKED__*/', marked)
          .replace('__PAYLOAD__', pj)
          .replace('__APP_B64__', b64('app/UDI_Demo.html'))
          .replace('__XLSX_EX_B64__', b64('templates/UDI_Input_Template_EXAMPLE.xlsx'))
          .replace('__XLSX_BL_B64__', b64('templates/UDI_Input_Template_BLANK.xlsx')))
with open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8') as f:
    f.write(out)
print('index.html: %.2f MB, %d docs, %d sheets' % (len(out.encode()) / 1e6, len(docs), len(sheets)))
