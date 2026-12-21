#!/usr/bin/env python3
"""
generate_example.py  --  Utilities Decision Intelligence (UDI) demo
=====================================================================
Builds, from one deterministic random seed:

  * UDI_Input_Template_EXAMPLE.xlsx  - input workbook filled with a complete worked
                                       example (synthetic Cairo oral-solid-dose plant)
  * UDI_Input_Template_BLANK.xlsx    - same structure, headers, units, validation, notes; no data
  * the example data embedded as JSON inside UDI_Demo.html (between the
    <script id="udi-example" type="application/json"> ... </script> tags)

Run:   python3 generate_example.py            (writes next to this script)
       python3 generate_example.py --json x.json   (also dumps the JSON)

Requires only numpy + openpyxl. Everything is SYNTHETIC: it is a realistic-looking
data set for demonstrating the engine, not data from any real plant.

Physics used to create the "_actual" columns is the same as in the app
(see BUILD_NOTES.md): chiller EIR-PLR curves, compressor load/unload and VSD
lines, boiler 4-point efficiency curves; plus measurement noise.
"""
import json
import math
import os
import re
import sys
import datetime as dt

import numpy as np
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill, Border, Side
from openpyxl.formatting.rule import FormulaRule
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
SEED = 50001
EXAMPLE_LABEL = "EXAMPLE \u2013 synthetic data"
BLANK_LABEL = "BLANK TEMPLATE \u2013 enter your data from row 3"

# ----------------------------------------------------------------------------------
# 1. SCHEMA (row 1 = header exactly as the app expects, row 2 = unit)
# ----------------------------------------------------------------------------------
SCHEMA = {
    "01_Site": {
        "cols": [("key", "text"), ("value", "number or text"), ("unit", "text"), ("source_note", "text")],
        "where": [
            "Prices: latest utility bills / contracts (electricity, gas, diesel, water).",
            "Emission factors: your corporate GHG inventory (Sphera / group EHS) - keep the version.",
            "Finance: group hurdle rate & capex envelope from Finance / Engineering budget.",
            "Engineering keys: chiller & tower O&M manuals, BMS control narratives.",
        ],
    },
    "02_Tariff": {
        "cols": [("period_name", "text"), ("start_hour", "h (0-23)"), ("end_hour", "h (1-24, exclusive)"),
                 ("weekdays", "All / Sun-Thu / Fri,Sat"), ("price_per_kWh", "currency/kWh"),
                 ("demand_charge_per_kW_month", "currency/kW/month"), ("source_note", "text")],
        "where": [
            "Electricity contract / EgyptERA tariff decree for your voltage level.",
            "Rows are evaluated top-down: the FIRST row matching hour & weekday wins.",
            "end_hour is exclusive (17-22 = hours 17:00..21:59).",
            "One row named demand_charge carries the demand/capacity charge (0 if none).",
        ],
    },
    "03_Monthly": {
        "cols": [("month", "YYYY-MM"), ("elec_kWh", "kWh"), ("gas_MWh", "MWh"), ("diesel_L", "L"),
                 ("water_m3", "m3"), ("production_units", "unit (see 01_Site)"), ("avg_outdoor_C", "degC"),
                 ("CDD_18", "K.day"), ("HDD_18", "K.day"), ("working_days", "days")],
        "where": [
            "Utility bills (elec, gas, water) or EMS monthly totals - at least 12, ideally 24-36 months.",
            "Diesel: fuel delivery log minus tank level change (genset tests + outages).",
            "Production: ERP (SAP) confirmed output per month in ONE consistent unit.",
            "Weather: degree days from the nearest station (e.g. degreedays.net, HECA / NOAA ISD).",
        ],
    },
    "04_Hourly": {
        "cols": [("timestamp", "local time, hour start"), ("outdoor_DB_C", "degC"), ("outdoor_WB_C", "degC"),
                 ("production_flag", "0/1"), ("cooling_load_kWth", "kWth"), ("chiller_plant_kWe_actual", "kWe"),
                 ("air_demand_m3min", "m3/min FAD"), ("compressor_kWe_actual", "kWe"),
                 ("heat_load_kWth", "kWth"), ("boiler_gas_kWh_actual", "kWh gas / h"),
                 ("site_elec_kWe_actual", "kWe"), ("chillers_on_actual", "ids joined by +"),
                 ("compressors_on_actual", "ids joined by +"), ("boilers_on_actual", "ids joined by +")],
        "where": [
            "BMS trend export (1 h mean, or 15 min resampled to 1 h): outdoor DB/RH (WB), CHW flow x dT (cooling load),",
            "chiller kW meters / EMS sub-meters, chiller run-status points (-> chillers_on_actual).",
            "Compressor controller or EMS: kW, FAD flow meter, run/load status (-> compressors_on_actual).",
            "Boiler: gas meter (m3 x GCV -> kWh), steam/heat meter, burner status (-> boilers_on_actual).",
            "production_flag: OEE app / MES (1 = any line producing in that hour). 8,760 rows = 1 year.",
        ],
    },
    "05_Chillers": {
        "cols": [("id", "text"), ("capacity_kWth", "kWth"), ("COP_ref", "-"), ("eir_plr_a", "-"), ("eir_plr_b", "-"),
                 ("eir_plr_c", "-"), ("min_PLR", "0-1"), ("cond_temp_coeff_per_K", "1/K"), ("ref_ECWT_C", "degC"),
                 ("approach_tower_K", "K"), ("startup_cost_EGP", "currency"), ("min_up_h", "h"), ("min_down_h", "h"),
                 ("n_plus_1_required", "Y/N")],
        "where": [
            "Nameplate + manufacturer selection sheet (AHRI 550/590 part-load table) -> fit EIR(PLR)=a+b.PLR+c.PLR^2 (a+b+c=1).",
            "cond_temp_coeff: fractional power increase per K of entering condenser water (typ. 0.02-0.03).",
            "approach: cooling-tower leaving water minus ambient wet bulb at design (commissioning report).",
            "n_plus_1_required = Y on any row -> plant keeps online capacity >= load after losing the largest running unit.",
        ],
    },
    "06_Compressors": {
        "cols": [("id", "text"), ("type", "Fixed/VSD"), ("rated_flow_m3min", "m3/min FAD"), ("full_load_kW", "kW"),
                 ("unload_kW", "kW (Fixed)"), ("vsd_min_flow_frac", "0-1 (VSD)"), ("vsd_curve_a", "- (VSD)"),
                 ("vsd_curve_b", "- (VSD)"), ("current_pressure_bar", "bar(g)"), ("min_required_pressure_bar", "bar(g)"),
                 ("leak_fraction_est", "0-1"), ("startup_cost_EGP", "currency (optional)"), ("min_up_h", "h (optional)"),
                 ("min_down_h", "h (optional)")],
        "where": [
            "CAGI data sheet / nameplate (FAD, full-load and no-load kW).",
            "VSD line: P = full_load_kW x (a + b x flow_fraction) from the CAGI data sheet.",
            "Pressures: controller set-point and the highest end-use requirement (validation / machine manuals).",
            "Leak fraction: last ultrasonic survey or no-production flow test.",
            "Optional: startup_cost_EGP (wear + purge), min_up_h, min_down_h - defaults 0 / 2 / 1 when left blank.",
        ],
    },
    "07_Boilers": {
        "cols": [("id", "text"), ("capacity_kWth", "kWth"), ("eff_100", "0-1"), ("eff_75", "0-1"), ("eff_50", "0-1"),
                 ("eff_25", "0-1"), ("min_load_frac", "0-1"), ("startup_cost_EGP", "currency")],
        "where": [
            "Boiler combustion test reports at 4 firing rates (or OEM curve), GCV basis.",
            "min_load_frac = burner turndown limit; below it the boiler cycles (cycling loss in 01_Site).",
        ],
    },
    "08_HVAC_Zones": {
        "cols": [("zone_id", "text"), ("AHU", "text"), ("grade", "C/D/CNC"), ("volume_m3", "m3"),
                 ("ACH_current_operation", "1/h"), ("ACH_validated_min_operation", "1/h"),
                 ("ACH_validated_at_rest", "1/h (blank = none)"), ("fan_kW_design", "kW"), ("recovery_time_h", "h"),
                 ("nonproduction_hours_per_year", "h (blank = derive)")],
        "where": [
            "HVAC qualification (OQ/PQ) reports: validated ACH per state, recovery test results.",
            "BMS: actual supply airflow; fan kW from VFD or power meter at current operation.",
            "Leave ACH_validated_at_rest blank if no at-rest state was validated (requires QRM + requalification).",
        ],
    },
    "09_Measures": {
        "cols": [("measure_id", "text"), ("description", "text"), ("system", "text"), ("capex", "currency"),
                 ("annual_elec_kWh_saved", "kWh/yr"), ("annual_gas_MWh_saved", "MWh/yr"),
                 ("annual_water_m3_saved", "m3/yr"), ("annual_opex_change", "currency/yr (+ = more cost)"),
                 ("life_yrs", "yr"), ("gmp_gate", "G0/G1/G2"), ("exclusive_group", "text (blank = none)"),
                 ("requires", "measure_id (blank = none)"), ("source_basis", "text")],
        "where": [
            "Energy audit / ISO 50001 energy review opportunities register.",
            "Capex: vendor quotations. Savings: engineering calculation or measured pilot (state basis).",
            "gmp_gate: G0 no GMP impact, G1 change control, G2 QRM + requalification.",
            "exclusive_group: measures in the same group are alternatives (pick at most one).",
        ],
    },
}

