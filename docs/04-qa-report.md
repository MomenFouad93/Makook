# UDI demo: independent QA report

**Scope:** `/home/claude/udi-demo/`
- `UDI_Demo.html`
- `UDI_Input_Template_EXAMPLE.xlsx` and `UDI_Input_Template_BLANK.xlsx`
- `generate_example.py`
- `BUILD_NOTES.md`

**Method:** I did not use any of the builder's scripts or JSON. Every check was re-implemented in `/home/claude/udi-qa/`:
- Python with numpy, scipy 1.18 / HiGHS and openpyxl.
- Playwright driving headless Chrome over `file://`.
- Recalculations read only `UDI_Input_Template_EXAMPLE.xlsx`.

**Date:** 2026-12-21

## Verdict: Ready with caveats

**What holds up:**
- **The engine is correct.** Each of the following matched my own independent implementation to machine precision, or to the exact same optimum:
  - the regression and statistics;
  - the 24 h unit-commitment optimum on two unseen days (checked with a HiGHS MILP);
  - the modelled actual;
  - the annual lower bound;
  - NPV, MAC and CRF;
  - the brute-force portfolio;
  - Scope 1 and 2;
  - the HVAC setback.
- **It works fully offline.** Opening it over `file://` makes zero network requests and raises zero page errors.

**What I fixed:**
- Edge-case robustness: an empty column or a degenerate flag produced Infinity or NaN, and in one case a wrong saving.
- Phone layout.
- One units inconsistency: the gas emission factor was on an NCV basis while gas is metered and priced on GCV.
- Three points of engineering credibility:
  - the boiler gap is mostly a hot-standby policy question;
  - the HVAC headline used the cube-law upper bound;
  - CHW-01 compared a chillers-only figure against plant-level bands.

**Remaining caveats:**
- These are plausibility notes on synthetic inputs (P2, P6–P10 below).
- The prices and emission factors still need the plant's real bills and inventory, as BUILD_NOTES already states.

## 1. Test matrix

| # | Check | Result |
|---|---|---|
| F1 | Opens from `file://` and computes the embedded example | PASS. Loads in 1.1 s; replay shows 0.8–0.9 s; `UDI.dispatch` 8,760 h takes 0.96–1.56 s |
| F2 | Network requests to any http(s) host | PASS: 0 page requests. Chrome's own background calls to accounts.google.com are browser-level, not the page |
| F3 | Page errors | PASS: 0 |
| F4 | Console errors or warnings | 1, accepted. A deliberately invalid file logs `console.error` for an error that is handled. The user sees a clean message |
| F5 | All 8 nav tabs clicked; no NaN / Infinity / undefined in any tab's text | PASS, for the embedded example, the loaded xlsx, and 7 broken workbooks that load |
| F6 | All 25 "Show calculation" `<details>` blocks open | PASS |
| F7 | Every control exercised: baseline period, N+1 (workbook/force/off), pressure toggle, "Price the N+1 policy", day picker (4 dates incl. 1 Jan and 31 Dec), fan exponent (4 values), objective, gate filter (3), budget (0, 3 M, 100 M, empty, 6 M), shadow price, target % (0/43/100), target year (2024/2025/2030/2050) | PASS. No NaN, no errors |
| F8 | All 57 trace "open ›" links switch to the right tab | PASS |
| F9 | 3 CSV downloads (results ×2, hourly) | PASS. 58 rows × 10 columns and 8,761 rows × 17 columns; equal widths, no NaN cells |
| F10 | Print report (`page.pdf`, A4, print CSS) | PASS. 1 page, sensible layout (`print_report.pdf`, `pr-1.png`) |
| F11 | EXAMPLE.xlsx loaded via the file input equals the embedded example | PASS. Same dataset ID `0553c8a5`; all 57 traced values identical |
| F12 | BLANK.xlsx | PASS. Clear list of 25 problems in 8 sheets; the previous data stays on screen |
| F13 | Broken workbooks (15) | PASS after fixes. Details in §3 |
| F14 | 1366×768, no horizontal overflow on any tab | PASS |
| F15 | 390×844 phone | FAIL → fixed. Baseline overflowed by 49 px and HVAC by 107 px. Now 0 on all 8 tabs. Wide tables scroll inside their own container |
| F16 | "Worked example – synthetic data" banner visible | PASS. Shown on screen, in the print header and on every workbook sheet |
| F17 | Units on labels | PASS. KPIs and table headers carry kWh, kWh gas (GCV), MWh, EGP/yr, tCO₂e/yr, kW/(m³/min) and similar |
| T1 | Each headline figure has formula, inputs and source | PASS with minor gaps. 7 rows added (§4) |
| T2 | Source links | PASS. 26 distinct https URLs, all well formed, all `target=_blank` (format only; network is off) |
| C1 | OLS: β, SE, p, R², adjusted R², F, p_F, CV(RMSE), NMBE, gates, EnPI | PASS. Maximum relative difference 9e-13. NMBE is about 0 by construction |
| C2 | MILP (HiGHS) vs app on 2025-03-03 and 2025-08-25, 3 systems | PASS. Objective difference 0.0000%; hourly maximum difference 0.000%; same starts |
| C3 | Modelled actual, calibration and annual static lower bound | PASS. Modelled actual matches exactly; the DP optimum is ≥ the lower bound (+0.0–0.5%, from start-up and min up/down) |
| C4 | CRF, NPV, MAC, CO₂ per measure; portfolio by brute force (2¹⁴) | PASS. Difference ≤ 3e-14; identical sets in NPV and Pareto modes |
| C5 | Scope 1 and 2 by year; target | PASS. Exact |
| C6 | HVAC setback for n = 3, 2 and 1.7 | PASS. Exact |
| E1–E11 | Engineering plausibility | See §5 |

