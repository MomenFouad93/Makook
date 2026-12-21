# UDI demo: build notes

**Utilities Decision Intelligence Engine.** This is an offline, deterministic replay and optimisation demo for the energy, water, gas, diesel and CO₂ of a pharmaceutical plant. It is a "Makkook for utilities": operations research plus engineering physics, with no AI involved. The same workbook always gives the same numbers.

## Files

| File | What it is |
|---|---|
| `UDI_Demo.html` | One self-contained file (~1 MB). It holds vanilla JS, hand-drawn SVG charts, its own XLSX reader and the embedded worked example. It makes no network calls and loads nothing external. Open it in Chrome or Edge. |
| `UDI_Input_Template_EXAMPLE.xlsx` | The input workbook, filled with the synthetic Cairo oral-solid-dose plant. It has 24 monthly rows (2024-01 to 2025-12) and 8,760 hourly rows (2025). Every sheet is labelled "EXAMPLE – synthetic data". |
| `UDI_Input_Template_BLANK.xlsx` | The same sheets, headers, units, dropdowns, notes and README with no data. The 01_Site keys are pre-listed. |
| `generate_example.py` | Regenerates both workbooks from seed 50001 and re-embeds the example JSON into `UDI_Demo.html`. It is deterministic: two runs produce byte-identical HTML. Needs only numpy and openpyxl. |
| `BUILD_NOTES.md` | This file. |

Workbook conventions:
- Row 1 holds the headers the app reads. Row 2 holds the units. Data starts in row 3.
- Columns after the first empty header cell are ignored. This is where the "where to extract this from" note sits on each sheet.
- `04_Hourly` has three optional columns: `chillers_on_actual`, `compressors_on_actual` and `boilers_on_actual` (for example `CH1+CH2`). They come from the BMS run-status points. The model needs them to replay what actually ran and to calibrate itself against it.
- `06_Compressors` has three optional columns: `startup_cost_EGP`, `min_up_h`, `min_down_h`. If they are blank or absent, the defaults are 0, 2 h and 1 h, so older workbooks still load. The example uses EGP 50, 2 h and 1 h.
- `01_Site` has the keys from the spec plus optional engineering keys with defaults: min ECWT, chiller derate, actual load-sharing rules, boiler cycling loss, %/bar, CHW set-point and reset flag, roof area, PV yield, RO feed and recovery, target % and year.

## What each module computes

### 1. Data health (VEE, P1)
- Row count, duplicate and missing timestamps, and out-of-order rows.
- Blank cells are filled by linear interpolation if the run is 6 h or shorter. Longer runs fail the check.
- Negative values are flagged.
- Spikes are values more than 3σ from the hour-of-week mean. The profile is split by `production_flag` (168 × 2 profiles) so that holidays are not flagged.
- Flat-lines are 6 or more identical values while `production_flag = 1`.
- Reconciliation compares Σ hourly `site_elec` with monthly `elec_kWh`: within ±2% passes, within ±5% warns.
- Spikes and flat-lines are flagged but not altered. Only blanks are estimated.
- The example has deliberate faults for the check to find: a 4 h wet-bulb gap, an 8 h frozen compressor meter and three EMS spikes.

### 2. Baseline (ISO 50006, P2/P3)
- Monthly OLS: `β = (XᵀX)⁻¹Xᵀy`. Electricity uses `[1, CDD18, production]`. Gas uses `[1, HDD18, production]`.
- Drivers with p ≥ 0.20 are dropped and the model is refitted. In the example, production is dropped from the gas model.
- Outputs: standard errors, t, two-sided p (Student-t through the regularised incomplete beta, own code), F and its p, R², adjusted R², CV(RMSE) = √(SSE/(n−p))/ȳ, NMBE = Σ(y−ŷ)/((n−p)ȳ).
- NMBE is 0 by construction in-sample.
- Gates:
  - DOE 50001 Ready: F p < 0.10; every driver p < 0.20; at least one p < 0.10; R² ≥ 0.50; at least 12 months.
  - LBNL M&V 2.0: R² > 0.7; CV(RMSE) < 25%; |NMBE| < 0.5%.