SITE_KEYS = [
    # key, example value, unit, note, required
    ("site_name", "Example OSD plant - Cairo (synthetic)", "text", "Free text", True),
    ("currency", "EGP", "text", "All money values in this currency", True),
    ("discount_rate_%", 15, "%", "Real discount rate for NPV - replace with group hurdle rate", True),
    ("analysis_life_default_yrs", 10, "yr", "Used when a measure has no life_yrs", True),
    ("capex_budget_per_year", 6000000, "EGP", "Annual capex envelope for the portfolio optimiser", True),
    ("grid_EF_tCO2_per_MWh", 0.411, "tCO2/MWh",
     "IFI harmonized grid EF data set, July 2019 (UNFCCC) - DATED, replace with IEA 2026 / BTR1 value", True),
    ("gas_EF_tCO2_per_MWh", 0.182, "tCO2/MWh (GCV)",
     "56.1 tCO2/TJ (IPCC 2006 default, NCV basis) x 3.6 GJ/MWh x 0.90 NCV/GCV = 0.182 per MWh GCV, to match gas metered and billed on GCV (DESNZ 2024 gross-CV factor 0.183) - verify with your GHG inventory", True),
    ("diesel_EF_kgCO2_per_L", 2.68, "kgCO2/L", "Typical gas/diesel oil value (74.1 tCO2/TJ) - verify", True),
    ("gas_price_per_MWh", 1241, "EGP/MWh",
     "USD 6.75/MMBtu 'all other industries' (Decree 1306/2026, May 2026) x 53.9 EGP/USD x 3.412 MMBtu/MWh - verify with bill", True),
    ("diesel_price_per_L", 22.5, "EGP/L", "Pump price from 10 Dec 2026 (press reports) - verify", True),
    ("water_price_per_m3", 25, "EGP/m3", "ASSUMPTION (water + sewage) - replace from your water bill", True),
    ("shadow_CO2_price_per_t", 5000, "EGP/t", "Internal carbon price (~USD 90/t) - editable", True),
    ("grid_EF_version", "IFI-2019-07", "text", "Version tag stored with every result", True),
    ("tariff_version", "press-2026 (replace with EgyptERA official)", "text", "Version tag", True),
    ("production_unit_label", "million tablets", "text", "Unit of production_units in 03_Monthly", False),
    ("min_ECWT_C", 23, "degC", "Lowest entering condenser water the chillers / tower control accept (OEM + BMS)", False),
    ("chiller_cap_derate_per_K", 0.01, "1/K", "Capacity loss per K of ECWT above ref (assumption)", False),
    ("chiller_actual_split", "equal_PLR", "equal_PLR/sequence", "How the BMS shares load between running chillers", False),
    ("compressor_actual_split", "sequence", "equal_PLR/sequence", "Load/unload cascade in the order listed", False),
    ("boiler_actual_split", "equal_PLR", "equal_PLR/sequence", "Parallel modulation", False),
    ("boiler_cycling_loss", 0.15, "-", "Fuel at zero load = this x fuel at min fire (cycling/standby)", False),
    ("pressure_power_pct_per_bar", 7, "%/bar", "Rule of thumb: ~7% compressor power per bar (Atlas Copco / DOE)", False),
    ("chw_supply_setpoint_C", 6.0, "degC", "Current CHW supply set-point", False),
    ("chw_reset_enabled", "N", "Y/N", "Is CHW supply temperature reset active?", False),
    ("roof_area_available_m2", 5200, "m2", "Unshaded roof / car-park area for PV", False),
    ("pv_specific_yield_kWh_per_kWp", 1800, "kWh/kWp/yr", "Assumption for Cairo (PVGIS-type value) - verify", False),
    ("ro_feed_m3_per_year", 18000, "m3/yr", "RO / PW pre-treatment feed (PW system log)", False),
    ("ro_recovery_%", 65, "%", "Permeate / feed (PW system log)", False),
    ("target_reduction_%", 43, "%", "Scope 1+2 reduction vs base year - editable (e.g. a group SBTi near-term target)", False),
    ("target_year", 2030, "year", "Target year", False),
]

