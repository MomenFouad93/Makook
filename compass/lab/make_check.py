"""Hand_Check.xlsx: one chiller hour solved with live Excel formulas (Lagrange equal-marginal-cost split), to compare with the app."""
import os, itertools
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import FormulaRule
from openpyxl.worksheet.datavalidation import DataValidation
import sys; sys.dont_write_bytecode = True
import make_lab as L
H = os.path.dirname(os.path.abspath(__file__)); wb = Workbook(); w = wb.active; w.title = 'Hand check'; w.sheet_view.rightToLeft = True
F = lambda **k: Font(name='Calibri', size=k.pop('size', 12), **k); HD = PatternFill('solid', fgColor='10231D'); IN = PatternFill('solid', fgColor='FFF6D6'); OK = PatternFill('solid', fgColor='CDEBDB')
ln = Side(style='thin', color='D3DCD6'); BX = Border(bottom=ln)
def put(a, v, font=None, fill=None, fmt=None, al=None):
    c = w[a]; c.value = v; c.font = font or F(); c.border = BX
    if fill: c.fill = fill
    if fmt: c.number_format = fmt
    c.alignment = Alignment(horizontal=al or 'center', vertical='center', wrap_text=True)
def head(r, xs):
    for i, x in enumerate(xs): put('ABCDEFGHIJKLM'[i] + str(r), x, F(bold=True, color='FFFFFF', size=11), HD)
    w.row_dimensions[r].height = 34
w['A1'] = 'احسب ساعة واحدة بإيدك وقارنها بالسيستم'; w['A1'].font = F(bold=True, size=18)
w['A2'] = 'غيّر الخانات الصفرا بس. كل الباقي معادلات. بيانات الـ chillers هي نفس بيانات Test 1 و2 و4 في معمل البوصلة.'; w['A2'].font = F(color='566860')
w['A4'] = '1. ظروف الساعة'; w['A4'].font = F(bold=True, size=14)
for r, (n, v, u) in enumerate([('التبريد المطلوب', 1500, 'kWth'), ('الحرارة الرطبة (wet bulb)', 22, '°C'), ('سعر الكهرباء', L.E, 'EGP/kWh'), ('أقل حرارة مياه تبريد مسموحة', 23, '°C'), ('نقص السعة لكل درجة فوق المرجع', .01, '1/K')], 5):
    put(f'A{r}', n, al='right'); put(f'B{r}', v, F(bold=True), IN); put(f'C{r}', u)
w['A11'] = '2. منحنى كل chiller'; w['A11'].font = F(bold=True, size=14)
head(12, ['الوحدة', 'السعة kWth', 'COP', 'a', 'b', 'c', 'أقل حمل', 'تأثير الحرارة 1/K', 'ECWT المرجع', 'Approach K', 'ECWT الفعلي', 'السعة الفعلية', 'القدرة المرجعية kW'])
for i, c in enumerate(L.A['ch']):
    r = 13 + i
    for col, v in zip('ABCDEFGHIJ', (c[0], c[1], c[2], c[3], c[4], c[5], c[6], c[7], c[8], c[9])): put(f'{col}{r}', v, F(bold=col == 'A'), None if col == 'A' else IN)
    put(f'K{r}', f'=MAX($B$8,$B$6+J{r})', fmt='0.0'); put(f'L{r}', f'=B{r}*(1-$B$9*MAX(0,K{r}-I{r}))', fmt='#,##0'); put(f'M{r}', f'=L{r}/C{r}*(1+H{r}*(K{r}-I{r}))', fmt='0.0')