- The default fit is on the first 12 months, reported on the next 12.
- The tab also shows CUSUM and the EnPI ratio (Σactual / Σadjusted baseline).

### 3. Optimal dispatch and replay (the engine)
Physics:

| Equipment | Model |
|---|---|
| Chiller | `ECWT = max(min_ECWT, WB + approach)`. `f = 1 + coeff·(ECWT − ref)`. `CapA = Cap·(1 − derate·max(0, ECWT − ref))`. `P = (CapA/COP_ref)·(a + b·PLR + c·PLR²)·f` with `PLR = max(Q/CapA, min_PLR)`. This is the EnergyPlus EIR form, equal to `(Q/COP)·EIR(PLR)·f`. Below min PLR the unit false-loads and P stays at P(min). |
| Compressor, fixed speed | `P = unload + (full − unload)·Q/flow` |
| Compressor, VSD | `P = full·(a + b·max(Q/flow, min_frac))` |
| Pressure scenario | `P × (1 − 7%·Δbar)`. Leak flow (= leak fraction × mean production flow) scales with (p+1.013). |
| Boiler | `fuel = Q/η(PLR)`, with η linearly interpolated between the 25/50/75/100% points. Below turndown: `fuel = fuel_min·(L + (1−L)·Q/Q_min)` (cycling and standby). |

Optimisation:
- **Per hour, per combination.** The engine enumerates all 2ᵏ on/off sets that have enough derated capacity. If any chiller says Y (or the user forces it), it also enforces N+1: `Σ CapA − max CapA ≥ load`.
- **Load split.** The engine first checks each unit curve's convexity on a 1% grid.
  - If every curve is convex, it uses a marginal-cost greedy in 1% PLR steps, which is exact for convex curves. In the example the chillers and compressors are convex.
  - If any curve is not convex, it searches exhaustively on a 1% grid. The example boilers are not convex because efficiency rises with load.
- **Over the year.** A Viterbi dynamic programme adds start-up costs and minimum up/down times.
  - Each unit's state is (on, hours on ≤ UT) or (off, hours off ≤ DT). The chillers have 256 joint states.
  - The result is the global optimum of the unit-commitment MILP for this model at 1% PLR resolution. The UI labels it "Exact: enumeration + DP".
  - Compressors use the start-up cost and min up/down columns of `06_Compressors` in the same DP as the chillers (defaults 0 / 2 h / 1 h when blank).
- **Calibration.** The same model is run on the recorded on-sets with the site's actual load-sharing rule, which gives "modelled actual". This is compared with the measured column: CV(RMSE) and bias, with a warning above 15%.
- **Loss bridge.** Measured → model residual → modelled actual → gap per system → optimum. The pressure scenario is an optional extra step. Savings are always measured as modelled actual minus optimal, which removes model error.
- **Other outputs:** monthly table and stacked chart, a 24 h Gantt (actual vs optimal, PLR per cell, binding-constraint codes C/N/U/m/F), the top 20 gap hours with reasons, and a button that prices the N+1 policy with an exact re-run.

### 4. HVAC setback (GMP-constrained)
- `P_rest = P·(ACH_rest/ACH_op)ⁿ`.
- Setback hours = non-production hours − restarts × recovery time.
- Only zones with a validated at-rest ACH get a saving (gate G1). The others show "G2, 0 booked".
- The tab also shows the saving from running at the validated operational minimum.
- Shadow cost = `n·P·ACH_min^(n−1)/ACH_op^n·hours·price`, in EGP per ACH per year.
- The exponent can be set to 2 (the default since QA: conservative, equal to rule HVAC-02 typical), 3 (cube law, theoretical upper bound), 2.5 or 1.7. 1.7 reproduces the ISPE 2021 measured example: 50% flow → 30% power. This covers the static-pressure caveat.