TARIFF_ROWS = [
    ("peak", 17, 22, "All", 2.64, None, "From press reports 2026 - replace with EgyptERA official table"),
    ("off-peak", 0, 24, "All", 2.55, None, "From press reports 2026 - replace with EgyptERA official table"),
    ("demand_charge", None, None, None, None, 0, "Not applied in example - enter if your contract has one"),
]

CHILLERS = [
    # id, cap, COP, a, b, c, minPLR, coeff, refECWT, approach, startup, up, down, n+1
    ("CH1", 1100, 5.8, 0.08, 0.32, 0.60, 0.15, 0.022, 29.4, 3.5, 250, 3, 1, "N"),
    ("CH2", 1100, 5.0, 0.17, 0.43, 0.40, 0.25, 0.025, 29.4, 4.0, 250, 3, 1, "N"),
    ("CH3", 1100, 5.0, 0.17, 0.43, 0.40, 0.25, 0.025, 29.4, 4.0, 250, 3, 1, "N"),
    ("CH4", 750, 3.8, 0.24, 0.46, 0.30, 0.30, 0.030, 29.4, 5.5, 350, 3, 1, "N"),
]
COMPRESSORS = [
    # id, type, flow, full, unload, vsdmin, a, b, p_cur, p_min, leak
    ("C1", "Fixed", 15.5, 90, 27, None, None, None, 7.5, 6.5, 0.25, 50, 2, 1),
    ("C2", "Fixed", 12.0, 75, 24, None, None, None, 7.5, 6.5, 0.25, 50, 2, 1),
    ("C3", "VSD", 13.0, 78, None, 0.25, 0.10, 0.90, 7.5, 6.5, 0.25, 50, 2, 1),
]
BOILERS = [
    # id, cap, e100, e75, e50, e25, minload, startup
    ("B1", 1200, 0.830, 0.840, 0.830, 0.800, 0.20, 400),
    ("B2", 900, 0.810, 0.820, 0.800, 0.760, 0.30, 350),
]
ZONES = [
    # zone, AHU, grade, vol, ACH_cur, ACH_min_op, ACH_rest, fan_kW, recovery_h, nonprod_h
    ("Z01 Granulation", "AHU-01", "D", 1800, 25, 20, 12.5, 45, 0.5, None),
    ("Z02 Compression", "AHU-02", "D", 2200, 22, 20, 11, 48, 0.5, None),
    ("Z03 Coating", "AHU-03", "D", 1500, 25, 20, None, 42, 0.5, None),
    ("Z04 Dispensing", "AHU-04", "D", 900, 30, 20, 15, 28, 0.5, None),
    ("Z05 Micro lab", "AHU-05", "C", 450, 35, 30, 20, 18, 0.25, None),
    ("Z06 Blistering", "AHU-06", "D", 3000, 15, 12, 7.5, 40, 0.5, None),
    ("Z07 Corridors & airlocks", "AHU-07", "D", 2500, 18, 15, None, 35, 0.5, None),
    ("Z08 Secondary packaging", "AHU-08", "CNC", 6000, 10, 8, 5, 38, 0.25, None),
    ("Z09 Warehouse", "AHU-09", "CNC", 12000, 4, 3, 2, 30, 0.25, None),
    ("Z10 QC lab", "AHU-10", "CNC", 1800, 12, 10, None, 22, 0.25, None),
]
MEASURES = [
    # id, desc, system, capex, kWh, gasMWh, water, opex, life, gate, excl, requires, basis
    ("M01", "EC plug-fan retrofit AHU-01..03 (replace belt drives)", "HVAC", 2400000, 260000, 0, 0, -40000, 15, "G1",
     "AHU-fans", "", "Fans 135 kW x 8,760 h x 22% (EC efficiency + belt loss); LBNL-57260 / ISPE 2021"),
    ("M02", "VSD on existing AHU-01..03 fans + duct static reset", "HVAC", 900000, 150000, 0, 0, 0, 12, "G1",
     "AHU-fans", "", "Affinity law on 10-15% flow trim; alternative to M01"),
    ("M03", "CHW supply temperature reset 6->8 degC at part load (BMS logic)", "Chillers", 150000, 140000, 0, 0, 0, 10,
     "G1", "", "", "~1.5%/degF on hours with load <60% (LBNL-57260); dew-point limited"),
    ("M04", "Compressed-air leak programme (ultrasonic survey + repair, yearly)", "Compressed air", 250000, 135000, 0,
     0, 60000, 5, "G0", "", "", "Leaks 25% -> 10%: ~2.3 m3/min cut x ~6.7 kW/(m3/min) x 8,760 h ~ 135 MWh (CAC Fact Sheet 7)"),
    ("M05", "Header pressure 7.5 -> 6.5 bar with pressure/flow controller", "Compressed air", 350000, 85000, 0, 0, 0,
     10, "G0", "", "M04", "7%/bar (Atlas Copco / DOE sourcebook); only after leak repair"),
    ("M06", "O2 trim on boiler B1", "Boilers", 600000, 0, 80, 0, 15000, 12, "G0", "", "",
     "Excess air ~45% -> ~15%: ~2% of B1 gas ~ 80 MWh (1% fuel per 15% excess air, LBNL-57260)"),
    ("M07", "Feed-water economiser on boiler B1", "Boilers", 1100000, 0, 250, 0, 0, 15, "G0", "", "",
     "1% fuel per 45 degF stack temperature drop (LBNL-57260)"),
    ("M08", "Condensate return upgrade + trap survey", "Boilers", 700000, 0, 150, 2500, 20000, 10, "G0", "", "",
     "m(hc-hmu)/eta, traps ~10% (LBNL-57260)"),
    ("M09", "RO reject recovery to cooling-tower make-up", "Water", 450000, -2000, 0, 6300, 10000, 10, "G1", "", "",
     "RO recovery 65% -> reject 6,300 m3/yr reused (ISPE PW guidance)"),
    ("M10", "Rooftop PV 400 kWp (net-metering per case)", "PV", 12000000, 720000, 0, 0, 60000, 25, "G0", "", "",
     "400 kWp x 1,800 kWh/kWp; Greenpeace MENA 2026 on net-metering"),
    ("M11", "Heat-recovery chiller for summer reheat", "Chillers", 5500000, -100000, 1150, 0, 40000, 20, "G1",
     "reheat", "", "COP_comb ~ COPc + COPh (EECA); replaces ~1,000 MWh_th boiler reheat"),
    ("M12", "ACH reduction Z01-Z03 25 -> 18 /h after QRM + requalification", "HVAC", 800000, 300000, 0, 0, 0, 10, "G2",
     "", "", "Genentech case (ISPE 2023); fan cube law + cooling"),
    ("M13", "Coater exhaust heat recovery (run-around coil)", "Process", 1800000, -15000, 220, 0, 10000, 12, "G1", "",
     "", "Up to 50% of coater thermal energy (Romaco 2024)"),
    ("M14", "Night/weekend HVAC setback on zones with validated at-rest state", "HVAC", 300000, 450000, 0, 0, 0, 10,
     "G1", "", "", "Validated at-rest ACH, cube law (see tab 4); BMS programming + verification"),
]


