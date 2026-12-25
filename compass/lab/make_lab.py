"""Compass test lab: five workbooks with PLANTED problems and an independent answer key.

Run:  python compass/lab/make_lab.py     (then python compass/src/build.py)
Tests 1-4 are one plant under one weather and production year; only one thing changes per test (controlled experiment).
Test 5 is a different, larger plant with everything mixed.
The answer key is computed here in Python (grid search over every combination), not by the app.
"""
import datetime as dt, itertools, json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'engine')); sys.dont_write_bytecode = True
import generate_example as G

E, GAS = 2.55, 1.241                      # EGP/kWh (EgyptERA Apr 2026, medium voltage, other users) ; EGP/kWh gas GCV
TARIFF = [("all day", 0, 24, "All", E, None, "EgyptERA tariff effective April 2026, medium voltage, other users: 255 Pt/kWh, one rate all day (egyptera.org/en/TarrifApril2026.aspx)"),
          ("demand_charge", None, None, None, None, 0, "No demand charge in the published EgyptERA table")]
ZONES0 = [(z[0], z[1], z[2], z[3], z[4], z[5], None, z[7], z[8], z[9]) for z in G.ZONES]   # no validated at-rest state

A = dict(  # plant A (tests 1-4)
    ch=[("CH1", 1100, 5.8, 0.08, 0.32, 0.60, 0.15, 0.022, 29.4, 3.5, 250, 3, 1, "N"),
        ("CH2", 1100, 5.2, 0.15, 0.40, 0.45, 0.25, 0.025, 29.4, 4.0, 250, 3, 1, "N"),
        ("CH3", 750, 4.9, 0.17, 0.43, 0.40, 0.25, 0.025, 29.4, 4.0, 200, 3, 1, "N")],
    cp=[("C1", "Fixed", 12.0, 71, 21, None, None, None, 7.0, 7.0, 0.10, 50, 2, 1),
        ("C2", "VSD", 13.0, 78, None, 0.25, 0.10, 0.90, 7.0, 7.0, 0.10, 50, 2, 1),
        ("C3", "Fixed", 12.0, 77, 25, None, None, None, 7.0, 7.0, 0.10, 50, 2, 1)],
    bl=[("B1", 1200, .83, .84, .83, .80, .20, 400), ("B2", 900, .81, .82, .80, .76, .30, 350)])
B = dict(ch=G.CHILLERS, cp=[c[:8] + (7.8, 6.5, 0.28) + c[11:] for c in G.COMPRESSORS], bl=G.BOILERS)

# ------------------------------------------------------------------ physics (vectorised, same published formulas as the notes)
def pch(c, Q, wb):
    e = np.maximum(23, wb + c[9]); f = 1 + c[7] * (e - c[8]); cap = c[1] * (1 - .01 * np.maximum(0, e - c[8]))
    p = np.maximum(Q / cap, c[6]); return cap / c[2] * (c[3] + c[4] * p + c[5] * p * p) * f
def cch(c, wb): return c[1] * (1 - .01 * np.maximum(0, np.maximum(23, wb + c[9]) - c[8]))
def pcp(c, Q, wb): return c[4] + (c[3] - c[4]) * np.minimum(1, Q / c[2]) if c[1] == "Fixed" else c[3] * (c[6] + c[7] * np.maximum(Q / c[2], c[5]))
def ccp(c, wb): return np.full_like(wb, c[2])
def pbl(b, Q, wb):
    q0 = b[6] * b[1]; eff = lambda r: np.interp(r, [.25, .5, .75, 1], [b[5], b[4], b[3], b[2]])
    f0 = q0 / eff(b[6]); return np.where(Q >= q0, np.maximum(Q, 1e-9) / eff(Q / b[1]), f0 * (.15 + .85 * Q / q0))
def cbl(b, wb): return np.full_like(wb, float(b[1]))
SYS = dict(ch=(pch, cch), cp=(pcp, ccp), bl=(pbl, cbl))

def combos(k, U, D, wb):
    """Least power of every on/off combination for every hour (1 % grid on all units but the last). inf = cannot carry the load."""
    P, C = SYS[k]; out = {}
    for r in range(1, len(U) + 1):
        for s in itertools.combinations(range(len(U)), r):
            best = np.full(len(D), np.inf); caps = [C(U[u], wb) for u in s]
            for g in itertools.product(np.arange(0, 1.0001, .01 if r <= 2 else .02), repeat=r - 1):
                left = D.copy(); tot = np.zeros(len(D))
                for x, u, c in zip(g, s, caps): tot += P(U[u], x * c, wb); left = left - x * c
                ok = (left >= -1e-9) & (left <= caps[-1] + 1e-9)
                if ok.any(): best = np.where(ok, np.minimum(best, tot + P(U[s[-1]], np.maximum(left, 0), wb)), best)
            out[s] = best
    return out