### 5. Best-practice gaps (17 rules)
- The rules: CHW-01 kW/TR, CHW-02 CHW reset, CHW-03 tower approach/ECWT, CHW-04 staging, CA-01 leakage, CA-02 pressure, CA-03 specific power, CA-04 heat recovery, BLR-01 seasonal efficiency, BLR-02 low-load cycling, HVAC-01 ACH vs ISPE grade range, HVAC-02 setback, HVAC-04 simultaneous reheat, PRC-02 idle energy, PV-01, PW-02 RO recovery, ELEC-01 electrification check.
- Each rule shows: KPI, benchmark band, status, low/typical/high saving with its formula, money, CO₂, GMP gate and source link.
- Rule savings overlap and are a screening list, not additive.

### 6. Measures, MACC and portfolio
- `CRF = r(1+r)ⁿ/((1+r)ⁿ−1)`.
- `B = kWh·p_e + MWh·p_gas + m³·p_w − Δopex`. The shadow CO₂ price can optionally be added.
- `NPV = −capex + B/CRF`.
- `MAC = (CRF·capex + Δopex − Δenergy cost)/ΔtCO₂e`.
- p_e is the load-weighted tariff average from the hourly profile.
- MACC: bar width = tCO₂e/yr, bar height = EGP/t, colour = GMP gate, outlined bars are selected.
- Portfolio: exact 0/1 selection by depth-first branch-and-bound.
  - Constraints: budget, exclusive groups and `requires` links.
  - Options: a GMP-gate filter, maximise NPV, or the Pareto mode (maximise tCO₂e with NPV ≥ 0).
  - Each result is verified in the browser by enumerating all 2ⁿ subsets (for n ≤ 20). The tab shows "✓ proven optimal".

### 7. Carbon and targets
- `S1 = gas·EF_gas + diesel·EF_dsl`. `S2_LB = kWh·EF_grid`.
- Reported per calendar year, with intensity per production unit.
- The target path runs in a straight line from the base year to the target year. The default is −43% by 2030 and can be edited.
- Projection = latest year − dispatch optimum − selected portfolio, with the grid EF held constant.
- The pressure scenario is not added on top, because measure M05 already covers it.

### 8. Traceability log
- 57 headline figures, each with formula, inputs, source and a link to its tab (QA added total gap CO₂e, same-units gap per system, HVAC run-at-validated-minimum, carbon target and projection).
- CSV exports: the log and the 8,760 h dispatch.
- A one-page print report (A4 print CSS).
- The banner shows a **dataset ID**: an FNV-1a hash of every value read. The embedded JSON and the EXAMPLE.xlsx give the same ID (`1bcf10f7`).

## Example results (synthetic plant, 2025 replay, dataset `1bcf10f7`)

**Baseline, electricity** (fit 2024, report 2025):
- kWh = 501,607 + 310.3·CDD + 2,821·production (million tablets).
- SE 35,267 / 39.1 / 270.2; p = 1.8e-7 / 2.3e-5 / 2.5e-6.
- R² 0.928, adjusted R² 0.912, CV(RMSE) 1.58%, F 58.1 (p 7.2e-6). All 8 gates pass.
- EnPI 2025 = 0.979, i.e. 215,934 kWh (2.1%) below the adjusted baseline.

**Baseline, gas:**
- MWh = 341.8 + 0.833·HDD. Production was dropped at p ≥ 0.20.
- R² 0.891, CV 3.60%. EnPI 1.003.

**Calibration CV(RMSE):** chillers 4.3% (bias −1.5%), compressors 3.3% (−0.1%), boilers 3.2% (−1.0%).

**Optimal vs modelled actual, per year:**

