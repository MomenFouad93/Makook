"""Independent 24-h unit-commitment MILP (scipy.optimize.milp / HiGHS) for chillers, compressors and boilers on days
NOT used by the builder (2025-03-03, 2025-08-25). Inputs re-derived from the EXAMPLE workbook in Python.
Formulation: binaries z (on), su (start), sd (stop); min up/down; start-up cost; free initial state.
 - chillers: convex PWL epigraph (P >= a_i z + b_i Q for 100 chords on a 1% PLR grid, incl. the false-load flat part)
 - compressors: exact linear (fixed) / convex 2-piece (VSD)
 - boilers (non-convex): multiple-choice PWL with 1 binary per 1% segment.
"""
import json, numpy as np, datetime as dt
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix
from indep import site, hourly, units, tariff_price

A = json.load(open("/home/claude/udi-qa/app_state.json"))
S, CH, CP, BL = units(); H = hourly()
ts = H["ts"]; gasP = S["gas_price_per_MWh"] / 1000
NSEG = 100

def solve(kind, t0, T=24):
    hrs = range(t0, t0 + T)
    if kind == "ch":
        U = CH; D = np.array([H["cooling_load_kWth"][t] for t in hrs]); wb = np.array([H["outdoor_WB_C"][t] for t in hrs])
        price = np.array([tariff_price(ts[t]) for t in hrs])
        caps = np.array([[u.capA(wb[i]) for u in U] for i in range(T)])
    elif kind == "cp":
        U = CP; D = np.array([H["air_demand_m3min"][t] for t in hrs]); price = np.array([tariff_price(ts[t]) for t in hrs])
        caps = np.array([[u.cap for u in U] for i in range(T)])
    else:
        U = BL; D = np.array([H["heat_load_kWth"][t] for t in hrs]); price = np.full(T, gasP)
        caps = np.array([[u.cap for u in U] for i in range(T)])
    k = len(U)
    # variable layout per (t,u): z, su, sd, Q, P, [boiler: y_s (NSEG), x_s (NSEG)]
    nb = 5 + (2 * NSEG if kind == "bl" else 0)
    idx = lambda t, u, j: (t * k + u) * nb + j
    nv = T * k * nb
    c = np.zeros(nv); integ = np.zeros(nv); lb = np.zeros(nv); ub = np.full(nv, np.inf)
    rows = []  # (dict col->coef, lo, hi)
    for t in range(T):
        for u, un in enumerate(U):
            z, su, sd, Q, P = (idx(t, u, j) for j in range(5))
            for v in (z, su, sd): integ[v] = 1; ub[v] = 1
            c[P] = price[t]; c[su] = un.su
            cap = caps[t, u]
            rows.append(({Q: 1, z: -cap}, -np.inf, 0))           # Q <= cap z
            if kind == "ch":
                g = np.linspace(0, cap, NSEG + 1); Pg = un.P(g, np.array([H["outdoor_WB_C"][t0 + t]]).repeat(len(g)))
                for i in range(NSEG):
                    b_ = (Pg[i + 1] - Pg[i]) / (g[i + 1] - g[i]); a_ = Pg[i] - b_ * g[i]
                    rows.append(({P: 1, z: -a_, Q: -b_}, 0, np.inf))  # P >= a z + b Q
            elif kind == "cp":
                if un.type == "VSD":
                    rows.append(({P: 1, z: -un.full * (un.va + un.vb * un.vmin)}, 0, np.inf))
                    rows.append(({P: 1, z: -un.full * un.va, Q: -un.full * un.vb / un.flow}, 0, np.inf))
                else:
                    rows.append(({P: 1, z: -un.unload, Q: -(un.full - un.unload) / un.flow}, 0, np.inf))
            else:
                g = np.linspace(0, cap, NSEG + 1); Pg = un.P(g)
                ys = [idx(t, u, 5 + s) for s in range(NSEG)]; xs = [idx(t, u, 5 + NSEG + s) for s in range(NSEG)]
                d = {z: -1}; d.update({y: 1 for y in ys}); rows.append((d, 0, 0))              # sum y = z
                d = {Q: -1}; d.update({x: 1 for x in xs}); rows.append((d, 0, 0))              # Q = sum x
                d = {P: -1}
                for s in range(NSEG):
                    integ[ys[s]] = 1; ub[ys[s]] = 1
                    b_ = (Pg[s + 1] - Pg[s]) / (g[s + 1] - g[s]); a_ = Pg[s] - b_ * g[s]
                    d[ys[s]] = d.get(ys[s], 0) + a_; d[xs[s]] = b_
                    rows.append(({xs[s]: 1, ys[s]: -g[s]}, 0, np.inf)); rows.append(({xs[s]: 1, ys[s]: -g[s + 1]}, -np.inf, 0))
                rows.append((d, 0, 0))                                                          # P = sum(a y + b x)
            if t > 0:
                rows.append(({su: 1, sd: -1, z: -1, idx(t - 1, u, 0): 1}, 0, 0))               # su - sd = z_t - z_{t-1}
            else:
                rows.append(({su: 1}, 0, 0)); rows.append(({sd: 1}, 0, 0))                      # free initial state, no start cost at t0
            # min up: sum_{tau=t-UT+1..t} su <= z_t ; min down: sum sd <= 1 - z_t
            d = {z: -1}
            for tau in range(max(1, t - un.up + 1), t + 1): d[idx(tau, u, 1)] = d.get(idx(tau, u, 1), 0) + 1
            rows.append((d, -np.inf, 0))
            d = {z: 1}
            for tau in range(max(1, t - un.down + 1), t + 1): d[idx(tau, u, 2)] = d.get(idx(tau, u, 2), 0) + 1
            rows.append((d, -np.inf, 1))
        rows.append(({idx(t, u, 3): 1 for u in range(k)}, D[t], D[t]))                          # demand balance
    Am = lil_matrix((len(rows), nv)); lo = np.zeros(len(rows)); hi = np.zeros(len(rows))
    for r, (d, a, b) in enumerate(rows):
        for col, v in d.items(): Am[r, col] = v
        lo[r] = a; hi[r] = b
    res = milp(c, constraints=LinearConstraint(Am.tocsr(), lo, hi), integrality=integ, bounds=Bounds(lb, ub),
               options={"mip_rel_gap": 1e-7, "time_limit": 600, "disp": False})
    x = res.x
    out = {"status": res.status, "msg": res.message, "obj": res.fun, "hours": []}
    for t in range(T):
        on = [U[u].id for u in range(k) if x[idx(t, u, 0)] > 0.5]
        Ps = [x[idx(t, u, 4)] for u in range(k)]
        # re-evaluate exact (non-PWL) power for the chosen loads
        if kind == "ch": Pe = sum(U[u].P(np.array(x[idx(t, u, 3)]), np.array(H["outdoor_WB_C"][t0 + t])) for u in range(k) if x[idx(t, u, 0)] > 0.5)
        else: Pe = sum(float(U[u].P(np.array(x[idx(t, u, 3)]))) for u in range(k) if x[idx(t, u, 0)] > 0.5)
        out["hours"].append({"on": "+".join(on), "P_pwl": sum(Ps), "P_exact": float(Pe), "price": float(price[t]), "D": float(D[t])})
    out["kwh_exact"] = sum(h["P_exact"] for h in out["hours"]); out["cost_exact"] = sum(h["P_exact"] * h["price"] for h in out["hours"])
    out["starts"] = int(round(sum(x[idx(t, u, 1)] for t in range(1, T) for u in range(k))))
    out["su_cost"] = sum(x[idx(t, u, 1)] * U[u].su for t in range(1, T) for u in range(k))
    return out