# ----------------------------------------------------------------------------------
# 2. PHYSICS (mirrors the JavaScript engine in UDI_Demo.html)
# ----------------------------------------------------------------------------------
def stull_wb(T, RH):
    """Stull (2011) wet-bulb from dry bulb [degC] and RH [%]."""
    return (T * np.arctan(0.151977 * np.sqrt(RH + 8.313659)) + np.arctan(T + RH) - np.arctan(RH - 1.676331)
            + 0.00391838 * RH ** 1.5 * np.arctan(0.023101 * RH) - 4.686035)


def chiller_power(ch, Q, wb, min_ecwt, derate):
    _id, cap, cop, a, b, c, minplr, coeff, ref, appr = ch[:10]
    ecwt = max(min_ecwt, wb + appr)
    f = 1 + coeff * (ecwt - ref)
    capa = cap * (1 - derate * max(0.0, ecwt - ref))
    plr = max(Q / capa, minplr)
    return capa / cop * (a + b * plr + c * plr * plr) * f


def compressor_power(cp, Q):
    _id, typ, flow, full, unload, vmin, va, vb = cp[:8]
    if typ == "Fixed":
        return unload + (full - unload) * min(1.0, Q / flow)
    f = max(Q / flow, vmin)
    return full * (va + vb * f)


def boiler_eff(bl, plr):
    pts = [(0.25, bl[5]), (0.5, bl[4]), (0.75, bl[3]), (1.0, bl[2])]
    if plr <= 0.25:
        return pts[0][1]
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        if plr <= x1:
            return y0 + (y1 - y0) * (plr - x0) / (x1 - x0)
    return pts[-1][1]


def boiler_fuel(bl, Q, cyc_loss):
    cap, mn = bl[1], bl[6]
    qmin = mn * cap
    if Q >= qmin:
        return Q / boiler_eff(bl, Q / cap)
    fmin = qmin / boiler_eff(bl, mn)
    return fmin * (cyc_loss + (1 - cyc_loss) * Q / qmin)


# ----------------------------------------------------------------------------------
# 3. SYNTHETIC PLANT SIMULATION
# ----------------------------------------------------------------------------------
MONTH_T = [14.0, 15.2, 17.8, 21.5, 25.0, 27.6, 28.6, 28.5, 26.8, 23.9, 19.6, 15.6]   # Cairo-like monthly mean DB
MONTH_AMP = [5.0, 5.5, 6.0, 7.0, 7.0, 6.5, 6.0, 6.0, 6.0, 5.5, 5.0, 4.5]          # half diurnal range
MONTH_RH = [59, 54, 51, 44, 42, 46, 52, 56, 57, 58, 60, 61]

HOLIDAYS = {
    2024: ["2024-01-07", "2024-01-25", "2024-04-09", "2024-04-10", "2024-04-11", "2024-04-12", "2024-04-25",
           "2024-05-01", "2024-05-06", "2024-06-16", "2024-06-17", "2024-06-18", "2024-06-19", "2024-06-30",
           "2024-07-07", "2024-07-23", "2024-09-15", "2024-10-06"],
    2025: ["2025-01-07", "2025-03-30", "2025-03-31", "2025-04-01", "2025-04-02", "2025-04-21", "2025-05-01",
           "2025-06-05", "2025-06-06", "2025-06-08", "2025-06-09", "2025-06-26", "2025-06-30", "2025-07-23",
           "2025-09-04", "2025-10-06"],
}
SHUTDOWN = {2024: ("2024-08-11", "2024-08-22"), 2025: ("2025-08-10", "2025-08-21")}
SAT_MONTHS = {3, 4, 5, 6, 10, 11}   # Saturday morning production in high-demand months


