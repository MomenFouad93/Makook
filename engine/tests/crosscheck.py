"""Independent cross-checks of UDI_Demo.html results (reads the EXAMPLE workbook with openpyxl, re-implements in Python).
(a) baseline OLS with numpy + scipy.stats p-values; (b) unit commitment for 3 days with scipy.optimize.milp (HiGHS)
on a piecewise-linearised model; (c) portfolio by brute force."""
import json, itertools, datetime as dt, math
import numpy as np
from openpyxl import load_workbook
from scipy import stats
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix

JS = json.load(open("/home/claude/udi-tests/js_ref.json"))
wb = load_workbook("/home/claude/udi-demo/UDI_Input_Template_EXAMPLE.xlsx", data_only=True)
def sheet(name):
    ws = wb[name]; rows = list(ws.iter_rows(values_only=True)); hdr = []
    for h in rows[0]:
        if h is None: break
        hdr.append(h)
    return [dict(zip(hdr, r[:len(hdr)])) for r in rows[2:] if any(v is not None for v in r[:len(hdr)])]
site = {r["key"]: r["value"] for r in sheet("01_Site")}
mon = sheet("03_Monthly"); hrs = sheet("04_Hourly")
out = {}

# ---------------------------------------------------------------- (a) regression
def ols(y, X):
    X = np.column_stack([np.ones(len(y))] + X); beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    n, k = X.shape; res = y - X @ beta; sse = res @ res; sst = ((y - y.mean()) ** 2).sum(); s2 = sse / (n - k)
    se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X))); t = beta / se; p = 2 * stats.t.sf(np.abs(t), n - k)
    F = ((sst - sse) / (k - 1)) / s2; pF = stats.f.sf(F, k - 1, n - k)
    return dict(beta=beta, se=se, p=p, R2=1 - sse / sst, F=F, pF=pF, cv=math.sqrt(s2) / y.mean())
base = mon[:12]
e = ols(np.array([r["elec_kWh"] for r in base], float), [np.array([r["CDD_18"] for r in base], float), np.array([r["production_units"] for r in base], float)])
g = ols(np.array([r["gas_MWh"] for r in base], float), [np.array([r["HDD_18"] for r in base], float)])
reg = {}
for name, py, js in (("elec", e, JS["baseline"]["elec"]), ("gas", g, JS["baseline"]["gas"])):
    reg[name] = dict(max_rel_beta=float(np.max(np.abs((py["beta"] - np.array(js["beta"])) / py["beta"]))),
                     max_rel_se=float(np.max(np.abs((py["se"] - np.array(js["se"])) / py["se"]))),
                     max_abs_p=float(np.max(np.abs(py["p"] - np.array(js["p"])))), R2_py=py["R2"], R2_js=js["R2"],
                     F_py=py["F"], F_js=js["F"], pF_py=py["pF"], pF_js=js["pF"], cv_py=py["cv"], cv_js=js["cvrmse"], beta_py=py["beta"].tolist())
reg["t_cdf_probes"] = [[t, df, pjs, float(2 * stats.t.sf(t, df))] for t, df, pjs in JS["probes"]]
reg["f_cdf_probes"] = [[F, a, c, pjs, float(stats.f.sf(F, a, c))] for F, a, c, pjs in JS["fprobes"]]
out["a_regression"] = reg

# ---------------------------------------------------------------- (b) MILP unit commitment
tariff = [r for r in sheet("02_Tariff") if r["period_name"] != "demand_charge"]
def price(ts):
    dow = (ts.weekday() + 1) % 7   # Sun=0
    for r in tariff:
        if r["weekdays"] in ("All", None) and r["start_hour"] <= ts.hour < r["end_hour"]:
            return r["price_per_kWh"]
    return tariff[-1]["price_per_kWh"]
CH = sheet("05_Chillers"); CP = sheet("06_Compressors"); BL = sheet("07_Boilers")
minE, der, L = site["min_ECWT_C"], site["chiller_cap_derate_per_K"], site["boiler_cycling_loss"]
gas_kwh = site["gas_price_per_MWh"] / 1000
SEG = 20

