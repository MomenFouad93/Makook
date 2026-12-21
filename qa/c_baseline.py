import json, numpy as np
from scipy import stats
from indep import table
A = json.load(open("app_state.json"))
M = table("03_Monthly"); M.sort(key=lambda r: r["month"])
fit = M[:12]
def ols(y, Xcols):
    X = np.column_stack([np.ones(len(y))] + Xcols); n, k = X.shape
    beta, *_ = np.linalg.lstsq(X, y, rcond=None); yhat = X @ beta; e = y - yhat
    SSE = e @ e; SST = ((y - y.mean()) ** 2).sum(); s2 = SSE / (n - k)
    cov = s2 * np.linalg.inv(X.T @ X); se = np.sqrt(np.diag(cov)); t = beta / se; p = 2 * stats.t.sf(abs(t), n - k)
    R2 = 1 - SSE / SST; F = ((SST - SSE) / (k - 1)) / s2; pF = stats.f.sf(F, k - 1, n - k)
    return dict(beta=beta, se=se, p=p, R2=R2, adjR2=1 - (1 - R2) * (n - 1) / (n - k), F=F, pF=pF, cv=np.sqrt(s2) / y.mean(), nmbe=e.sum() / ((n - k) * y.mean()), n=n)
def gates(o):
    pv = o["p"][1:]
    return [o["pF"] < 0.10, all(pv < 0.20), any(pv < 0.10), o["R2"] >= 0.5, o["n"] >= 12, o["R2"] > 0.7, o["cv"] < 0.25, abs(o["nmbe"]) < 0.005]
col = lambda rows, k: np.array([float(r[k]) for r in rows])
res = {}
e = ols(col(fit, "elec_kWh"), [col(fit, "CDD_18"), col(fit, "production_units")])
g = ols(col(fit, "gas_MWh"), [col(fit, "HDD_18"), col(fit, "production_units")])
g_dropped = [d for d, pp in zip(["HDD_18", "production_units"], g["p"][1:]) if pp >= 0.2]
g2 = ols(col(fit, "gas_MWh"), [col(fit, "HDD_18")]) if g_dropped == ["production_units"] else g
rows = []
for name, mine, app in [("elec", e, A["B"]["elec"]), ("gas", g2, A["B"]["gas"])]:
    for k_m, k_a in [("beta", "beta"), ("se", "se"), ("p", "p")]:
        for i, (a, b) in enumerate(zip(mine[k_m], app[k_a])):
            rows.append((name, f"{k_m}[{i}]", float(a), float(b), abs(a - b) / max(abs(a), 1e-300)))
    for k_m, k_a in [("R2", "R2"), ("adjR2", "adjR2"), ("F", "F"), ("pF", "pF"), ("cv", "cvrmse"), ("nmbe", "nmbe")]:
        rows.append((name, k_m, float(mine[k_m]), float(app[k_a]), abs(mine[k_m] - app[k_a]) / max(abs(mine[k_m]), 1e-12)))
    gm = gates(mine); ga = [x[2] for x in app["gates"]]
    rows.append((name, "gates pass/fail", str(gm), str(ga), 0.0 if gm == ga else 1.0))
# reporting period EnPI
rep = M[12:24]
for name, o, key, Xk in [("elec", e, "elec_kWh", ["CDD_18", "production_units"]), ("gas", g2, "gas_MWh", ["HDD_18"])]:
    pred = sum(o["beta"][0] + sum(o["beta"][j + 1] * float(r[x]) for j, x in enumerate(Xk)) for r in rep); act = sum(float(r[key]) for r in rep)
    app = A["B"][name]["report"]
    rows.append((name, "EnPI 2025", act / pred, app["enpi"], abs(act / pred - app["enpi"])))
    rows.append((name, "savings vs adjusted", pred - act, app["savings"], abs(pred - act - app["savings"]) / abs(pred - act)))
print("gas dropped:", g_dropped, "app note:", A["B"]["gas"]["note"])
print(f"{'model':5} {'quantity':16} {'python':>18} {'app':>18} {'rel.diff':>10}")
for r in rows:
    if isinstance(r[2], str): print(f"{r[0]:5} {r[1]:16} {r[2]:>18} {r[3]:>18} {r[4]:10.1e}")
    else: print(f"{r[0]:5} {r[1]:16} {r[2]:18.6g} {r[3]:18.6g} {r[4]:10.1e}")
print("MAX REL DIFF", max(r[4] for r in rows))
json.dump(rows, open("c_baseline.json", "w"))