def production_calendar(year):
    """Return list of (datetime, flag) for every hour of the year."""
    hol = {dt.date.fromisoformat(d) for d in HOLIDAYS[year]}
    s0, s1 = (dt.date.fromisoformat(x) for x in SHUTDOWN[year])
    start = dt.datetime(year, 1, 1)
    n = (dt.datetime(year + 1, 1, 1) - start).days * 24
    out = []
    for i in range(n):
        t = start + dt.timedelta(hours=i)
        d = t.date()
        wd = t.weekday()  # Mon=0 .. Sun=6 ; Egypt weekend Fri(4), Sat(5)
        flag = 0
        if d not in hol and not (s0 <= d <= s1):
            if wd in (6, 0, 1, 2, 3) and 6 <= t.hour < 22:
                flag = 1
            elif wd == 5 and t.month in SAT_MONTHS and 6 <= t.hour < 14:
                flag = 1
        out.append((t, flag))
    return out


def ar1(rng, n, phi):
    e = np.zeros(n)
    s = math.sqrt(1 - phi * phi)
    z = rng.standard_normal(n)
    for i in range(1, n):
        e[i] = phi * e[i - 1] + s * z[i]
    return e


def actual_chillers_on(load, prod, week, month):
    """Typical operator practice: weekly lead rotation among CH1-CH3 (run-hour equalisation),
    stage up at 75% of running capacity, plus one 'hot standby' chiller during summer production."""
    rot = ["CH1", "CH2", "CH3"]
    lead = week % 3
    order = rot[lead:] + rot[:lead] + ["CH4"]
    caps = {"CH1": 1100, "CH2": 1100, "CH3": 1100, "CH4": 750}
    n, cum = 0, 0.0
    while n < 4 and cum * 0.75 < load:
        cum += caps[order[n]]
        n += 1
    n = max(n, 1)
    if prod and month in (5, 6, 7, 8, 9, 10) and n < 4:
        n += 1
    return order[:n]


def actual_compressors_on(demand, prod):
    """Fixed-speed C1 is base load 24/7; C2 is added for production shifts; the VSD (C3) is
    kept as 'standby' and only started when C1+C2 are nearly fully loaded."""
    on = ["C1", "C2"] if prod else ["C1"]
    if demand > 0.92 * sum(15.5 if u == "C1" else 12.0 for u in on):
        on.append("C3" if prod else "C2")
    return on


def simulate_year(year, rng, base_factor=1.0, inject=False):
    cal = production_calendar(year)
    n = len(cal)
    ts = [c[0] for c in cal]
    prod = np.array([c[1] for c in cal], dtype=float)
    month = np.array([t.month for t in ts])
    hour = np.array([t.hour for t in ts])
    doy = np.array([(t.date() - dt.date(year, 1, 1)).days for t in ts])
    ndays = doy.max() + 1

    # --- weather -----------------------------------------------------------------
    day_anom = ar1(rng, ndays, 0.7) * 1.8
    Tm = np.array([MONTH_T[m - 1] for m in month])
    # smooth monthly means (interpolate between mid-months)
    mid = np.array([dt.date(year, m, 15).timetuple().tm_yday - 1 for m in range(1, 13)])
    Tm = np.interp(doy, np.r_[mid[-1] - (366 if year % 4 == 0 else 365), mid, mid[0] + (366 if year % 4 == 0 else 365)],
                   np.r_[MONTH_T[-1], MONTH_T, MONTH_T[0]])
    amp = np.array([MONTH_AMP[m - 1] for m in month])
    DB = Tm + amp * np.cos(2 * np.pi * (hour - 15) / 24) + day_anom[doy] + rng.normal(0, 0.4, n)
    RHm = np.array([MONTH_RH[m - 1] for m in month], dtype=float)
    RH = np.clip(RHm - 2.2 * (DB - (Tm + day_anom[doy])) + rng.normal(0, 3, n), 12, 95)
    WB = stull_wb(DB, RH)
    DB = np.round(DB, 1)
    WB = np.round(np.minimum(WB, DB), 1)

    # --- production utilisation (per day) ---------------------------------------------
    util_day = np.clip(rng.normal(0.88, 0.06, ndays), 0.7, 1.0)
    util = util_day[doy] * prod

    # --- loads -------------------------------------------------------------------
    cool = (330 + 36 * np.maximum(0, DB - 14) + 32 * np.maximum(0, WB - 12)) * (1 + 0.03 * rng.standard_normal(n)) \
        + prod * 430 + 140 * util
    cool = np.round(cool, 1)
    heat = (210 + 50 * np.maximum(0, 17 - DB) + 14 * np.maximum(0, WB - 15) + 150 * util) \
        * (1 + 0.04 * rng.standard_normal(n))
    heat = np.round(np.maximum(heat, 250), 1)
    air = (5.2 + 11.5 * util) * (1 + 0.03 * rng.standard_normal(n))
    air = np.round(air, 2)

    site_other = base_factor * (360 + np.where(prod > 0, 110, 35) + 820 * util + 55 + 45 + 70) \
        * (1 + 0.02 * rng.standard_normal(n))

    # --- actual operation ----------------------------------------------------------
    chs = {c[0]: c for c in CHILLERS}
    cps = {c[0]: c for c in COMPRESSORS}
    bls = {b[0]: b for b in BOILERS}
    ch_kw, cp_kw, bl_gas = np.zeros(n), np.zeros(n), np.zeros(n)
    ch_on, cp_on, bl_on = [], [], []
    for i in range(n):
        week = (doy[i] + 3) // 7
        on = actual_chillers_on(cool[i], prod[i], week, month[i])
        capsum = sum(chs[u][1] for u in on)
        plr = cool[i] / capsum
        ch_kw[i] = sum(chiller_power(chs[u], plr * chs[u][1], WB[i], 23, 0.01) for u in on)
        ch_on.append("+".join(sorted(on)))
        con = actual_compressors_on(air[i], prod[i])
        rem = air[i]
        p = 0.0
        for u in con:  # sequence split: fill in listed order
            q = min(rem, cps[u][2])
            rem -= q
            p += compressor_power(cps[u], q)
        cp_kw[i] = p
        cp_on.append("+".join(con))
        bon = ["B1", "B2"]
        bcap = sum(bls[u][1] for u in bon)
        bl_gas[i] = sum(boiler_fuel(bls[u], heat[i] * bls[u][1] / bcap, 0.15) for u in bon)
        bl_on.append("+".join(bon))

    # measurement noise (meters / model mismatch)
    ch_meas = ch_kw * (1 + 0.015 + 0.035 * ar1(rng, n, 0.8))
    cp_meas = cp_kw * (1 + 0.03 * ar1(rng, n, 0.6))
    bl_meas = bl_gas * (1 + 0.01 + 0.03 * ar1(rng, n, 0.8))
    site = site_other + ch_meas + cp_meas
    true_site = site.copy()

    ch_meas, cp_meas, bl_meas, site = (np.round(x, 1) for x in (ch_meas, cp_meas, bl_meas, site))
    WBo = WB.astype(object)
    if inject:   # data-quality issues for the VEE tab to find
        idx = {t: i for i, t in enumerate(ts)}
        for h in range(3, 7):                         # 4-h gap in wet bulb
            WBo[idx[dt.datetime(year, 5, 20, h)]] = None
        k0 = idx[dt.datetime(year, 3, 11, 8)]          # frozen compressor meter on a production day
        cp_meas[k0:k0 + 8] = cp_meas[k0]
        for d, h in ((2, 14), (7, 10), (10, 21)):     # three EMS spikes (comm glitch)
            site[idx[dt.datetime(year, d, 12 + d, h)]] += 2400.0

    return dict(ts=ts, DB=DB, WB=WBo, prod=prod.astype(int), cool=cool, chkw=ch_meas, air=air, cpkw=cp_meas,
                heat=heat, gas=bl_meas, site=site, true_site=true_site, chon=ch_on, cpon=cp_on, blon=bl_on,
                util=util, month=month, doy=doy, DBraw=DB, model_ch=ch_kw, model_cp=cp_kw, model_bl=bl_gas)