def split(k, U, s, D, wb, how):
    P, C = SYS[k]; caps = [C(U[u], wb) for u in s]; rem = D.copy(); tot = 0
    for u, c in zip(s, caps):
        q = np.minimum(rem, c) if how == "sequence" else c * np.minimum(1, D / sum(caps)); rem = rem - q; tot = tot + P(U[u], q, wb)
    return tot
def careful(tab, D, k, U, wb, how):
    """A good shift team: keeps the running units until they cannot carry the load or cost > 3 % more than the best; holds 3 h."""
    ks = list(tab); T = np.array([split(k, U, s, D, wb, how) for s in ks]); capm = np.array([sum(SYS[k][1](U[u], wb) for u in s) for s in ks])
    T[capm < D] = np.inf; cur = int(np.argmin(T[:, 0])); held = 0; pick = []
    for t in range(len(D)):
        b = int(np.argmin(T[:, t])); held += 1
        if T[cur, t] == np.inf or (held >= 3 and T[cur, t] > 1.03 * T[b, t]): cur, held = b, 0
        pick.append(ks[cur])
    return pick

def make(no, name, plant, seed, zones, ops, faults=False, press=False):
    rng = np.random.default_rng(seed); s24 = G.simulate_year(2024, rng, 1.03); s = G.simulate_year(2025, rng, 1.0)
    wb, n = s["WB"].astype(float), len(s["ts"]); D = dict(ch=s["cool"].astype(float), cp=s["air"].astype(float), bl=s["heat"].astype(float))
    other = s["true_site"] - s["chkw"] - s["cpkw"]; how = dict(ch="equal_PLR", cp="sequence", bl="equal_PLR"); kw, on, key, tabs = {}, {}, {}, {}
    for k in ("ch", "cp", "bl"):
        U = plant[k]; tab = tabs[k] = combos(k, U, D[k], wb); low = np.min(list(tab.values()), axis=0)
        pk = careful(tab, D[k], k, U, wb, how[k]) if ops[k] == "good" else [ops[k](s["prod"][t], D[k][t], s["month"][t], (s["doy"][t] + 3) // 7) for t in range(n)]
        p = np.empty(n)
        for c in set(pk):
            i = np.array([x == c for x in pk]); p[i] = split(k, U, c, D[k][i], wb[i], how[k])
            assert (sum(SYS[k][1](U[u], wb[i]) for u in c) >= D[k][i] - 1e-6).all(), (no, k, c)
        kw[k], on[k] = p, ["+".join(U[u][0] for u in c) for c in pk]
        pr = GAS if k == "bl" else E; key[k] = dict(egp=float((p - low).sum() * pr), actual=float(p.sum() * pr), low=float(low.sum() * pr))
    if press:                                                       # lower header pressure: power -7 %/bar, leakage ~ absolute pressure
        U = plant["cp"]; pc, pm = U[0][8], U[0][9]; leak = U[0][10] * D["cp"][s["prod"] > 0].mean(); D2 = np.maximum(0, D["cp"] - leak * (1 - (pm + 1.013) / (pc + 1.013)))
        key["pressure"] = float((np.min(list(tabs["cp"].values()), axis=0).sum() - (1 - .07 * (pc - pm)) * np.min(list(combos("cp", U, D2, wb).values()), axis=0).sum()) * E)
    noise = {k: 1 + b + a * G.ar1(rng, n, .7) for k, b, a in (("ch", .010, .03), ("cp", 0, .03), ("bl", .01, .03))}
    m = {k: kw[k] * noise[k] for k in kw}; site = other + m["ch"] + m["cp"]
    s.update(chkw=m["ch"], cpkw=m["cp"], gas=m["bl"], true_site=site)
    monthly = G.monthly_from_sim(s24, 2024, rng, {}) + G.monthly_from_sim(s, 2025, rng, {7: 900})
    cool, chm, cpm, sm = D["ch"].astype(object), np.round(m["ch"], 1), np.round(m["cp"], 1), np.round(site, 1); fl = []
    if faults:
        at = lambda mo, d, h: s["ts"].index(dt.datetime(2025, mo, d, h))
        chm = np.round(chm * .75, 1); cool[at(5, 20, 3):at(5, 20, 13)] = None; i = at(3, 11, 7); cpm[i:i + 14] = cpm[i]
        for x in ((2, 12), (6, 17), (10, 20)): sm[at(*x, 11)] += 2400
        monthly[12 + 8][1] = round(monthly[12 + 8][1] * 1.3)
        fl = ["ct", "gap", "frozen", "spike", "bill"]
    hourly = [[t, float(s["DB"][i]), float(wb[i]), int(s["prod"][i]), cool[i], float(chm[i]), float(D["cp"][i]), float(cpm[i]), float(D["bl"][i]), float(round(m["bl"][i], 1)), float(sm[i]), on["ch"][i], on["cp"][i], on["bl"][i]] for i, t in enumerate(s["ts"])]
    site_rows = [[k, v, u, note.replace("Sphera / group EHS", "Group EHS")] for (k, v, u, note, _r) in G.SITE_KEYS]
    for r in site_rows:
        if r[0] == "site_name": r[1] = name
        if r[0] == "tariff_version": r[1] = "EgyptERA-2026-04 MV"
        if r[0] == "chw_reset_enabled": r[1] = "Y" if no < 5 else "N"
    G.EXAMPLE_LABEL = "TEST %d \u2013 synthetic data, invented plant" % no
    G.README_LINES = [("Utility Compass test lab: " + name, "title"), ("", None), ("WHAT THIS IS", "h"),
        ("Invented plant, realistic numbers. Weather follows Cairo monthly averages; loads, efficiencies and meter noise are typical engineering values, not measurements from any real site.", None),
        ("HOW TO USE IT", "h"), ("Load it in the Compass, tab Lab, and compare what the system finds with the planted answer. Then change any number here, save, load again and see what changes.", None),
        ("The planted answer was computed separately in Python by trying every combination of units for every hour (compass/lab/make_lab.py).", None)]
    f = "Test%d.xlsx" % no
    G.write_workbook(os.path.join(HERE, f), True, {"01_Site": site_rows, "02_Tariff": [list(r) for r in TARIFF], "03_Monthly": monthly, "04_Hourly": hourly,
        "05_Chillers": [list(x) for x in plant["ch"]], "06_Compressors": [list(x) for x in plant["cp"]], "07_Boilers": [list(x) for x in plant["bl"]], "08_HVAC_Zones": [list(z) for z in zones], "09_Measures": [list(x) for x in G.MEASURES]})
    print(f, {k: round(v["egp"]) if isinstance(v, dict) else round(v) for k, v in key.items()}, {k: "%.1f%%" % (100 * key[k]["egp"] / key[k]["actual"]) for k in ("ch", "cp", "bl")}, "%.0f kB" % (os.path.getsize(os.path.join(HERE, f)) / 1e3))
    return dict(no=no, file=f, key=key, faults=fl)

good = dict(ch="good", cp="good", bl="good")
def extra(prod, D, mo, wk):                                         # one chiller more than needed, all year; weekly lead rotation
    n = 1 if D < .85 * 1100 else 2 if D < .85 * 1850 else 3
    n = min(3, n + 1); return (0, 1, 2) if n == 3 else ((0, 1) if wk % 2 else (0, 2) if D < 1700 else (0, 1))
def fixed(prod, D, mo, wk): return (0,) if D <= 12 else (0, 2)        # both fixed-speed units run, the VSD is kept as standby
b = {c[0]: i for i, c in enumerate(B["ch"])}; bc = {c[0]: i for i, c in enumerate(B["cp"])}
opsB = dict(ch=lambda p, D, m, w: tuple(sorted(b[x] for x in G.actual_chillers_on(D, p, w, m))), cp=lambda p, D, m, w: tuple(bc[x] for x in G.actual_compressors_on(D, p)), bl=lambda p, D, m, w: (0, 1))
if __name__ == "__main__":
    R = [make(1, "Test 1 - well-run plant", A, 71, ZONES0, good), make(2, "Test 2 - one chiller too many", A, 71, ZONES0, dict(good, ch=extra)),
         make(3, "Test 3 - compressed air", dict(A, cp=[c[:8] + (7.8, 6.5, 0.30) + c[11:] for c in A["cp"]]), 71, ZONES0, dict(good, cp=fixed), press=True),
         make(4, "Test 4 - bad data", A, 71, ZONES0, dict(good, ch=extra), faults=True), make(5, "Test 5 - large plant, everything mixed", B, 505, G.ZONES, opsB, press=True)]
    json.dump(R, open(os.path.join(HERE, "answers.json"), "w"), indent=1)