| System | Gap | Gap % | Gap EGP/yr | tCO₂e/yr | Starts actual → optimal |
|---|---|---|---|---|---|
| Chiller plant | 138,970 kWh e | 9.7% | 357,151 | 57.1 | 616 → 245 |
| Compressed air | 129,293 kWh e | 19.0% | 332,312 | 53.1 | 263 → 570 |
| Boilers | 388,610 kWh gas (389 MWh) | 9.2% | 482,265 | 70.7 | 0 → 0 |
| **Total** | 268,263 kWh e + 389 MWh gas | **10.9% of utility-plant cost** | **1,171,727** | **181.0** | |

- Same units, better load split only (no change in which units run): chillers 3,530 kWh (EGP 9,107), compressed air 0, boilers 25,876 kWh gas (EGP 32,112). The rest of each gap comes from running fewer or different units. For the boilers this means taking B2 off hot standby; if the site requires a firing standby boiler, book only the EGP 32 k.
- Compressor starts: the optimum still starts compressors more often than the operators do (570 vs 263 a year, about 1.6 a day), because it switches C1 and the VSD unit C3 between production and night. With the EGP 50 start cost this is down from 1,316 a year. At EGP 200 per start with a 4 h minimum run, starts fall to 319 and the gap to 17.5%.
- Pressure reduction 7.5 → 6.5 bar (separate scenario): 66,427 kWh, EGP 170,833.
- An N+1 online-reserve policy for the chillers would cost EGP 332,948/yr (129,945 kWh).

**Best-practice rules** (selected): boiler seasonal efficiency 72.8% (GCV, cycling boilers); leakage 34%; CHW-02 CHW reset range 52–157 MWh/yr, which contains M03 (140 MWh).

**HVAC setback** (7 of 10 zones validated): 856,675 kWh/yr (EGP 2,194,951) at the default n = 2; 1,001,798 kWh/yr at n = 3 (upper bound); 790,009 kWh/yr at n = 1.7.

**Portfolio** (budget EGP 6 M, max NPV):
- Selected: M01, M03, M04, M05, M07, M09, M12, M14.
- Capex EGP 5.8 M, NPV EGP 14.42 M, 607.7 tCO₂e/yr.
- Branch-and-bound explored 31 nodes; exhaustive search covered 16,384 subsets (1,949 feasible) and gave the same set.
- Measure changes in QA round 2: M04 now saves 135 MWh/yr (was 190) and M06 80 MWh gas/yr (was 180). M06 now has a negative NPV (−EGP 143 k) and drops out. M01 (EC fans) replaces M02 (VSD), the alternative in the same exclusive group.
- Pareto mode (maximise CO₂ with NPV ≥ 0): M01, M03, M04, M05, M06, M07, M12, M14 → 623.1 t, NPV EGP 14.01 M.

**Carbon:**
- Scope 1+2: 5,160 t (2024: S1 834, S2 4,326) → 5,040 t (2025: S1 805, S2 4,235).
- The 2030 target (−43%) is 2,941 t. The optimum (−181 t) and the portfolio (−608 t) bring the projection to 4,251 t.
- The remaining gap of 1,310 t (only 38% of the required cut is closed) is mainly an electricity-sourcing decision (Scope 2 is 84% of the total).

## Independent cross-checks (all passed)
The scripts live in `/home/claude/udi-tests/` and are not part of the deliverable. `js_ref.js` runs the engine extracted from the delivered HTML. `crosscheck.py` re-implements each check in Python from EXAMPLE.xlsx.

### a) Regression (numpy + scipy.stats)
- β relative difference ≤ 7e-14. SE ≤ 5e-15. p ≤ 1e-17. R², F, p_F and CV are equal to 14+ digits.
- Probes of the JS Student-t and F CDFs match `scipy.stats` to about 1e-15.

### b) Unit commitment, 5 days (`scipy.optimize.milp`, HiGHS)
- The MILP is piecewise-linearised: 20 segments for chillers, exact lines for compressors, 41 breakpoints with segment-order binaries for the non-convex boilers.
- It includes binaries z/su/sd, start-up costs and min up/down. The initial state is free in both models.