def monthly_from_sim(sim, year, rng, diesel_extra):
    rows = []
    DB = sim["DB"]
    for m in range(1, 13):
        sel = sim["month"] == m
        days = sorted(set(sim["doy"][sel]))
        tmean = np.array([DB[sel & (sim["doy"] == d)].mean() for d in days])
        cdd = float(np.maximum(0, tmean - 18).sum())
        hdd = float(np.maximum(0, 18 - tmean).sum())
        elec = float(sim["true_site"][sel].sum()) * (1 + rng.normal(0.002, 0.003))
        gas = float(sim["gas"][sel].sum()) / 1000.0 * (1 + rng.normal(0.004, 0.004)) + 3.0
        prod_h = float(sim["prod"][sel].sum())
        produced = float((sim["util"][sel]).sum()) * 0.40 * (1 + rng.normal(0, 0.015))
        workdays = len({d for d in days if sim["prod"][sel & (sim["doy"] == d)].sum() > 0})
        cool_kwh = float(sim["cool"][sel].sum())
        water = cool_kwh * 0.0023 + 600 + 650 * prod_h / 350.0 + rng.normal(0, 60)
        diesel = 380 + rng.normal(0, 40) + diesel_extra.get(m, 0)
        rows.append([f"{year}-{m:02d}", round(elec), round(gas, 1), round(diesel), round(water),
                     round(produced, 2), round(float(DB[sel].mean()), 1), round(cdd, 1), round(hdd, 1), workdays])
    return rows


# ----------------------------------------------------------------------------------
# 4. WORKBOOK WRITER
# ----------------------------------------------------------------------------------
HDR_FILL = PatternFill("solid", fgColor="334155")    # slate-700
UNIT_FILL = PatternFill("solid", fgColor="E2E8F0")   # slate-200
BAND_FILL = PatternFill("solid", fgColor="F1F5F9")   # slate-100
NOTE_FILL = PatternFill("solid", fgColor="FFF7E6")
HDR_FONT = Font(name="Calibri", bold=True, color="FFFFFF", size=11)
UNIT_FONT = Font(name="Calibri", italic=True, color="475569", size=10)
BODY_FONT = Font(name="Calibri", size=11)
LABEL_FONT = Font(name="Calibri", bold=True, color="B45309", size=12)
THIN = Side(style="thin", color="CBD5E1")


def style_table(ws, ncols, nrows_hint, label, where_lines, widths=None):
    for j in range(1, ncols + 1):
        c = ws.cell(row=1, column=j)
        c.fill, c.font = HDR_FILL, HDR_FONT
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        u = ws.cell(row=2, column=j)
        u.fill, u.font = UNIT_FILL, UNIT_FONT
        u.alignment = Alignment(horizontal="center")
        ws.column_dimensions[get_column_letter(j)].width = (widths or {}).get(j, 16)
    ws.row_dimensions[1].height = 32
    ws.freeze_panes = "B3"
    last = get_column_letter(ncols)
    ws.conditional_formatting.add(f"A3:{last}{max(nrows_hint, 3) + 2}",
                                  FormulaRule(formula=["MOD(ROW(),2)=0"], fill=BAND_FILL))
    # note block (one empty column gap so the app ignores it)
    nc = ncols + 2
    ws.column_dimensions[get_column_letter(nc)].width = 95
    c = ws.cell(row=1, column=nc, value=label)
    c.font = LABEL_FONT
    ws.cell(row=2, column=nc, value="Where to extract this from:").font = Font(name="Calibri", bold=True)
    for k, line in enumerate(where_lines):
        cc = ws.cell(row=3 + k, column=nc, value="\u2022 " + line)
        cc.fill = NOTE_FILL
        cc.alignment = Alignment(wrap_text=True, vertical="top")
    ws.cell(row=4 + len(where_lines), column=nc,
            value="Row 1 = column names read by UDI_Demo.html (do not rename). Row 2 = units. Data from row 3.").font = \
        Font(name="Calibri", italic=True, color="64748B")


def add_list_validation(ws, col_letter, options, first=3, last=10000, prompt=None):
    dv = DataValidation(type="list", formula1='"' + ",".join(options) + '"', allow_blank=True)
    if prompt:
        dv.promptTitle, dv.prompt = "Allowed values", prompt
        dv.showInputMessage = True
    ws.add_data_validation(dv)
    dv.add(f"{col_letter}{first}:{col_letter}{last}")