if __name__ == "__main__":
    RES = {}
    names = {"ch": "chillers", "cp": "compressors", "bl": "boilers"}
    for day in ["2025-03-03", "2025-08-25"]:
        t0 = next(i for i, x in enumerate(ts) if x.strftime("%Y-%m-%d") == day)
        assert t0 == A["win"][day]["t0"], (t0, A["win"][day]["t0"])
        RES[day] = {}
        for kind in ["ch", "cp", "bl"]:
            m = solve(kind, t0)
            w = A["win"][day][names[kind]]                      # app engine re-run on the same 24 h window (free initial state)
            y = A["D"][kind]                                     # app full-year path, sliced to the day
            yr_kwh = sum(y["optTot"][t0:t0 + 24]); pr = [A["price"][t] if kind != "bl" else gasP for t in range(t0, t0 + 24)]
            yr_cost = sum(y["optTot"][t] * pr[t - t0] for t in range(t0, t0 + 24))
            app_obj = w["cost"] + w["suCost"]; milp_obj = m["cost_exact"] + m["su_cost"]
            same_on = sum(1 for t in range(24) if set(m["hours"][t]["on"].split("+")) - {""} == set(w["ids"][t].split("+")) - {""})
            # per-hour comparison vs. app window
            dh = [abs(m["hours"][t]["P_exact"] - w["optTot"][t]) / max(1e-9, m["hours"][t]["P_exact"]) for t in range(24)]
            RES[day][kind] = dict(milp_status=m["msg"], milp_obj_pwl=m["obj"], milp_obj_exact=milp_obj, app_window_obj=app_obj,
                                  rel_diff_obj=(app_obj - milp_obj) / milp_obj, milp_kwh=m["kwh_exact"], app_window_kwh=w["kwh"],
                                  app_year_slice_kwh=yr_kwh, app_year_slice_cost=yr_cost, same_commitment_hours=same_on,
                                  milp_starts=m["starts"], app_starts=w["starts"], max_hour_rel_diff=max(dh),
                                  milp_on=[h["on"] for h in m["hours"]], app_on=w["ids"], milp_P=[round(h["P_exact"], 2) for h in m["hours"]],
                                  app_P=[round(v, 2) for v in w["optTot"]], D=[round(h["D"], 2) for h in m["hours"]])
            r = RES[day][kind]
            print(f"{day} {kind}: MILP {milp_obj:,.1f} EGP vs app(window) {app_obj:,.1f}  diff {100*r['rel_diff_obj']:+.4f}%  "
                  f"kWh {r['milp_kwh']:,.1f} vs {r['app_window_kwh']:,.1f}; same on-set {same_on}/24; starts {m['starts']} vs {w['starts']}; "
                  f"max hourly diff {100*max(dh):.3f}%; year-path slice kWh {yr_kwh:,.1f}")
    json.dump(RES, open("/home/claude/udi-qa/c_milp.json", "w"), indent=1)
