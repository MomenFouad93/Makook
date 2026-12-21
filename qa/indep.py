"""Independent re-implementation (Python, from UDI_Input_Template_EXAMPLE.xlsx only). Shared loader + physics."""
import openpyxl, numpy as np, datetime as dt, functools

XLSX = "/home/claude/udi-demo/UDI_Input_Template_EXAMPLE.xlsx"

@functools.lru_cache(None)
def load(path=XLSX):
    wb = openpyxl.load_workbook(path, data_only=True, read_only=True)
    out = {}
    for ws in wb.worksheets:
        rows = list(ws.iter_rows(values_only=True))
        if not rows: continue
        hdr = []
        for h in rows[0]:
            if h is None or str(h).strip() == "": break
            hdr.append(str(h).strip())
        data = [r[:len(hdr)] for r in rows[2:] if r and any(v not in (None, "") for v in r[:len(hdr)])]
        out[ws.title] = (hdr, data)
    return out

def table(name):
    hdr, data = load()[name]
    return [dict(zip(hdr, r)) for r in data]

def site():
    return {r["key"]: r["value"] for r in table("01_Site")}

def interp_blanks(x):
    x = np.array([np.nan if v is None else float(v) for v in x])
    idx = np.arange(len(x)); bad = np.isnan(x)
    if bad.any(): x[bad] = np.interp(idx[bad], idx[~bad], x[~bad])
    return x

@functools.lru_cache(None)
def hourly():
    T = table("04_Hourly")
    H = {"ts": [r["timestamp"] for r in T]}
    for c in ["outdoor_DB_C", "outdoor_WB_C", "production_flag", "cooling_load_kWth", "chiller_plant_kWe_actual", "air_demand_m3min",
              "compressor_kWe_actual", "heat_load_kWth", "boiler_gas_kWh_actual", "site_elec_kWe_actual"]:
        H[c] = interp_blanks([r[c] for r in T])
        H["nblank_" + c] = sum(1 for r in T if r[c] is None)
    for c in ["chillers_on_actual", "compressors_on_actual", "boilers_on_actual"]:
        H[c] = [[s for s in str(r[c] or "").replace(";", "+").split("+") if s.strip()] for r in T]
    return H

def tariff_price(ts):
    # 02_Tariff: first matching row wins (peak 17-22 all days, else off-peak)
    rows = [r for r in table("02_Tariff") if str(r["period_name"]).lower() != "demand_charge"]
    h = ts.hour
    for r in rows:
        if str(r["weekdays"]).lower() in ("all", "daily", "") and r["start_hour"] <= h < r["end_hour"]:
            return float(r["price_per_kWh"])
    return float(rows[-1]["price_per_kWh"])

# ---------------- physics (written from the workbook notes / study formulas, not copied from JS)
class Chiller:
    def __init__(s, r, S):
        s.id = r["id"]; s.cap = r["capacity_kWth"]; s.cop = r["COP_ref"]; s.a, s.b, s.c = r["eir_plr_a"], r["eir_plr_b"], r["eir_plr_c"]
        s.minPLR = r["min_PLR"]; s.coeff = r["cond_temp_coeff_per_K"]; s.ref = r["ref_ECWT_C"]; s.appr = r["approach_tower_K"]
        s.su = r["startup_cost_EGP"] or 0; s.up = int(r["min_up_h"]); s.down = int(r["min_down_h"])
        s.minE = S["min_ECWT_C"]; s.der = S["chiller_cap_derate_per_K"]
    def capA(s, wb): e = np.maximum(s.minE, wb + s.appr); return s.cap * (1 - s.der * np.maximum(0, e - s.ref))
    def P(s, Q, wb):
        e = np.maximum(s.minE, wb + s.appr); f = 1 + s.coeff * (e - s.ref); ca = s.cap * (1 - s.der * np.maximum(0, e - s.ref))
        plr = np.maximum(Q / ca, s.minPLR)
        return ca / s.cop * f * (s.a + s.b * plr + s.c * plr ** 2)

class Comp:
    def __init__(s, r, pf=1.0):
        s.id = r["id"]; s.type = str(r["type"]).upper(); s.flow = r["rated_flow_m3min"]; s.full = r["full_load_kW"]; s.unload = r["unload_kW"]
        s.vmin = r["vsd_min_flow_frac"]; s.va = r["vsd_curve_a"]; s.vb = r["vsd_curve_b"]; s.su = r.get("startup_cost_EGP") or 0; s.up = int(r.get("min_up_h") or 2); s.down = int(r.get("min_down_h") or 1); s.pf = pf
        s.cap = s.flow
    def P(s, Q):
        if s.type == "VSD": return s.pf * s.full * (s.va + s.vb * np.maximum(Q / s.flow, s.vmin))
        return s.pf * (s.unload + (s.full - s.unload) * np.minimum(1, Q / s.flow))

class Boiler:
    def __init__(s, r, L):
        s.id = r["id"]; s.cap = r["capacity_kWth"]; s.e = [r["eff_25"], r["eff_50"], r["eff_75"], r["eff_100"]]; s.minL = r["min_load_frac"]
        s.su = r["startup_cost_EGP"] or 0; s.up = 2; s.down = 1; s.L = L
    def eff(s, plr): return np.interp(plr, [0.25, 0.5, 0.75, 1.0], s.e)
    def P(s, Q):
        Q = np.asarray(Q, float); qmin = s.minL * s.cap; fmin = qmin / s.eff(s.minL)
        return np.where(Q >= qmin, Q / s.eff(np.maximum(Q, 1e-9) / s.cap), fmin * (s.L + (1 - s.L) * Q / qmin))

def units():
    S = site()
    ch = [Chiller(r, S) for r in table("05_Chillers")]
    cp = [Comp(r) for r in table("06_Compressors")]
    bl = [Boiler(r, S["boiler_cycling_loss"]) for r in table("07_Boilers")]
    return S, ch, cp, bl