def add_decimal_validation(ws, col_letter, lo=0, hi=1e12, first=3, last=10000):
    dv = DataValidation(type="decimal", operator="between", formula1=str(lo), formula2=str(hi), allow_blank=True)
    dv.error, dv.errorTitle, dv.showErrorMessage = f"Enter a number between {lo} and {hi}", "Invalid value", True
    ws.add_data_validation(dv)
    dv.add(f"{col_letter}{first}:{col_letter}{last}")


README_LINES = [
    ("Utilities Decision Intelligence (UDI) - input workbook", "title"),
    ("", None),
    ("PURPOSE", "h"),
    ("This workbook feeds UDI_Demo.html, an offline, deterministic engine that replays one year of plant operation, "
     "computes the least-cost equipment staging hour by hour, and turns every gap into EGP and tCO2e with the formula, "
     "inputs and source behind each number. No AI guessing: every result is reproducible from this file.", None),
    ("", None),
    ("FILL ORDER", "h"),
    ("1. 01_Site (prices, emission factors, finance, engineering keys)   2. 02_Tariff   3. 05/06/07 equipment sheets   "
     "4. 08_HVAC_Zones   5. 03_Monthly (24 months)   6. 04_Hourly (most recent 12 months, 8,760 rows)   7. 09_Measures", None),
    ("", None),
    ("STEP-BY-STEP DATA EXTRACTION GUIDE", "h"),
    ("a) BMS (Siemens Desigo / Honeywell EBI / JCI Metasys ...): export hourly MEAN trends for 12 months: outdoor DB and RH "
     "(convert RH to wet bulb), CHW supply/return temperature + flow (cooling load = 1.163 x flow[m3/h] x dT[K] kWth), "
     "chiller run status, AHU supply airflow / fan VFD kW. If only 15-min data exists, average to 1 h.", None),
    ("b) EMS / power meters: hourly kWh for site incomer, chiller plant, compressor room. Check CT ratios and meter rollovers.", None),
    ("c) Compressor controller (e.g. Atlas Copco Optimizer / SMARTLINK): hourly kW, flow (FAD), load/unload or run status.", None),
    ("d) Boiler house: gas meter (m3 corrected x GCV -> kWh), steam/heat meter (kWth), burner status per boiler.", None),
    ("e) Utility bills: 24-36 months of electricity kWh, gas, water; diesel delivery log and tank dips.", None),
    ("f) ERP (SAP PP): confirmed production output per month (one unit). OEE app / MES: hourly 'any line producing' flag.", None),
    ("g) CMMS / nameplates / OEM data sheets: chiller part-load tables, compressor CAGI sheets, boiler combustion tests.", None),
    ("h) Validation reports (HVAC OQ/PQ): validated ACH per state (operation / at-rest), recovery times.", None),
    ("Resolution: hourly for 04_Hourly (exactly one row per hour, local time, no DST jumps), monthly for 03_Monthly. "
     "Minimum 12 months; 24 months lets the app fit a baseline year and test it on the reporting year.", None),
    ("", None),
    ("DATA-QUALITY RULES (the Data health tab checks these)", "h"),
    ("- No duplicate or missing timestamps; gaps <= 6 h are linearly interpolated and flagged, longer gaps fail.", None),
    ("- No negative values; spikes > 3 sigma of the hour-of-week profile are flagged; >= 6 identical consecutive "
     "values while production_flag = 1 are flagged as a frozen meter.", None),
    ("- Sum of hourly site_elec_kWe_actual must reconcile with monthly elec_kWh within +/-2% (warn) / +/-5% (fail).", None),
    ("- Keep units exactly as in row 2. Do not rename row-1 headers; extra columns to the right are ignored "
     "after the first empty header cell.", None),
    ("", None),
    ("HOW TO LOAD INTO THE HTML", "h"),
    ("Open UDI_Demo.html in Chrome or Edge (no internet needed) -> button 'Load my workbook (.xlsx)' -> choose this file. "
     "The app validates every sheet and lists errors per sheet. 'Reset to example' returns to the built-in worked example.", None),
    ("", None),
    ("CONVENTIONS", "h"),
    ("Hourly power columns are kW averaged over the hour (= kWh in that hour). Gas in kWh (GCV) per hour. "
     "Equipment ids in *_on_actual columns must match the id column of 05/06/07 (e.g. CH1+CH2).", None),
]


def write_workbook(path, example, data):
    wb = Workbook()
    ws = wb.active
    ws.title = "00_README"
    label = EXAMPLE_LABEL if example else BLANK_LABEL
    ws["A1"] = label
    ws["A1"].font = LABEL_FONT
    r = 3
    for text, kind in README_LINES:
        c = ws.cell(row=r, column=1, value=text)
        if kind == "title":
            c.font = Font(name="Calibri", bold=True, size=16, color="0F172A")
        elif kind == "h":
            c.font = Font(name="Calibri", bold=True, size=12, color="FFFFFF")
            c.fill = HDR_FILL
        else:
            c.font = BODY_FONT
            c.alignment = Alignment(wrap_text=True, vertical="top")
        r += 1
    ws.column_dimensions["A"].width = 150

    for name, spec in SCHEMA.items():
        sh = wb.create_sheet(name)
        cols = spec["cols"]
        for j, (h, u) in enumerate(cols, start=1):
            sh.cell(row=1, column=j, value=h)
            sh.cell(row=2, column=j, value=u)
        rows = data.get(name, []) if example else []
        if name == "01_Site" and not example:
            rows = [[k, None, u, note] for (k, _v, u, note, _req) in SITE_KEYS]
        if name == "02_Tariff" and not example:
            rows = []
        for i, row in enumerate(rows, start=3):
            for j, v in enumerate(row, start=1):
                c = sh.cell(row=i, column=j, value=v)
                if isinstance(v, dt.datetime):
                    c.number_format = "yyyy-mm-dd hh:mm"
        widths = {1: 30} if name in ("01_Site", "08_HVAC_Zones") else ({1: 18} if name == "04_Hourly" else None)
        if name == "01_Site":
            widths = {1: 32, 2: 40, 3: 18, 4: 90}
        if name == "09_Measures":
            widths = {2: 60, 13: 70}
        style_table(sh, len(cols), max(len(rows), 40), label, spec["where"], widths)
        if name == "03_Monthly":
            for i in range(3, 3 + max(len(rows), 40)):
                sh.cell(row=i, column=1).number_format = "@"
        # validations
        col = {h: get_column_letter(j) for j, (h, _u) in enumerate(cols, start=1)}
        if name == "04_Hourly":
            add_list_validation(sh, col["production_flag"], ["0", "1"], last=9000, prompt="1 = any line producing")
            for h in ("cooling_load_kWth", "chiller_plant_kWe_actual", "air_demand_m3min", "compressor_kWe_actual",
                      "heat_load_kWth", "boiler_gas_kWh_actual", "site_elec_kWe_actual"):
                add_decimal_validation(sh, col[h], 0, 1e7, last=9000)
        if name == "02_Tariff":
            add_list_validation(sh, col["weekdays"], ["All", "Sun-Thu", "Fri,Sat", "Mon-Fri", "Sat,Sun"], last=50)
        if name == "05_Chillers":
            add_list_validation(sh, col["n_plus_1_required"], ["Y", "N"], last=50)
        if name == "06_Compressors":
            add_list_validation(sh, col["type"], ["Fixed", "VSD"], last=50)
        if name == "08_HVAC_Zones":
            add_list_validation(sh, col["grade"], ["C", "D", "CNC"], last=100)
        if name == "09_Measures":
            add_list_validation(sh, col["gmp_gate"], ["G0", "G1", "G2"], last=200)
            add_list_validation(sh, col["system"], ["Chillers", "Compressed air", "Boilers", "HVAC", "Water", "PV",
                                                    "Process", "Electrical"], last=200)
        if name == "01_Site":
            for i in range(3, 3 + len(rows)):
                sh.cell(row=i, column=1).font = Font(name="Calibri", bold=True)
    wb.save(path)


