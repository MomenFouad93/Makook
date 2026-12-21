"""Year-level independent checks: modelled actual (declared load-sharing rule on recorded on-sets), calibration,
and a static hour-by-hour optimum (no start-up cost / min up-down) = LOWER BOUND for the app's DP optimum."""
import json, itertools, numpy as np
from indep import site, hourly, units, tariff_price
A = json.load(open("/home/claude/udi-qa/app_state.json"))
S, CH, CP, BL = units(); H = hourly(); n = len(H["ts"])
price = np.array([tariff_price(t) for t in H["ts"]]); gasP = S["gas_price_per_MWh"] / 1000
wb = H["outdoor_WB_C"]
out = {}

def modelled_actual(kind):
    U = {"ch": CH, "cp": CP, "bl": BL}[kind]; on = H[{"ch": "chillers_on_actual", "cp": "compressors_on_actual", "bl": "boilers_on_actual"}[kind]]
    D = {"ch": H["cooling_load_kWth"], "cp": H["air_demand_m3min"], "bl": H["heat_load_kWth"]}[kind]
    split = {"ch": S["chiller_actual_split"], "cp": S["compressor_actual_split"], "bl": S["boiler_actual_split"]}[kind]
    P = np.zeros(n); ids = {u.id: i for i, u in enumerate(U)}
    for t in range(n):
        L = [ids[x] for x in on[t]]
        caps = [U[u].capA(wb[t]) if kind == "ch" else U[u].cap for u in L]
        if split == "sequence":
            rem = D[t]; q = []
            for c in caps: x = min(rem, c); q.append(x); rem -= x
        else:
            plr = min(1, D[t] / sum(caps)); q = [plr * c for c in caps]
        P[t] = sum(float(U[u].P(np.array(qq), np.array(wb[t])) if kind == "ch" else U[u].P(np.array(qq))) for u, qq in zip(L, q))
    return P

def static_opt(kind):
    """Least-cost on-set and split per hour, no inter-hour coupling (lower bound of the UC optimum)."""
    U = {"ch": CH, "cp": CP, "bl": BL}[kind]; k = len(U)
    D = {"ch": H["cooling_load_kWth"], "cp": H["air_demand_m3min"], "bl": H["heat_load_kWth"]}[kind]
    best = np.full(n, np.inf)
    G = 400  # fine grid resolution per unit (0.25 %)
    for r in range(1, k + 1):
        for sub in itertools.combinations(range(k), r):
            if kind == "ch":
                caps = np.stack([U[u].capA(wb) for u in sub], 1)              # n x r
                curve = lambda j, Q: U[sub[j]].P(Q, wb if Q.ndim == 1 else wb[:, None])
            else:
                caps = np.tile([U[u].cap for u in sub], (n, 1))
                curve = lambda j, Q: U[sub[j]].P(Q)
            feas = caps.sum(1) >= D - 1e-9
            if r == 1:
                cost = curve(0, np.minimum(D, caps[:, 0]))
            else:
                # convex units (ch, cp): exact via bisection on the common marginal cost (lambda) using fine-grid marginal tables
                # boilers (non-convex, r == 2): exhaustive fine grid on q1
                if kind == "bl":
                    g = np.linspace(0, 1, G + 1)[None, :] * caps[:, :1]           # n x G+1
                    q2 = D[:, None] - g
                    ok = (q2 >= -1e-9) & (q2 <= caps[:, 1:2] + 1e-9)
                    c = curve(0, g) + curve(1, np.clip(q2, 0, None)); c[~ok] = np.inf
                    cost = c.min(1)
                else:
                    # greedy on a 0.25% grid is exact for convex PWL; implement via marginal tables
                    gq = np.linspace(0, 1, G + 1)
                    rem = D.copy(); tot = np.zeros(n)
                    tables = []
                    for j in range(r):
                        Qg = gq[None, :] * caps[:, j:j + 1]
                        Pg = curve(j, Qg)
                        tables.append((Qg, Pg))
                    # marginal cost segments
                    segs_m = np.concatenate([np.diff(Pg, axis=1) / np.maximum(np.diff(Qg, axis=1), 1e-12) for Qg, Pg in tables], 1)
                    segs_w = np.concatenate([np.diff(Qg, axis=1) for Qg, Pg in tables], 1)
                    base = sum(Pg[:, 0] for Qg, Pg in tables)
                    order = np.argsort(segs_m, 1, kind="stable")
                    m_sorted = np.take_along_axis(segs_m, order, 1); w_sorted = np.take_along_axis(segs_w, order, 1)
                    cw = np.cumsum(w_sorted, 1); prevw = cw - w_sorted
                    take = np.clip(D[:, None] - prevw, 0, w_sorted)
                    cost = base + (take * m_sorted).sum(1)
            cost = np.where(feas, cost, np.inf)
            best = np.minimum(best, cost)
    return best

for kind, key, pr in [("ch", "chiller_plant_kWe_actual", price), ("cp", "compressor_kWe_actual", price), ("bl", "boiler_gas_kWh_actual", np.full(n, gasP))]:
    ma = modelled_actual(kind); so = static_opt(kind)
    meas = H[key]; app = A["D"][kind]
    appA = np.array(app["actP"]); appO = np.array(app["optTot"]); appS = np.array(app["staticP"])
    cal_cv = np.sqrt(((ma - meas) ** 2).mean()) / meas.mean(); bias = (ma.sum() - meas.sum()) / meas.sum()
    r = dict(
        modelled_actual_kwh_py=ma.sum(), modelled_actual_kwh_app=appA.sum(), max_hour_absdiff_modelled_actual=float(np.abs(ma - appA).max()),
        calib_cv_py=cal_cv, calib_cv_app=app["calib"]["cvrmse"], bias_py=bias, bias_app=app["calib"]["bias"],
        static_opt_kwh_py=so.sum(), static_opt_kwh_app=appS.sum(), dp_opt_kwh_app=appO.sum(),
        static_opt_cost_py=(so * pr).sum(), dp_opt_cost_app=(appO * pr).sum() + app["suCost"],
        gap_kwh_app=app["tot"]["gapKWh"], gap_pct_app=app["tot"]["gapPct"],
        gap_kwh_vs_static_py=ma.sum() - so.sum(), gap_pct_vs_static_py=(ma.sum() - so.sum()) / ma.sum(),
        dp_minus_static_pct=(appO.sum() - so.sum()) / so.sum(),
        hours_app_dp_below_py_static=int((appO < so - 1e-6 * np.maximum(1, so)).sum()),
        worst_hour_app_dp_below_py_static=float((so - appO).max()),
        starts_opt_app=app["starts"], starts_act_app=app["actStarts"])
    out[kind] = r
    print(f"\n== {kind}")
    for k_, v in r.items(): print(f"  {k_:36s} {v:,.6g}" if isinstance(v, (float, int)) else f"  {k_}: {v}")
json.dump(out, open("/home/claude/udi-qa/c_year.json", "w"), indent=1)