def chiller_units(day_rows):
    units = []
    for c in CH:
        hrs_p = []
        for r in day_rows:
            ecwt = max(minE, r["outdoor_WB_C"] + c["approach_tower_K"]); f = 1 + c["cond_temp_coeff_per_K"] * (ecwt - c["ref_ECWT_C"])
            capA = c["capacity_kWth"] * (1 - der * max(0, ecwt - c["ref_ECWT_C"])); K = capA / c["COP_ref"] * f
            P = lambda Q, capA=capA, K=K: K * (c["eir_plr_a"] + c["eir_plr_b"] * max(Q / capA, c["min_PLR"]) + c["eir_plr_c"] * max(Q / capA, c["min_PLR"]) ** 2)
            qmin = c["min_PLR"] * capA; bp = [0, qmin] + [qmin + (capA - qmin) * s / SEG for s in range(1, SEG + 1)]
            hrs_p.append(dict(bp=bp, F=[P(x) for x in bp]))
        units.append(dict(id=c["id"], up=c["min_up_h"], down=c["min_down_h"], su=c["startup_cost_EGP"], hours=hrs_p, convex=True))
    return units
def compressor_units(day_rows):
    units = []
    for c in CP:
        if c["type"] == "VSD":
            q0 = c["vsd_min_flow_frac"] * c["rated_flow_m3min"]; bp = [0, q0, c["rated_flow_m3min"]]
            Fv = lambda Q, c=c: c["full_load_kW"] * (c["vsd_curve_a"] + c["vsd_curve_b"] * max(Q / c["rated_flow_m3min"], c["vsd_min_flow_frac"]))
        else:
            bp = [0, c["rated_flow_m3min"]]; Fv = lambda Q, c=c: c["unload_kW"] + (c["full_load_kW"] - c["unload_kW"]) * Q / c["rated_flow_m3min"]
        units.append(dict(id=c["id"], up=int(c.get("min_up_h") or 2), down=int(c.get("min_down_h") or 1), su=c.get("startup_cost_EGP") or 0, hours=[dict(bp=bp, F=[Fv(x) for x in bp]) for _ in day_rows], convex=True))
    return units
def boiler_eff(b, plr):
    pts = [(0.25, b["eff_25"]), (0.5, b["eff_50"]), (0.75, b["eff_75"]), (1.0, b["eff_100"])]
    if plr <= 0.25: return pts[0][1]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if plr <= x1: return y0 + (y1 - y0) * (plr - x0) / (x1 - x0)
    return pts[-1][1]
def boiler_units(day_rows):
    units = []
    for b in BL:
        cap, mn = b["capacity_kWth"], b["min_load_frac"]; qmin = mn * cap; fmin = qmin / boiler_eff(b, mn)
        Fb = lambda Q: Q / boiler_eff(b, Q / cap) if Q >= qmin else fmin * (L + (1 - L) * Q / qmin)
        bp = [0, qmin] + [qmin + (cap - qmin) * s / 40 for s in range(1, 41)]
        units.append(dict(id=b["id"], up=2, down=1, su=b["startup_cost_EGP"], hours=[dict(bp=bp, F=[Fb(x) for x in bp]) for _ in day_rows], convex=False))
    return units