| Day | Chillers JS vs MILP | Compressors | Boilers |
|---|---|---|---|
| 2025-01-15 (winter weekday) | −0.027% | 0.0000% (24/24 h; 1 start each) | +0.003% (24/24 h) |
| 2025-07-16 (summer production) | −0.016% | 0.0000% (24/24; 1 start each) | +0.003% (24/24) |
| 2025-04-18 (Friday, no production) | −0.028% | 0.0000% (24/24) | 0.000% (24/24) |
| 2025-03-03 (QA day) | −0.030% | 0.0000% (24/24; 2 starts each) | +0.005% (24/24) |
| 2025-08-25 (QA day) | −0.018% | 0.0000% (24/24; 3 starts each, was 7 before the start cost) | +0.004% (24/24) |

- Chiller commitments differ only in CH2 vs CH3, which are identical units (a tie).
- The start counts are equal.
- The small chiller differences come from the PWL chords slightly overestimating the convex curve. The boiler differences come from the 1% grid vs 41 breakpoints. Both are far below the 1–2% tolerance.

### c) Portfolio brute force
- All 2¹⁴ subsets were enumerated in Python with Python's own NPVs. Python's load-weighted price matches JS to 1e-15, and NPVs match to 3e-14.
- Python and JS chose identical sets in 4 cases: NPV with a 6 M budget, CO₂ Pareto, G0+G1 only, and a 3 M budget.

### UI test (playwright, google-chrome headless, file://)
- The example loads in about 1.2 s. The full 8,760 h replay takes about 0.9–1.1 s.
- All 8 tabs and all toggles, selects and inputs were exercised. That covers N+1 force/off and pricing, pressure, the day picker, the fan exponent, baseline period, objective, gate filter, shadow price, budget, target % and year, the trace links, both CSV downloads and both print buttons.
- Loading `UDI_Input_Template_EXAMPLE.xlsx` through the file input (own ZIP/inflate/XML reader, about 2.6 s) gives the same dataset ID and identical headline numbers on 15 of 15 compared quantities.
- Loading the BLANK template gives a clean, per-sheet validation error list (25 problems in 8 sheets). The previous data set stays on screen.
- "Reset to example" works.
- The phone viewport (390 px) renders.
- **Zero console errors or page errors.**

## Assumptions and known limits
- **The data are synthetic.** Prices were checked on the web in December 2026, but they still need replacing with the plant's real bills:
  - Gas: USD 6.75/MMBtu for "other industries" (Decree 1306/2026) × 53.9 EGP/USD → 1,241 EGP/MWh (GCV).
  - Diesel: 22.5 EGP/L from 10 Dec 2026.
  - The tariff (2.64 / 2.55 EGP/kWh, peak 17–22) comes from press reports, not the EgyptERA table.
  - Water at 25 EGP/m³ is an assumption.
  - The grid EF of 0.411 is the dated IFI 2019 value.
  - The gas EF is 0.182 tCO₂/MWh on a GCV basis (IPCC 56.1 t/TJ NCV × 3.6 × 0.90), so it matches the GCV gas meters, prices and boiler efficiencies (QA fix; it was 0.202 on an NCV basis). Verify it against the corporate GHG inventory.
- **"Exact" means exact for the stated model** at 1% PLR resolution. Hours are coupled only through the on/off state. Not modelled: thermal storage, ramp limits, the demand charge in the objective (it is computed ex post), chilled-water set-point and condenser-water reset as decision variables, pump and tower-fan power, and fan-power interactions in the HVAC setback.
- **The optimum assumes the measured hourly demand is fixed.** Load shifting and batch scheduling are not included.
- **The DP state space grows with the product of (UT+DT) per unit.** It is about 256 states for 4 chillers. Very long minimum times with 6 units would be slow. The app is limited to 6 chillers, 6 compressors and 5 boilers.
- **The modelled actual uses a declared load-sharing rule** (equal PLR or sequence). Without the `*_on_actual` columns, the gap is measured against metered data and includes model error. The app warns when this happens.
- **Rule and measure savings are screening estimates.** They overlap with each other and with the dispatch gap. The portfolio assumes additive savings except inside exclusive groups.
- **ISO 50006 / ASHRAE G14 details are simplified.** There is no auto-correlation correction, no out-of-sample NMBE and no change-point models. The DOE and LBNL gates are applied as published. G14 thresholds were not verified.
- **GMP gates are advisory labels.** Nothing in the demo writes to a BMS, and validated states are only read from the workbook.
- **Kept in the browser:** the XLSX reader handles standard Excel/openpyxl files (shared and inline strings, numbers, date serials). It does not handle ZIP64 or encrypted workbooks.