# ----------------------------------------------------------------------------------
# 5. BUILD EVERYTHING
# ----------------------------------------------------------------------------------
def build():
    rng = np.random.default_rng(SEED)
    sim24 = simulate_year(2024, rng, base_factor=1.03, inject=False)
    sim25 = simulate_year(2025, rng, base_factor=1.0, inject=True)
    monthly = monthly_from_sim(sim24, 2024, rng, {6: 4200, 7: 5100, 8: 2600}) + \
        monthly_from_sim(sim25, 2025, rng, {7: 900})

    hourly = []
    s = sim25
    for i, t in enumerate(s["ts"]):
        wb = s["WB"][i]
        hourly.append([t, float(s["DB"][i]), (None if wb is None else float(wb)), int(s["prod"][i]),
                       float(s["cool"][i]), float(s["chkw"][i]), float(s["air"][i]), float(s["cpkw"][i]),
                       float(s["heat"][i]), float(s["gas"][i]), float(s["site"][i]),
                       s["chon"][i], s["cpon"][i], s["blon"][i]])

    data = {
        "01_Site": [[k, v, u, note] for (k, v, u, note, _r) in SITE_KEYS],
        "02_Tariff": [list(r) for r in TARIFF_ROWS],
        "03_Monthly": monthly,
        "04_Hourly": hourly,
        "05_Chillers": [list(c) for c in CHILLERS],
        "06_Compressors": [list(c) for c in COMPRESSORS],
        "07_Boilers": [list(b) for b in BOILERS],
        "08_HVAC_Zones": [list(z) for z in ZONES],
        "09_Measures": [list(m) for m in MEASURES],
    }
    write_workbook(os.path.join(HERE, "UDI_Input_Template_EXAMPLE.xlsx"), True, data)
    write_workbook(os.path.join(HERE, "UDI_Input_Template_BLANK.xlsx"), False, data)

    # ---------------- JSON for the HTML (same values as written to the workbook) -------
    sheets = {}
    for name, spec in SCHEMA.items():
        rows = []
        for row in data[name]:
            out = []
            for v in row:
                if isinstance(v, dt.datetime):
                    out.append(v.strftime("%Y-%m-%dT%H:%M"))
                elif isinstance(v, (np.floating,)):
                    out.append(float(v))
                elif isinstance(v, (np.integer,)):
                    out.append(int(v))
                else:
                    out.append(v)
            rows.append(out)
        sheets[name] = {"headers": [c[0] for c in spec["cols"]], "units": [c[1] for c in spec["cols"]], "rows": rows}
    payload = {"meta": {"label": EXAMPLE_LABEL, "generator": "generate_example.py", "seed": SEED,
                        "source": "UDI_Input_Template_EXAMPLE.xlsx"}, "sheets": sheets}
    js = json.dumps(payload, separators=(",", ":"), allow_nan=False)
    assert "</" not in js
    html_path = os.path.join(HERE, "UDI_Demo.html")
    if os.path.exists(html_path):
        with open(html_path, "r", encoding="utf-8") as f:
            html = f.read()
        pat = re.compile(r'(<script id="udi-example" type="application/json">)(.*?)(</script>)', re.S)
        if not pat.search(html):
            print("WARNING: example-data block not found in UDI_Demo.html")
        else:
            html = pat.sub(lambda m: m.group(1) + js + m.group(3), html, count=1)
            with open(html_path, "w", encoding="utf-8") as f:
                f.write(html)
            print(f"Embedded example JSON ({len(js) / 1e6:.2f} MB) into UDI_Demo.html")
    else:
        print("UDI_Demo.html not found next to this script - JSON not embedded")
    if "--json" in sys.argv:
        p = sys.argv[sys.argv.index("--json") + 1]
        with open(p, "w", encoding="utf-8") as f:
            f.write(js)
        print("JSON written to", p)

    # short console summary
    print("Hourly rows:", len(hourly), " Monthly rows:", len(monthly))
    print("2025 site elec (true) MWh: %.0f" % (sim25["true_site"].sum() / 1000))
    print("2025 chiller kWh: %.0f  compressor kWh: %.0f  boiler gas MWh: %.0f" % (
        sim25["model_ch"].sum(), sim25["model_cp"].sum(), sim25["model_bl"].sum() / 1000))
    print("production hours 2025:", int(sim25["prod"].sum()))


if __name__ == "__main__":
    build()