w['A17'] = '3. جرّب كل التركيبات'; w['A17'].font = F(bold=True, size=14)
head(18, ['التركيبة', 'CH1', 'CH2', 'CH3', 'السعة kWth', 'تكفي؟', 'λ', 'حمل CH1', 'حمل CH2', 'حمل CH3', 'القدرة kW', 'جنيه/ساعة', 'ملاحظة'])
S = [s for r in (1, 2, 3) for s in itertools.combinations(range(3), r)]
for i, s in enumerate(S):
    r = 19 + i; put(f'A{r}', ' + '.join('CH%d' % (u + 1) for u in s), F(bold=True))
    for u in range(3): put(f'{"BCD"[u]}{r}', 1 if u in s else 0)
    B = lambda u: f'($M${13+u}*$E${13+u}/$L${13+u})'; C = lambda u: f'($M${13+u}*$F${13+u}/$L${13+u}^2)'
    put(f'E{r}', f'=SUMPRODUCT(B{r}:D{r},TRANSPOSE($L$13:$L$15))' if 0 else f'=B{r}*$L$13+C{r}*$L$14+D{r}*$L$15', fmt='#,##0'); put(f'F{r}', f'=IF(E{r}>=$B$5,"نعم","لا")')
    put(f'G{r}', '=($B$5+' + '+'.join(f'{"BCD"[u]}{r}*{B(u)}/(2*{C(u)})' for u in range(3)) + ')/(' + '+'.join(f'{"BCD"[u]}{r}/(2*{C(u)})' for u in range(3)) + ')', fmt='0.0000')
    for u in range(3): put(f'{"HIJ"[u]}{r}', f'={"BCD"[u]}{r}*(G{r}-{B(u)})/(2*{C(u)})', fmt='#,##0')
    p = '+'.join(f'{"BCD"[u]}{r}*$M${13+u}*($D${13+u}+$E${13+u}*MAX($G${13+u},{"HIJ"[u]}{r}/$L${13+u})+$F${13+u}*MAX($G${13+u},{"HIJ"[u]}{r}/$L${13+u})^2)' for u in range(3))
    bad = 'OR(' + ','.join(f'AND({"BCD"[u]}{r}=1,OR({"HIJ"[u]}{r}>$L${13+u}+0.001,{"HIJ"[u]}{r}<$G${13+u}*$L${13+u}))' for u in range(3)) + ')'
    put(f'K{r}', f'=IF(F{r}="نعم",{p},"")', fmt='#,##0.0'); put(f'L{r}', f'=IF(F{r}="نعم",K{r}*$B$7,"")', F(bold=True), fmt='#,##0')
    put(f'M{r}', f'=IF(F{r}="لا","مش كفاية",IF({bad},"تقريبي: وحدة برا حدودها",""))', F(size=10, color='8F5B00'))
w.conditional_formatting.add('A19:M25', FormulaRule(formula=['AND($L19<>"",$L19=MIN($L$19:$L$25))'], fill=OK, font=Font(bold=True)))
w['A27'] = '4. النتيجة'; w['A27'].font = F(bold=True, size=14)
put('A28', 'أرخص تركيبة', al='right'); put('B28', '=IF(COUNT(L19:L25)=0,"الحمل أكبر من كل السعة",INDEX(A19:A25,MATCH(MIN(L19:L25),L19:L25,0)))', F(bold=True, size=14), OK); w.merge_cells('B28:D28')
put('A29', 'تكلفتها في الساعة', al='right'); put('B29', '=IF(COUNT(L19:L25)=0,"",MIN(L19:L25))', F(bold=True, size=14), OK, '#,##0" EGP"'); w.merge_cells('B29:D29')
put('A30', 'لو شغّلت التلاتة', al='right'); put('B30', '=IF(COUNT(L19:L25)=0,"",IF(L25="","",L25-MIN(L19:L25)))', F(bold=True), None, '"+"#,##0" EGP/h"'); w.merge_cells('B30:D30')
for r, t in enumerate(['القواعد اللي بيحسب بيها:', 'القدرة = القدرة المرجعية × (a + b·PLR + c·PLR²)، وPLR هو الحمل على السعة الفعلية.', 'التوزيع: كل الوحدات الشغالة لازم يبقى عندها نفس التكلفة الحدية λ (طريقة Lagrange). لو وحدة أرخص في الـ kW الجاي، تاخده هي.', 'السيستم بيوصل لنفس الحل بطريقة تانية: بيوزّع الحمل 1% ورا 1% على أرخص وحدة، لكل ساعة في السنة. بعدها بيربط الساعات بتكلفة البدء وأقل مدة تشغيل.', 'أرقام المنحنيات نموذجية لوحدات water-cooled، ومش من مصنع حقيقي.'], 32):
    w[f'A{r}'] = t; w[f'A{r}'].font = F(bold=r == 32, color=None if r == 32 else '33463D')
w.column_dimensions['A'].width = 32
for c in 'BCDEFGHIJKL': w.column_dimensions[c].width = 12.5
w.column_dimensions['M'].width = 24; w.freeze_panes = 'A4'; w.sheet_view.showGridLines = False
w.page_setup.orientation = 'landscape'; w.page_setup.fitToWidth = 1; w.page_setup.fitToHeight = 0; w.sheet_properties.pageSetUpPr.fitToPage = True
wb.save(os.path.join(H, 'Hand_Check.xlsx'))