## 2. Defects

| ID | Severity | Defect and repro | Fixed | How |
|---|---|---|---|---|
| D1 | **Medium** (wrong number) | An empty `cooling_load_kWth` column was silently interpolated to 0. CHW-01 then showed "Infinity kW/TR" and booked the **whole chiller kWh as a saving**; CHW-04 showed "NaN%". Repro: `broken/b11_blank_cooling_column.xlsx` | Y | `buildModel` now rejects any hourly numeric column that is more than 50% blank, with a plain message |
| D2 | Medium | NaN or Infinity appeared in rule KPIs and the trace when `production_flag` was all 1 or all 0, cooling was all 0, or boiler gas was all 0. Affected: CA-01, CA-02 high, CA-03, PRC-02, CHW-01, CHW-04, BLR-01, ELEC-01, and boiler calibration CV = Infinity. Repro: `b12`–`b15` | Y | Guarded ratios. Text now reads "n/a", status "n/a", saving 0. Calibration is n/a when the measured sum is 0 |
| D3 | Medium (units) | The gas EF of 0.202 t/MWh was on an NCV basis, but gas is billed and metered in GCV and the boiler efficiencies are GCV. Scope 1 gas was overstated by about 11% | Y | `01_Site` changed to 0.182 t/MWh GCV (56.1 t/TJ × 3.6 × 0.90 NCV/GCV; DESNZ gross-CV 0.183). Fixed in `generate_example.py` |
| D4 | Medium (credibility) | The HVAC tab headline used n = 3, the cube-law upper bound: 1,001,798 kWh/yr. Rule HVAC-02 on tab 5 gives 856,675 kWh/yr (n = 2) for the same lever, so two headlines disagreed | Y | Default exponent is now 2. Values 3, 2.5 and 1.7 remain selectable |
| D5 | Medium (credibility) | The boiler gap (10.9%, EGP 546 k) is **about 91% from taking B2 off hot standby**. With both boilers kept on and only the split optimised, the gap is 39,849 kWh (1.0%). Nothing said this. A pharma plant manager would object, because a firing standby boiler is a common GMP steam-security policy | Y | Tab 3 has a new "Same-units gap" column (chillers EGP 9,107, air 0, boilers EGP 49,453), a note on hot standby / N+1, and trace rows `D-*-split` |
| D6 | Low (UX) | Results were shown with no warning when a data-health check failed | Y | The banner now shows "⚠ N data-health check(s) FAILED – see tab 01" |
| D7 | Low | Phone overflow at 390 px: Baseline (a grid child with `min-width:auto`) and HVAC (a long `<select>`) | Y | CSS: `.grid2>*{min-width:0}`, `.ctl select{max-width:100%}`, labels wrap |
| D8 | Low | Waterfall y-axis printed "11M" twice (10.75 M and 11.0 M) | Y | `shortNum` uses 1 decimal below 100 M |
| D9 | Low | CHW-01 graded a chillers-only kW/TR against plant-level bands, which flatters it ("excellent") | Y | The band text now says the bands are plant-level (incl. pumps and towers), so this KPI reads optimistic |
| D10 | Low | Traceability gaps: total gap CO₂e, HVAC "run at validated minimum", carbon target and projection had no trace row | Y | Added `D-tco2`, `D-ch/cp/bl-split`, `H-minop`, `C-target`, `C-proj` (50 → 57 rows) |
| D11 | Low | The new dispatch-table column pushed "Starts" off screen at 1366 px | Y | `#dispTable` headers wrap. Table fits (1048 / 1048 px) |
| D12 | Cosmetic | `console.error` logged when a non-xlsx file is chosen | N | The error is handled and the UI message is clean. Kept for debugging |