def solve_uc(units, demand, prices):
    """MILP: min Σ price_t·P_ut + Σ su·cost. Incremental piecewise-linear P_u,t(Q); binaries z, su, sd (+ segment-order binaries if non-convex)."""
    T = len(demand); idx = {}; nv = 0
    def var(key):
        nonlocal nv; idx[key] = nv; nv += 1; return nv - 1
    c_obj, lb, ub, integ = [], [], [], []
    def add(key, cost, lo, hi, isint):
        var(key); c_obj.append(cost); lb.append(lo); ub.append(hi); integ.append(1 if isint else 0)
    for u, U in enumerate(units):
        for t in range(T):
            h = U["hours"][t]; add(("z", u, t), prices[t] * h["F"][0], 0, 1, True)
            if t > 0: add(("su", u, t), U["su"], 0, 1, True); add(("sd", u, t), 0, 0, 1, True)
            for s in range(1, len(h["bp"])):
                ln = h["bp"][s] - h["bp"][s - 1]; slope = (h["F"][s] - h["F"][s - 1]) / ln if ln > 0 else 0
                add(("d", u, t, s), prices[t] * slope, 0, ln, False)
                if not U["convex"]: add(("w", u, t, s), 0, 0, 1, True)
    rows = []; lo = []; hi = []
    def con(coefs, a, b): rows.append(coefs); lo.append(a); hi.append(b)
    for t in range(T):
        con({idx[("d", u, t, s)]: 1 for u, U in enumerate(units) for s in range(1, len(U["hours"][t]["bp"]))}, demand[t], demand[t])
    for u, U in enumerate(units):
        for t in range(T):
            h = U["hours"][t]; S = len(h["bp"]) - 1
            for s in range(1, S + 1):
                ln = h["bp"][s] - h["bp"][s - 1]
                if U["convex"]:
                    con({idx[("d", u, t, s)]: 1, idx[("z", u, t)]: -ln}, -np.inf, 0)
                else:
                    con({idx[("d", u, t, s)]: 1, idx[("w", u, t, s)]: -ln}, -np.inf, 0)
                    if s < S: con({idx[("d", u, t, s)]: 1, idx[("w", u, t, s + 1)]: -ln}, 0, np.inf)
                    con({idx[("w", u, t, s)]: 1, (idx[("w", u, t, s - 1)] if s > 1 else idx[("z", u, t)]): -1}, -np.inf, 0)
            if t > 0:
                con({idx[("z", u, t)]: 1, idx[("z", u, t - 1)]: -1, idx[("su", u, t)]: -1, idx[("sd", u, t)]: 1}, 0, 0)
                con({idx[("su", u, t)]: 1, idx[("sd", u, t)]: 1}, -np.inf, 1)
                cu = {idx[("su", u, tt)]: 1 for tt in range(max(1, t - U["up"] + 1), t + 1)}; cu[idx[("z", u, t)]] = cu.get(idx[("z", u, t)], 0) - 1; con(cu, -np.inf, 0)
                cd = {idx[("sd", u, tt)]: 1 for tt in range(max(1, t - U["down"] + 1), t + 1)}; cd[idx[("z", u, t)]] = 1; con(cd, -np.inf, 1)
    A = lil_matrix((len(rows), nv))
    for i, r in enumerate(rows):
        for j, v in r.items(): A[i, j] = v
    res = milp(c=np.array(c_obj), constraints=LinearConstraint(A.tocsr(), np.array(lo), np.array(hi)), integrality=np.array(integ),
               bounds=Bounds(np.array(lb), np.array(ub)), options={"mip_rel_gap": 1e-7, "time_limit": 120})
    x = res.x; masks = []
    for t in range(T):
        masks.append("+".join(U["id"] for u, U in enumerate(units) if x[idx[("z", u, t)]] > 0.5))
    starts = sum(int(round(x[idx[("su", u, t)]])) for u in range(len(units)) for t in range(1, T))
    return dict(status=res.status, msg=res.message, obj=float(res.fun), masks=masks, starts=starts, nvars=nv, ncons=len(rows))

import sys
DAYS = sys.argv[1:] or ["2025-01-15", "2025-07-16", "2025-04-18"]
mil = {}
for day in DAYS:
    d0 = dt.datetime.fromisoformat(day); day_rows = [r for r in hrs if d0 <= r["timestamp"] < d0 + dt.timedelta(days=1)]
    assert len(day_rows) == 24 and all(r["outdoor_WB_C"] is not None for r in day_rows)
    pr = [price(r["timestamp"]) for r in day_rows]
    cases = {"chillers": (chiller_units(day_rows), [r["cooling_load_kWth"] for r in day_rows], pr),
             "compressors": (compressor_units(day_rows), [r["air_demand_m3min"] for r in day_rows], pr),
             "boilers": (boiler_units(day_rows), [r["heat_load_kWth"] for r in day_rows], [gas_kwh] * 24)}
    mil[day] = {}
    for k, (units, dem, p) in cases.items():
        r = solve_uc(units, dem, p); j = JS["days"][day][k]
        same_hours = sum(a == b for a, b in zip(r["masks"], j["masks"]))
        mil[day][k] = dict(milp_obj=r["obj"], js_obj=j["objective"], diff_pct=100 * (j["objective"] - r["obj"]) / r["obj"],
                           same_commitment_hours=same_hours, milp_starts=r["starts"], js_starts=j["starts"], status=r["msg"], size=f'{r["nvars"]} vars / {r["ncons"]} cons',
                           diff_hours=[(h, a, b) for h, (a, b) in enumerate(zip(r["masks"], j["masks"])) if a != b][:6])
