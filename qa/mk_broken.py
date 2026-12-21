import openpyxl, os, shutil
SRC="/home/claude/udi-demo/UDI_Input_Template_EXAMPLE.xlsx"; O="/home/claude/udi-qa/broken/"; os.makedirs(O,exist_ok=True)
def load(): return openpyxl.load_workbook(SRC)
def col(ws,name):
    for c in ws[1]:
        if c.value==name: return c.column
# 1 missing column
wb=load(); ws=wb["04_Hourly"]; ws.cell(1,col(ws,"air_demand_m3min")).value="air_flow"; wb.save(O+"b1_missing_column.xlsx")
# 2 text in numeric
wb=load(); ws=wb["04_Hourly"]; ws.cell(102,col(ws,"cooling_load_kWth")).value="n/a"; ws2=wb["03_Monthly"]; ws2.cell(5,2).value="approx 900k"; wb.save(O+"b2_text_in_numeric.xlsx")
# 3 duplicated timestamp
wb=load(); ws=wb["04_Hourly"]; ws.cell(201,1).value=ws.cell(200,1).value; wb.save(O+"b3_duplicate_timestamp.xlsx")
# 4 negative value
wb=load(); ws=wb["04_Hourly"]; ws.cell(3000,col(ws,"cooling_load_kWth")).value=-50; ws.cell(3001,col(ws,"air_demand_m3min")).value=-3; wb.save(O+"b4_negative.xlsx")
# 5 10-hour blank gap
wb=load(); ws=wb["04_Hourly"]; c=col(ws,"compressor_kWe_actual")
for r in range(4000,4010): ws.cell(r,c).value=None
wb.save(O+"b5_blank_gap_10h.xlsx")
# 6 10 missing hours (rows removed)
wb=load(); ws=wb["04_Hourly"]; ws.delete_rows(5000,10); wb.save(O+"b6_missing_10_rows.xlsx")
# 7 combined (dup + neg + blank gap + removed rows + unknown id)
wb=load(); ws=wb["04_Hourly"]; ws.cell(201,1).value=ws.cell(200,1).value; ws.cell(3000,col(ws,"cooling_load_kWth")).value=-50
for r in range(4000,4010): ws.cell(r,col(ws,"compressor_kWe_actual")).value=None
ws.delete_rows(5000,10); wb.save(O+"b7_combined.xlsx")
# 8 unknown equipment id in on-column + chiller with non-numeric COP
wb=load(); ws=wb["04_Hourly"]; ws.cell(10,col(ws,"chillers_on_actual")).value="CH1+CH9"; wb["05_Chillers"].cell(3,3).value="five"; wb.save(O+"b8_bad_ids.xlsx")
# 9 not an xlsx
open(O+"b9_not_xlsx.xlsx","w").write("hello, this is a csv,1,2,3\n")
# 10 short file: only 2 weeks hourly
wb=load(); ws=wb["04_Hourly"]; ws.delete_rows(3+24*14, ws.max_row); wb.save(O+"b10_two_weeks.xlsx")
# 11 all-blank cooling column (sensor not available)
wb=load(); ws=wb["04_Hourly"]; c=col(ws,"cooling_load_kWth")
for r in range(3, ws.max_row+1): ws.cell(r,c).value=None
wb.save(O+"b11_blank_cooling_column.xlsx")
print(os.listdir(O))
def setcol(fname, colname, fn):
    wb=load(); ws=wb["04_Hourly"]; c=col(ws,colname)
    for r in range(3, ws.max_row+1):
        if ws.cell(r,1).value is not None: ws.cell(r,c).value=fn(r)
    wb.save(O+fname)
setcol("b12_prod_all_1.xlsx","production_flag",lambda r:1)
setcol("b13_prod_all_0.xlsx","production_flag",lambda r:0)
setcol("b14_cooling_all_zero.xlsx","cooling_load_kWth",lambda r:0)
setcol("b15_boiler_gas_all_zero.xlsx","boiler_gas_kWh_actual",lambda r:0)
print("extra done")