**Where the fixes were made:**
- Source files: `/home/claude/udi-tests/engine.js`, `/home/claude/udi-tests/ui_template.html`, `/home/claude/udi-demo/generate_example.py`.
- Rebuilt with `/home/claude/udi-tests/assemble.py`. The build is deterministic: two runs give the same MD5.
- `BUILD_NOTES.md` has been updated with the changed numbers and a "QA changes" section.
- The original files are backed up in `/home/claude/udi-qa/backup_udi-demo_orig/`.

**Dataset ID:** `17ffb327` → `0553c8a5`. Only 01_Site changed: the gas EF and its unit note.

## 3. Broken-workbook handling (final build)

| File | Fault | App behaviour |
|---|---|---|
| b1 | Column `air_demand_m3min` renamed | Rejected: "Missing column header(s) … Expected: …" |
| b2 | Text in `elec_kWh` (monthly) and `cooling_load_kWth` (hourly) | Rejected: "2024-03: 'elec_kWh' is not a number", "Row 102: … not a number" |
| b3 | Duplicated timestamp | Loads. VEE: **FAIL** duplicate 1, WARN missing 1; banner ⚠ |
| b4 | Negative cooling and air values | Loads. VEE: **FAIL** negatives (2 columns) and spike flags; banner ⚠ |
| b5 | 10 h blank run in `compressor_kWe_actual` | Loads. VEE: **FAIL** "10 cells, longest 10 h" (estimated, flagged) |
| b6 | 10 hourly rows removed | Loads. VEE: WARN row count 8,750, WARN 10 missing timestamps |
| b7 | b3 + b4 + b5 + b6 combined | Loads. Every fault is reported; no NaN anywhere |
| b8 | Unknown id `CH9`; text COP | Rejected: "unknown equipment id(s) CH9", "CH1: 'cop' must be a number" |
| b9 | Not a ZIP | Rejected: "This file is not an .xlsx …" |
| b10 | Only 2 weeks of hourly data | Rejected: "Only 336 hourly rows: at least 4 weeks needed" |
| b11 | Cooling column completely empty | **Was:** Infinity and a bogus saving. **Now:** rejected, "completely empty" |
| b12–b15 | Flag all 1 / all 0, cooling all 0, gas all 0 | **Was:** NaN / Infinity. **Now:** loads, shows "n/a", banner ⚠ where VEE fails |

## 4. Recalculation comparisons

### 4.1 Baseline (fit 2024, report 2025)

| Model | Quantity | Python (numpy/scipy) | App | Relative difference |
|---|---|---|---|---|
| Elec | β0 / β_CDD / β_prod | 501,607 / 310.335 / 2,821.43 | same | ≤ 7e-14 |
| Elec | SE | 35,266.8 / 39.07 / 270.15 | same | ≤ 5e-15 |
| Elec | p | 1.79e-7 / 2.35e-5 / 2.49e-6 | same | ≤ 5e-13 |
| Elec | R² / adj. R² / F / p_F | 0.9281 / 0.9121 / 58.10 / 7.16e-6 | same | ≤ 5e-15 |
| Elec | CV(RMSE) / NMBE | 1.582% / ≈0 | same / ≈0 | numerical noise |
| Elec | EnPI 2025 / savings | 0.97948 / 215,934 kWh | same | 2e-14 |
| Gas | Production dropped (p ≥ 0.20), refit on HDD | β 324.72, 0.7887 | same | ≤ 7e-16 |
| Gas | R² / CV / EnPI | 0.8907 / 3.593% / 1.00297 | same | ≤ 4e-16 |
| Both | DOE 50001 Ready (5) + LBNL (3) gates | all pass | all pass | identical |

### 4.2 Unit commitment on days the builder did not use

The MILP has: binaries for on / start / stop, start-up cost, min up/down, and a free initial state.
- Chillers: convex PWL (1% chords, including false-loading below min PLR).
- Compressors: exact linear.
- Boilers (non-convex): one binary per 1% segment.