out["b_milp"] = mil

# ---------------------------------------------------------------- (c) portfolio brute force (own NPV computation)
site_kwh = np.array([r["site_elec_kWe_actual"] for r in hrs], float)
pr_all = np.array([price(r["timestamp"]) for r in hrs]); pE = float((site_kwh * pr_all).sum() / site_kwh.sum())
r_ = site["discount_rate_%"] / 100
meas = sheet("09_Measures"); items = []
for m in meas:
    n = m["life_yrs"]; ann = ((1 + r_) ** n - 1) / (r_ * (1 + r_) ** n)
    kwh, gas, w, opex = (m["annual_elec_kWh_saved"] or 0), (m["annual_gas_MWh_saved"] or 0), (m["annual_water_m3_saved"] or 0), (m["annual_opex_change"] or 0)
    ben = kwh * pE + gas * site["gas_price_per_MWh"] + w * site["water_price_per_m3"] - opex
    items.append(dict(id=m["measure_id"], capex=m["capex"], npv=-m["capex"] + ben * ann, co2=kwh * site["grid_EF_tCO2_per_MWh"] / 1000 + gas * site["gas_EF_tCO2_per_MWh"],
                      gate=m["gmp_gate"], excl=m["exclusive_group"], req=m["requires"]))
def brute(budget, obj="npv", maxgate="G2"):
    rank = {"G0": 0, "G1": 1, "G2": 2}; cand = [i for i in items if rank[i["gate"]] <= rank[maxgate]]
    cand = [i for i in cand if not i["req"] or any(c["id"] == i["req"] for c in cand)]
    best, bs, feas = -1e18, None, 0
    for bits in itertools.product([0, 1], repeat=len(cand)):
        sel = [c for c, b in zip(cand, bits) if b]
        if sum(c["capex"] for c in sel) > budget: continue
        groups = [c["excl"] for c in sel if c["excl"]]
        if len(groups) != len(set(groups)): continue
        ids = {c["id"] for c in sel}
        if any(c["req"] and c["req"] not in ids for c in sel): continue
        feas += 1; npv = sum(c["npv"] for c in sel); co2 = sum(c["co2"] for c in sel)
        if obj == "co2" and npv < 0: continue
        v = npv if obj == "npv" else co2 + 1e-9 * npv
        if v > best: best, bs = v, sorted(ids)
    return bs, best, feas, 2 ** len(cand)
B = site["capex_budget_per_year"]
pf = {"pE_py": pE, "pE_js": JS["portfolio"]["pE"],
      "max_rel_npv_diff": max(abs(a["npv"] - b[1]) / abs(a["npv"]) for a, b in zip(items, JS["portfolio"]["npv"]))}
for label, args, jsids in (("npv_6M", (B, "npv"), JS["portfolio"]["npvOpt"]), ("co2_6M", (B, "co2"), JS["portfolio"]["co2Opt"]),
                           ("npv_G1only", (B, "npv", "G1"), JS["portfolioG1"]), ("npv_3M", (3e6, "npv"), JS["portfolio3M"])):
    ids, val, feas, tot = brute(*args)
    pf[label] = dict(python=ids, js=sorted(jsids), match=ids == sorted(jsids), value=val, feasible=feas, subsets=tot)
pf["bb_nodes_js"] = JS["portfolio"]["nodes"]
out["c_portfolio"] = pf
print(json.dumps(out, indent=1, default=float))
json.dump(out, open("/home/claude/udi-tests/crosscheck_result.json", "w"), indent=1, default=float)