## QA changes (independent QA, 2026-12-21)
See `/home/claude/udi-qa/QA_REPORT.md`. Changed: gas EF to a GCV basis (0.182); HVAC default exponent 2; a "same-units gap" column and a hot-standby note on tab 3; mostly-empty hourly columns (> 50% blank) are rejected at load; NaN/Infinity guards in the rule KPIs and the calibration; a banner warning when a data-health check fails; 7 extra trace rows; phone layout fixes (no horizontal overflow at 390 px); chart tick labels (no duplicate "11M"); CHW-01 band text says the bands are plant-level. Sources edited: `/home/claude/udi-tests/engine.js`, `/home/claude/udi-tests/ui_template.html`, `generate_example.py`; rebuilt with `/home/claude/udi-tests/assemble.py` (deterministic).

## QA round 2 (plausibility fixes, 2026-12-21)
- **Compressors:** optional columns `startup_cost_EGP`, `min_up_h` and `min_down_h` were added to `06_Compressors` in the template, the BLANK file and the engine parser. They default to 0 / 2 / 1 when blank, so old workbooks still load. The DP uses them exactly as it does for chillers. The example uses EGP 50, 2 h and 1 h, so optimal starts fall from 1,316 to 570 a year (263 actual). The compressed-air gap moves from 19.4% to 19.0%.
- **Boilers:** the example efficiencies are now typical non-economised steam values on GCV. B1: 0.80 / 0.83 / 0.84 / 0.83 at 25 / 50 / 75 / 100% load; B2: 0.76 / 0.80 / 0.82 / 0.81. Measured gas rises to 4.28 GWh, seasonal efficiency is 72.8%, and the boiler gap is 9.2%.
- **Measures:** M04 now saves 135 MWh/yr (≈ 2.3 m³/min of leakage cut × 6.7 kW/(m³/min) × 8,760 h). M06 now saves 80 MWh gas/yr (≈ 2% of B1 gas). M03 stays at 140 MWh, inside the 52–157 MWh range of rule CHW-02.
- **Console:** the handled "not an .xlsx" error is no longer written to the console (QA D12). The user still sees the message.
- **Tests rerun on the final build** (MD5 `d98a0de0…`, deterministic):
  - Builder UI test: 0 console errors and 0 page errors. EXAMPLE.xlsx equals the embedded example on 15/15 quantities (dataset `1bcf10f7`). BLANK is rejected cleanly (25 problems in 8 sheets).
  - QA `t_func.py`: 93/93 checks pass, including zero network requests and zero console errors. `t_broken.py`: all 15 broken workbooks are handled cleanly.
  - QA `c_baseline` (≤ 4e-14 relative, apart from NMBE ≈ 1e-14 vs 1e-16, which is noise around 0), `c_milp` (3 Mar and 25 Aug: 0.0000%, same starts), `c_year` (modelled actual exact; DP − static bound = +0.5% / +1.0% / 0%) and `c_rest` (measures 3e-14; portfolio, Scope 1+2 and HVAC identical) all pass.
  - Builder cross-checks: regression ≤ 7e-14; MILP on 5 days within 0.03%; portfolio brute force identical in 4 cases.
  - QA script adaptations: `indep.py` now reads the compressor start/min-up columns. `t_extract.py` / `c_rest.py` now request n = 3 explicitly, because the default exponent became 2 in round 1.