| Day | System | MILP EGP | App (same 24 h window) | Difference | Same on-set | Starts (MILP / app) |
|---|---|---|---|---|---|---|
| 2025-03-03 | Chillers | 7,387.8 | 7,387.8 | 0.0000% | 11/24 * | 1 / 1 |
| 2025-03-03 | Compressors | 4,205.2 | 4,205.2 | 0.0000% | 24/24 | 2 / 2 |
| 2025-03-03 | Boilers | 13,095.2 | 13,095.2 | 0.0000% | 24/24 | 0 / 0 |
| 2025-08-25 | Chillers | 15,415.5 | 15,415.5 | 0.0000% | 15/24 * | 1 / 1 |
| 2025-08-25 | Compressors | 4,704.0 | 4,704.0 | 0.0000% | 24/24 | 7 / 7 |
| 2025-08-25 | Boilers | 13,467.6 | 13,467.6 | 0.0000% | 24/24 | 0 / 0 |

\* Every chiller mismatch is a CH2 ↔ CH3 swap. The two units are identical (a tie), and the hourly kWe is identical.

The app's full-year path, sliced to these days, gives the same kWh as the window run.

### 4.3 Year level: modelled actual and lower bound

The lower bound is a static hour-by-hour optimum, computed independently with a vectorised 0.25%-grid greedy / exhaustive search.

| System | Modelled actual (Py = App) | Calibration CV / bias | Static lower bound (Py) | App DP optimum | DP − bound | App gap |
|---|---|---|---|---|---|---|
| Chillers | 1,431,651 kWh | 4.30% / −1.46% | 1,285,806 | 1,292,681 | +0.53% | 138,970 kWh (9.7%) |
| Compressed air | 682,015 kWh | 3.28% / −0.14% | 547,249 | 549,842 | +0.47% | 132,173 kWh (19.4%) |
| Boilers | 4,027,868 kWh gas | 3.21% / −0.99% | 3,587,707 | 3,587,707 | 0.00% | 440,161 kWh (10.9%) |

### 4.4 Measures, MACC and portfolio

- **Load-weighted p_e:** 2.572011 EGP/kWh (Python and app identical).
- **CRF, NPV, MAC and tCO₂ for all 14 measures:** maximum relative difference 2.7e-14.
- **M09:** CO₂ is −0.82 t, so the app shows MAC = null. That is correct.

**Portfolio, budget 6 M, checked by brute force over 2¹⁴ subsets (1,949 feasible):**
- **Max NPV:** M02, M03, M04, M05, M06, M07, M08, M09, M12, M14. NPV EGP 15,319,604; 645.2 t (after the EF fix). The app's selection is identical.
- **Pareto mode:** M01, M03, M04, M05, M06, M07, M12, M14 → 663.9 t. The app's selection is identical.

### 4.5 Carbon and HVAC

**Scope 1 + 2 (location-based):**
- After the fix: 2024 = 5,120.6 t, 2025 = 5,000.2 t, 2030 target 2,918.7 t. Python and app are identical.
- Before the fix: 5,203 / 5,083 t.

**HVAC setback** (4,768 non-production h; 263 restarts):

| n | Python and app (identical) |
|---|---|
| 3 | 1,001,798 kWh |
| 2 | 856,675 kWh |
| 1.7 | 790,009 kWh |

## 5. Engineering plausibility (senior utilities / pharma view)

### 5.1 Figures that are sound

| Item | Value | Comment |
|---|---|---|
| Site electricity | 10.3 GWh/yr; mean 1.17 MW, P99 1.94 MW | Plausible for a Cairo OSD plant of about 1.4 bn tablets/yr |
| Chiller plant | 1.45 GWh/yr (14% of site) | Plausible. HVAC as a whole (fans 346 kW plus chillers) is about 44% of the site |
| Chillers-only kW/TR | 0.57 (COP 6.2) | Credible for water-cooled screw/centrifugal chillers at a 23 °C minimum ECWT. Plant level would be about 0.75–0.85 (D9) |
| Cooling vs Cairo climate | ≈300 kW winter base; peak 2.35 MW in July vs 4.05 MW installed | Fine. Monthly mean DB 15–29 °C matches Cairo |
| Compressed air | 6.6% of site; specific power 7.4 kW/(m³/min) in production, 9.3 out of it; leak 34% | A realistic "poor" plant. The finding that the VSD unit C3 was never used as trim is a classic, credible story |
| Boiler house | 2.1 MW installed vs 356 kW mean heat; seasonal 76.6% GCV; 99% of hours below turndown | A credible oversized, cycling boiler house |
| Gap sizes | Chillers 9.7%, air 19.4% | Within typical audit ranges |
| Air gap robustness | 19.4% → 19.0% with EGP 50 per start; 17.5% with EGP 200 per start and 4 h min-up | Robust (my sensitivity run) |
| Units | kW vs kWh, MWh gas, kWh gas per hour | Consistent everywhere. GCV is now consistent after D3 |
| GMP logic | Setback only where a validated at-rest ACH exists; Z03, Z07 and Z10 get "G2, 0 booked"; switching off is not allowed | Correct |

