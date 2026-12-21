import json, itertools, numpy as np
from indep import site, hourly, table, tariff_price
A = json.load(open("app_state.json")); S = site(); H = hourly(); n = 8760
out = {}
# ---------- load-weighted electricity price (from cleaned site_elec)
price = np.array([tariff_price(t) for t in H["ts"]]); pE = (price * H["site_elec_kWe_actual"]).sum() / H["site_elec_kWe_actual"].sum()
out["pE"] = (pE, A["MS"]["pE"])
# ---------- measures
r = S["discount_rate_%"] / 100
crf = lambda N: r * (1 + r) ** N / ((1 + r) ** N - 1)
efE = S["grid_EF_tCO2_per_MWh"] / 1000; efG = S["gas_EF_tCO2_per_MWh"]
ML = []
for m in table("09_Measures"):
    N = m["life_yrs"] or S["analysis_life_default_yrs"]; kwh = m["annual_elec_kWh_saved"] or 0; gas = m["annual_gas_MWh_saved"] or 0; w = m["annual_water_m3_saved"] or 0; ox = m["annual_opex_change"] or 0
    co2 = kwh * efE + gas * efG; dE = kwh * pE + gas * S["gas_price_per_MWh"] + w * S["water_price_per_m3"]; B = dE - ox
    npv = -m["capex"] + B / crf(N); mac = (crf(N) * m["capex"] + ox - dE) / co2 if co2 > 1e-9 else None
    ML.append(dict(id=m["measure_id"], capex=m["capex"], crf=crf(N), npv=npv, mac=mac, co2=co2, excl=m["exclusive_group"], req=m["requires"], gate=m["gmp_gate"]))
app = {x["id"]: x for x in A["MS"]["list"]}
rows = []
for m in ML:
    a = app[m["id"]]
    rows.append((m["id"], m["crf"], a["crf"], m["npv"], a["npv"], m["mac"], a["mac"], m["co2"], a["co2"]))
out["measures"] = rows
def feasible(sel, budget):
    if sum(m["capex"] for m in sel) > budget + 1e-6: return False
    g = [m["excl"] for m in sel if m["excl"]]
    if len(g) != len(set(g)): return False
    ids = {m["id"] for m in sel}
    return all((not m["req"]) or m["req"] in ids for m in sel)
def brute(budget, obj, gates=("G0", "G1", "G2")):
    cand = [m for m in ML if m["gate"] in gates and (not m["req"] or any(x["id"] == m["req"] and x["gate"] in gates for x in ML))]
    best, bs, cnt = -1e30, None, 0
    for k in range(len(cand) + 1):
        for sel in itertools.combinations(cand, k):
            if not feasible(sel, budget): continue
            cnt += 1; npv = sum(m["npv"] for m in sel); co2 = sum(m["co2"] for m in sel)
            if obj == "co2" and npv < -1e-6: continue
            v = npv if obj == "npv" else co2 + 1e-9 * npv
            if v > best + 1e-9: best, bs = v, sel
    return sorted(m["id"] for m in bs), sum(m["npv"] for m in bs), sum(m["co2"] for m in bs), cnt
b = S["capex_budget_per_year"]
out["portfolio_npv"] = (brute(b, "npv"), A["MS"]["npvOpt"])
out["portfolio_co2"] = (brute(b, "co2"), A["MS"]["co2Opt"])
# ---------- Scope 1/2
mon = table("03_Monthly"); yrs = {}
for m in mon: yrs.setdefault(int(str(m["month"])[:4]), []).append(m)
sc = []
for y, ms in sorted(yrs.items()):
    e = sum(m["elec_kWh"] for m in ms) / 1000; g = sum(m["gas_MWh"] for m in ms); d = sum(m["diesel_L"] for m in ms)
    s1 = g * S["gas_EF_tCO2_per_MWh"] + d * S["diesel_EF_kgCO2_per_L"] / 1000; s2 = e * S["grid_EF_tCO2_per_MWh"]
    a = next(x for x in A["CB"]["rows"] if x["year"] == y)
    sc.append((y, s1, a["s1"], s2, a["s2"], s1 + s2, a["total"]))
out["scope"] = sc
base = sc[0][5]; tgt = base * (1 - S["target_reduction_%"] / 100)
out["target"] = (tgt, A["CB"]["target"])
# ---------- HVAC setback
prod = H["production_flag"] > 0; nonprod = (~prod).sum(); starts = int(((prod[1:]) & (~prod[:-1])).sum())
pNP = price[~prod].mean()
hv = {}
for ex in (3, 2, 1.7):
    tot = 0
    for z in table("08_HVAC_Zones"):
        if z["ACH_validated_at_rest"] is None: continue
        hours = max(0, nonprod - starts * z["recovery_time_h"])
        tot += z["fan_kW_design"] * (1 - (z["ACH_validated_at_rest"] / z["ACH_current_operation"]) ** ex) * hours
    hv[ex] = tot
out["hvac"] = {"py": hv, "app": {3: A.get("HV3", A["HV"]["tot"]["setKWh"]), 2: A["HV2"], 1.7: A["HV17"]}, "nonprod": (int(nonprod), A["HV"]["nonProd"]), "starts": (starts, A["HV"]["starts"]), "pNP": (pNP, A["HV"]["pNP"])}
json.dump(out, open("c_rest.json", "w"), indent=1, default=str)
print("pE", out["pE"])
print("measure  CRF(py/app)  NPV(py/app)  MAC(py/app)  co2(py/app)")
mx = 0
for r_ in rows:
    print(r_[0], *[f"{v:,.6g}" if v is not None else "None" for v in r_[1:]])
    for i in (1, 3, 5, 7):
        if r_[i] is not None: mx = max(mx, abs(r_[i] - r_[i + 1]) / max(1, abs(r_[i])))
print("max rel diff measures", mx)
print("portfolio NPV:", out["portfolio_npv"][0], "| app:", out["portfolio_npv"][1]["ids"], out["portfolio_npv"][1]["npv"])
print("portfolio CO2:", out["portfolio_co2"][0], "| app:", out["portfolio_co2"][1]["ids"], out["portfolio_co2"][1]["co2"])
for s in sc: print("scope", s)
print("target", out["target"]); print("hvac", out["hvac"])