### 5.2 Caveats for the engineer to correct with real data (not changed)

**P2. Boiler curves are too high for non-economised steam boilers.**
- B1 is 0.86–0.90 and B2 is 0.78–0.85 GCV. A non-economised steam boiler typically runs 0.80–0.84 GCV, and measure M07 implies there is no economiser.
- The gap % is almost insensitive to a uniform shift in level. Only the calibration level moves.
- For the example, B1 ≈ 0.79 / 0.82 / 0.83 / 0.82 and B2 ≈ 0.73 / 0.77 / 0.79 / 0.78 (25 / 50 / 75 / 100%) would read more realistically. Use combustion test data.

**P6. The compressor start cost is fixed at 0 with a 2 h minimum up time.**
- The optimum has 1,316 starts a year vs 263 actual: frequent swaps between C1 and C2+C3.
- The gap holds up (see the robustness row in 5.1), but operators will question the swaps.
- Suggestion: add `startup_cost_EGP` and `min_up_h` columns to `06_Compressors`.

**P7. Several 09_Measures savings look high against their own basis.**
- **M04 (leaks 25% → 10%, 190 MWh):**
  - The basis implies cutting about 2.3 m³/min of leakage.
  - At the marginal specific power of C1 (4.1 kW per m³/min) that saves about 82 MWh/yr.
  - At the average 7.4 kW per m³/min it saves about 150 MWh/yr.
  - Use about 120–150 MWh/yr.
- **M06 (O₂ trim, 180 MWh = 4.4% of gas):** a typical figure is 1–3%, i.e. 40–120 MWh/yr.
- **M03 (140 MWh):** at the high end of rule CHW-02's own range (typical 105 MWh).
- These are editable screening inputs, so I did not change them.

**P8. The carbon projection double-counts a little.**
- It subtracts both the dispatch optimum and portfolio measures that act on the same systems (M04–M08 on air and boilers).
- The overlap is about 30 t of the 837 t (≈ 4%). The remaining-gap message does not change.

**P9. The synthetic wet-bulb tail is about 1.5 K humid.**
- 1% WB is 26.0 °C, against the NOAA Cairo design value of 24.4 °C.
- It slightly inflates summer ECWT. Minor.

**P10. Pressure cascade.**
- Rooms Z01, Z02 and Z04 set back while Z07 (corridors and airlocks) has no at-rest state and stays at full flow, so the room-to-corridor ΔP changes.
- The at-rest validation must prove the cascade in that mixed state.
- The UI states "pressure cascade unchanged" as a hard constraint, but the app does not check zone adjacency. Raise this with QA.

**P11. HVAC money differs slightly between tabs.**
- Tab 4 prices setback at the non-production tariff (EGP 2,194,951). Rule HVAC-02 uses the load-weighted price (EGP 2,203,378).
- The 0.4% difference is cosmetic.

**Nothing left would embarrass the engineer in front of a plant manager,** provided he says three things:
1. The data is synthetic.
2. Booking the boiler gap is a standby-policy decision (now visible on screen).
3. Measure savings are screening estimates.

## 6. UX notes

- **First-time user:** the path is clear.
  - The yellow "Worked example – synthetic data" banner and the "Load my workbook (.xlsx)" button are prominent.
  - Each tab opens with "What this computes".
  - Errors are listed per sheet, in plain language, and say that the data already on screen is unchanged.
- **Phone:** the tab bar scrolls horizontally and the active tab scrolls into view. The KPI tiles truncate long values with an ellipsis (e.g. "1,001,798 kW…" at n = 3), but the full value is in the trace log.

## 7. Files

- **QA scripts (rerun in this order):**
  1. `mk_broken.py`
  2. `t_func.py`
  3. `t_broken.py`
  4. `t_extract.py`
  5. `c_baseline.py`, `c_milp.py`, `c_year.py`, `c_rest.py` (these four use `indep.py`, an independent loader and physics module written from the workbook and study formulas)
  6. `t_kpis.py`
- **Evidence:**
  - `func_result.json` (92/93 checks; the one fail is D12)
  - `broken_result.json`
  - `c_*.json` and `c_*.py.out`
  - `kpis.json`
  - `print_report.pdf`
  - `shots/`
  - `dl/` (downloaded CSVs)
