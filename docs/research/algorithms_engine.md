# Deterministic Algorithms & Engineering Calculation Engine for an Offline Plant Energy / Water / Fuel / Carbon Optimizer (Pharma site)

Research note scope: math, formulas, standards, solvers and open-source libraries for a standalone, deterministic, traceable engine (no generative-AI recommendations). Session constraints: GitHub API and several hosts were blocked by the network proxy, so most star counts could not be retrieved (see Gaps). Items marked "[engineering standard form — not source-verified this session]" are textbook formulas written from domain knowledge; the report writer should treat them as needing a citation before publication.

## 1. Baselining and M&V (ISO 50006 EnB/EnPI, ASHRAE Guideline 14, IPMVP, CalTRACK)

### Takeaway
The core baseline engine is a multivariable linear regression (energy = b0 + Σ bi·xi, with xi = production, HDD/CDD, etc.), validated with explicit statistical gates (R², F-test p-values, CV(RMSE), NMBE), then used in forecast or backcast mode to compute normalized savings and an EnPI ratio; IPMVP Options A–D define the measurement boundary. Acceptance thresholds differ by source (DOE 50001 Ready vs LBNL M&V 2.0 vs ASHRAE G14), so the engine should store the threshold set as configurable "rule packs" with the source named.

### Cited Findings
- DOE 50001 Ready M&V protocol allows only linear regression of the form ECP = b0 + b1x1 + … + bkxk, with at least 12 months of data, one model per energy type (or summed types if they share a period and pass validity tests) — [50001 Ready M&V Protocol, ORNL-hosted](https://bptraining.ornl.gov/wp-content/uploads/2021/02/2017_04_19-50001-Ready-MV-Protocol.pdf)
- 50001 Ready model validity gates: overall F-test p < 0.10; every included variable p < 0.20; at least one variable p < 0.10; R² ≥ 0.50; coefficients should be > 0 and physically logical — [50001 Ready M&V Protocol](https://bptraining.ornl.gov/wp-content/uploads/2021/02/2017_04_19-50001-Ready-MV-Protocol.pdf)
- Model application range check: mean of each variable in the application period must lie within the observed range of model data or within 3 standard deviations of its mean — [50001 Ready M&V Protocol](https://bptraining.ornl.gov/wp-content/uploads/2021/02/2017_04_19-50001-Ready-MV-Protocol.pdf)
- Baseline and reporting periods are each 12 consecutive months; facility boundary must not change; only forecast and backcast normalization are allowed (chaining and standard-conditions normalization not allowed in this protocol) — [50001 Ready M&V Protocol](https://bptraining.ornl.gov/wp-content/uploads/2021/02/2017_04_19-50001-Ready-MV-Protocol.pdf)
- Forecast: fit on baseline, apply to reporting-period drivers → adjusted baseline; EnPI Ratio = observed reporting ÷ adjusted baseline. Backcast: fit on reporting period, apply to baseline drivers; EnPI Ratio = adjusted reporting ÷ observed baseline. Energy performance improvement % = (1 − EnPI Ratio) × 100, computed on a primary-energy basis — [50001 Ready M&V Protocol](https://bptraining.ornl.gov/wp-content/uploads/2021/02/2017_04_19-50001-Ready-MV-Protocol.pdf)
- LBNL M&V 2.0 guidance formulas: CV(RMSE) = √[(1/n)Σ(yi − ŷi)²] / ȳ × 100; NMBE = [(1/n)Σ(yi − ŷi)] / ȳ × 100; R² = 1 − [(1/n)Σ(yi − ŷi)²]/var(y) (uses 1/n, no degrees-of-freedom adjustment) — [LBNL Guidance on M&V 2.0 savings claims (2019)](https://bies.lbl.gov/sites/default/files/LBNL%20Guidance%20on%20M&V%202.0%20savings%20claims%202019-06-30.pdf)
- LBNL baseline-fit acceptance: R² > 0.7, CV(RMSE) < 25%, NMBE < 0.5% (fits below need justification); apply model only where drivers are within 90% of baseline min and 110% of baseline max (attributed to ASHRAE G14); fractional savings uncertainty (FSU) at 80–90% confidence, "≤25% uncertainty is good", 25–50% "may be acceptable" — [LBNL M&V 2.0 guidance](https://bies.lbl.gov/sites/default/files/LBNL%20Guidance%20on%20M&V%202.0%20savings%20claims%202019-06-30.pdf)
- LBNL guidance applies to IPMVP Option C ("avoided energy use"); Options A/B used for non-routine event quantification — [LBNL M&V 2.0 guidance](https://bies.lbl.gov/sites/default/files/LBNL%20Guidance%20on%20M&V%202.0%20savings%20claims%202019-06-30.pdf)
- IPMVP options (BEDES definitions): A = Retrofit Isolation, key-parameter measurement (unmeasured parameters estimated and documented); B = Retrofit Isolation, all-parameter measurement; C = Whole Facility (usually regression on drivers such as outdoor temperature); D = Calibrated Simulation of whole facility or sub-facility, matched to measured performance — [LBNL BEDES: IPMVP Option](https://bedes.lbl.gov/node/13184)
- ORNL work examined the suitability of ASHRAE Guideline 14 metrics for calibration (CV(RMSE), NMBE) — [ORNL: Suitability of ASHRAE Guideline 14 metrics for calibration](https://impact.ornl.gov/en/publications/suitability-of-ashrae-guideline-14-metrics-for-calibration/); [J. New, 2016 ASHRAE G14 paper](https://web.eecs.utk.edu/~jnew1/publications/2016_ASHRAE_G14.pdf)
- ISO 50006:2023 is the current edition of the EnPI/EnB guidance standard (preview available) — [ANSI webstore preview ISO 50006:2023](https://webstore.ansi.org/preview-pages/ISO/preview_ISO+50006-2023.pdf); [DIN Media listing](https://www.dinmedia.de/en/standard/din-iso-50006/384067911)
- OpenDSM ("formerly OpenEEmeter", builds on CalTRACK methods) is an Apache-2.0 Python package with Daily, Billing (monthly), Non-Solar Hourly, Solar Hourly and Demand-Response Hourly models; 243 stars, 75 forks, 3,072 commits — [opendsm GitHub](https://github.com/opendsm/opendsm)
- CalTRACK technical documentation (daily/billing HDD/CDD models, hourly methods) — [CalTRACK docs](https://caltrack-technical-documentation.readthedocs.io/en/latest/); [Recurve: CalTRACK hourly methods](https://recurve.com/how-it-works/caltrack-hourly-methods); [eemeter CalTRACK compliance](https://eemeter.readthedocs.io/caltrack_compliance.html)
- CUSUM (Page, Biometrika 1954): upper/lower statistics C⁺i = max[0, xi − (T+K) + C⁺i−1], C⁻i = max[0, (T−K) − xi + C⁻i−1]; K tunes sensitivity; used for step/change detection — [Wikipedia: CUSUM](https://en.wikipedia.org/wiki/CUSUM)

### Inferences
- Recommended engine pipeline: (1) data-sufficiency check (≥12 months, coverage), (2) candidate model family per meter — intercept-only, HDD-only, CDD-only, HDD+CDD, + production terms (kg granulate, packs, batches), with balance-point grid search, (3) gate with a configurable rule pack (50001 Ready / LBNL / G14), (4) forecast adjusted baseline, (5) savings = adjusted baseline − actual, (6) energy CUSUM = Σ(actual − predicted) to show cumulative savings/drift (classic ISO 50006/Carbon Trust energy-CUSUM usage; the 50001 Ready protocol itself removed SEnPI/CUSUM so cite ISO 50006 for it).
- Degree-days [engineering standard form — not source-verified this session]: HDD = Σdays max(0, Tbase − Tmean), CDD = Σ max(0, Tmean − Tbase). For pharma HVAC with tight cleanroom setpoints, also consider enthalpy-days (latent load) because dehumidification dominates in humid climates.
- Ordinary least squares in closed form β = (XᵀX)⁻¹Xᵀy is fully deterministic and auditable; store coefficients, p-values and residual stats per model version so every number in the report traces to a model ID.
- Conflict to flag: LBNL's NMBE < 0.5% is far stricter than the ASHRAE G14 calibrated-simulation thresholds commonly quoted (±5% monthly / ±10% hourly). Also, the LBNL formulas use 1/n, while ASHRAE G14 uses (n − p) degrees of freedom — results will differ slightly; the engine should state which convention it uses.

### Gaps
- ASHRAE Guideline 14-2014/2023 exact thresholds (commonly cited CV(RMSE) ≤ 15% monthly / ≤ 30% hourly and NMBE ±5% / ±10% for calibrated simulation; and G14's FSU formula with the 1.26 factor, t-statistic, n′ autocorrelation-corrected sample size) were not verified from a primary source in this session (standard is paywalled).
- ISO 50006 full text (EnB adjustment rules, static factors, CUSUM guidance) is paywalled; only previews located.
- CalTRACK model specifics (balance-point search range, adjusted-R² selection, TOWT time-of-week bins) could not be fetched (redirect loop at docs.caltrack.org).

## 2. Optimization formulations (portfolio selection, utility dispatch, multi-objective) and solvers

### Takeaway
All three problems map to (mixed-integer) linear programs solvable offline with open-source HiGHS/CBC/SCIP: (a) a 0/1 knapsack with interaction/exclusivity constraints for measure selection, (b) a time-indexed unit-commitment/economic-dispatch MILP for utilities, (c) an ε-constraint loop over (a) or (b) to trace a cost–CO2 Pareto frontier. HiGHS is now the default LP/MIP engine in both SciPy and MATLAB's Optimization Toolbox, which makes it the natural core solver.

### Cited Findings
- HiGHS: open-source LP, MIP and convex QP solver, C++, MIT license, no external dependencies; originated in Edinburgh's OR group (Galabova, Hall, Huangfu, 2016) — [Wikipedia: HiGHS](https://en.wikipedia.org/wiki/HiGHS_optimization_solver)
- HiGHS is used by SciPy (LP from 1.6.0, MIP from 1.9.0), JuMP, NAG, MathWorks Optimization Toolbox (default LP and MIP solver), and PyPSA's web version (default since Feb 2022); Python package highspy — [Wikipedia: HiGHS](https://en.wikipedia.org/wiki/HiGHS_optimization_solver); [HiGHS docs](https://ergo-code.github.io/HiGHS/dev/)
- Practitioner view (Julia Discourse, 2025/26): one user ranked SCIP best on his problems, ahead of HiGHS; CBC "sometimes beat HiGHS but was less robust"; the original poster found HiGHS several times slower than Gurobi on an easy unit-commitment instance and far slower on a hard one (>5,643 s vs Gurobi's 80 s to reach 0.5% gap); another replied "You pay for what you get"; COPT recommended as a commercial alternative — [Julia Discourse: Is there any MIP solver you would recommend?](https://discourse.julialang.org/t/142786)
- Pyomo (algebraic modelling in Python): ~2.5k GitHub stars, 592 forks, BSD license — [Pyomo GitHub](https://github.com/Pyomo/pyomo)
- HiGHS via Pyomo (appsi_highs interface) is discussed in the Pyomo forum — [Pyomo forum thread](https://groups.google.com/g/pyomo-forum/c/AJCbL_6thN4); HiGHS GitHub discussion — [ERGO-Code/HiGHS discussion #1683](https://www.github.com/ERGO-Code/HiGHS/discussions/1683)

### Inferences
[Formulations below are standard OR model structures — Rardin "Optimization in Operations Research", Winston "Operations Research" — written from domain knowledge, not source-verified this session.]

(a) Measure-portfolio MILP (knapsack with interactions)
- Decision: xi ∈ {0,1} for each measure i (VSD on AHU fan, chiller setpoint reset, leak program, condensate recovery, PV, heat pump…).
- Objective: max Σ NPVi·xi − Σ(i,j) Δij·yij, or min Σ capexi·xi subject to savings target.
- Budget: Σ capexi·xi ≤ B (optionally per year t for multi-period phasing: Σi capexi·xit ≤ Bt).
- Mutual exclusivity: xVSD_fan + xEC_fan_replacement ≤ 1. Precedence: xBMS_metering ≥ xFDD_program.
- Interactions: linearize pairs with yij ≥ xi + xj − 1, yij ≤ xi, yij ≤ xj and subtract overlap savings Δij (e.g., lowering supply-air flow reduces the savings of a later heat-recovery wheel). For heavily interacting HVAC bundles, enumerate bundles as single binaries (see MACC section, Glenk et al.).
- Constraints from pharma GMP: hard bounds that cannot be traded (ACH ≥ grade minimum, ΔP cascade, RH/T limits) enter as feasibility filters, not objective terms.

(b) Utility dispatch MILP (hourly/15-min, horizon 24–168 h)
- Variables per unit u, time t: on/off zu,t ∈{0,1}, load Pu,t, start su,t.
- Balance: Σ chillers Qu,t + TES discharge − charge = cooling demand_t; Σ boilers + CHP heat = heat demand_t; grid import + PV + CHP elec − export = electric demand_t (+ chiller/compressor electricity, making it coupled).
- Unit limits: Pmin·zu,t ≤ Pu,t ≤ Pmax·zu,t; startup su,t ≥ zu,t − zu,t−1; min up/down time.
- Part-load efficiency: piecewise-linear approximation of chiller kW vs load (from the EIR curves below) or of boiler efficiency vs firing rate (SOS2 or convex-combination λ variables).
- Storage: SOCt = SOCt−1·(1−loss) + ηc·charget − dischaget/ηd.
- Objective: min Σt [tariff_t·import_t + demand-charge·Peak + fuel price·fuel_t + carbon price·(EFgrid,t·import_t + EFfuel·fuel_t)].
- Time-of-use tariffs simply enter as time-varying tariff_t; peak demand via Peak ≥ import_t ∀t.

(c) Multi-objective cost vs CO2
- ε-constraint: min Cost s.t. CO2 ≤ εk for a grid of εk between CO2(min-cost solution) and CO2(min-CO2 solution); each solve yields one Pareto point — deterministic and auditable, unlike weighted sums which miss non-convex regions in MILPs.
- Equivalent "shadow carbon price" view: sweep p in min Cost + p·CO2 (Glenk et al. eq. 4 below is the same structure).

Solver choice for offline deployment: HiGHS (MIT, embeddable) as default; CBC (EPL) and SCIP (Apache 2.0 since v9 — not verified this session) as alternates; Gurobi/CPLEX/COPT only as optional reference benchmarks. Modelling layer: Pyomo or linopy (Python), JuMP (Julia), or MATLAB `optimproblem`/`intlinprog` (which uses HiGHS by default per the Wikipedia page).

### Gaps
- GitHub star counts / activity for PuLP, CVXPY, linopy, OR-Tools, CBC, SCIP, oemof-solph, PyPSA, Calliope, REopt could not be retrieved (GitHub API blocked by session proxy).
- No Reddit threads could be fetched; practitioner evidence is from Julia Discourse only.
- SCIP's current license (Apache 2.0) not verified in this session.

## 3. MACC mechanics and measure interactions

### Takeaway
A classical MACC sorts separable measures by unit cost (annualized cost ÷ annual abatement) and plots width = abatement; it breaks when measures interact. The rigorous fix is to evaluate combinations (bundles) jointly, keep only non-dominated (cost, emissions) points, and derive MAC as a difference quotient between successive efficient bundles — which is exactly a Pareto/ε-constraint computation.

### Cited Findings
- Glenk et al. (2025): total abatement cost TAC(E|E0) = minimum discounted expenditure (capex + discounted fixed and variable opex over T years) over all feasible combined levers meeting target E, minus status-quo cost; annualize by A(r,T) = Σt (1+r)^−t (application: r = 7%, T = 30 y) — [Glenk et al. 2025, Constructing Carbon Abatement Cost Curves](https://www.uni-mannheim.de/media/Einrichtungen/mises/Dokumente/Glenk_et_al.__2025__Constructing_Carbon_Abatement_Cost_Curves.pdf)
- MAC between successive cost-efficient thresholds: MAC(Ei) = TAC(Ei|Ei−1) / [(Ei−1 − Ei)·A(r,T)]; firm response to carbon price p: minimize CAC(E,p|E0) = TAC(E|E0) − p·(E0 − E)·A(r,T); optimal when MAC(Ei+1) > p > MAC(Ei) — [Glenk et al. 2025](https://www.uni-mannheim.de/media/Einrichtungen/mises/Dokumente/Glenk_et_al.__2025__Constructing_Carbon_Abatement_Cost_Curves.pdf)
- Interactions handled by enumerating combined levers as binary vectors (up to 2^m) with closed-form joint cost/emissions (some effects multiply, others add); only non-dominated thresholds kept. Classical (McKinsey 2007-style) curves assume separable levers and are always monotonic; in the cement case 18 cost-efficient combinations existed but only 9 were ever optimal across carbon prices — [Glenk et al. 2025](https://www.uni-mannheim.de/media/Einrichtungen/mises/Dokumente/Glenk_et_al.__2025__Constructing_Carbon_Abatement_Cost_Curves.pdf)
- Criticisms of standard MACCs: lack of transparency, poor treatment of uncertainty, inter-temporal dynamics and interactions; biased ranking when options have negative costs; curves "should not be used as abatement supply curves" and it "may be optimal to implement expensive but high-potential measures before introducing cheaper measures" — [Wikipedia: Marginal abatement cost](https://en.wikipedia.org/wiki/Marginal_abatement_cost)
- Further MACC methodology references: [EDF MACC 2.0 report](https://www.edf.org/sites/default/files/documents/MACC_2.0%20report_Evolved_EDF.pdf); [Springer s41825-017-0004-5](https://link.springer.com/article/10.1007/s41825-017-0004-5); [Energy 76 (2014) 336–344](https://ideas.repec.org/a/eee/energy/v76y2014icp336-344.html)

### Inferences
- Practical engine for a plant (m ≈ 20–60 measures, 2^m infeasible): (1) group strongly interacting measures into bundles (e.g., AHU fan VSD + setback + recovery), (2) apply measures sequentially in descending cost-effectiveness, recomputing each subsequent measure's savings on the post-measure baseline (the standard "sequential/stacked" method used in energy audits), (3) cross-check with the MILP of section 2 under an ε-sweep on CO2 — the MILP result is the authoritative ranking, the MACC is the visual.
- Per-measure unit cost [standard form]: MACi = (CRF·Capexi + ΔOpexi − ΔEnergyCosti) / ΔCO2i, with CRF = r(1+r)^T / ((1+r)^T − 1) (= 1/A(r,T)). Negative values = net-saving measures.

### Gaps
- No sourced industrial (pharma) MACC case study with interaction handling was retrieved.

## 4. Process integration: heat pinch, water pinch

### Takeaway
Pinch analysis gives thermodynamic minimum hot/cold utility targets from stream data via the Problem Table / heat cascade; it is a deterministic algorithm ideal for an offline engine, with water pinch as a sister method for freshwater/wastewater targets.

### Cited Findings
- Pinch analysis calculates thermodynamically feasible energy targets and optimises heat recovery; composite curves (hot and cold) are plotted heat load vs temperature; the closest approach is the pinch; a practical ΔTmin is set (example given 10 °F) and the cost-vs-ΔTmin curve is fairly flat — [Wikipedia: Pinch analysis](https://en.wikipedia.org/wiki/Pinch_analysis)
- Linnhoff's "Problem Table" is the algorithm for energy targets; Hohmann (1971 thesis) first stated minimum-utility targets; Linnhoff with Flower at Leeds (1977); cross-pinch exchanges in existing designs prevent reaching targets — [Wikipedia: Pinch analysis](https://en.wikipedia.org/wiki/Pinch_analysis)
- Extensions: water pinch, hydrogen pinch, carbon pinch, mass-exchange networks; software: PinCH (continuous and batch), HeatIT (free Excel light), Simulis Pinch, CanmetENERGY Integration, TLK online tool — [Wikipedia: Pinch analysis](https://en.wikipedia.org/wiki/Pinch_analysis)

### Inferences
[Problem Table Algorithm — engineering standard form (Kemp, "Pinch Analysis and Process Integration", 2nd ed.; Smith, "Chemical Process Design and Integration") — not source-verified this session]
1. Stream data: supply/target T, CP = ṁ·cp (kW/K).
2. Shift temperatures: hot T* = T − ΔTmin/2, cold T* = T + ΔTmin/2.
3. Sort all shifted boundaries descending → intervals k.
4. Interval balance: ΔHk = (ΣCPcold − ΣCPhot)·(T*k − T*k+1).
5. Cascade from top with zero input: Rk = Rk−1 − ΔHk.
6. QHmin = −min(0, min Rk); re-cascade with QHmin at top; pinch where R = 0; QCmin = final residual.
- Golden rules: no heat transfer across the pinch, no hot utility below, no cold utility above.
- Pharma relevance: batch processes (reactors, granulator/dryer exhaust, WFI/PW stills, clean-steam generators, autoclaves, chiller condenser heat) need time-slice or time-average models — PinCH explicitly supports batch per the Wikipedia listing.
- Water pinch (Wang & Smith 1994, limiting composite curve) targets minimum freshwater for contaminant-limited operations — relevant to PW/WFI reject reuse, CIP rinse reuse; pharma GMP limits which streams may be reused (only non-product-contact uses).

### Gaps
- No open-source Python pinch package was verified (GitHub blocked); candidates must be checked before use.
- Water-pinch formula details and a pharma water-reuse case study were not retrieved.

## 5. Benchmarking math (DEA, SFA, percentiles, theoretical minimum / exergy)

### Takeaway
DEA (an LP per site/line) gives a deterministic relative-efficiency score against a best-practice frontier using multiple inputs (kWh, m³ water, GJ fuel) and outputs (packs, batches); it is suitable for comparing lines, buildings or sister plants, but scores are sensitive to input/output choice.

### Cited Findings
- DEA origin: Charnes, Cooper & Rhodes (1978) EJOR — first LP-based empirical production frontier, building on Farrell; fractional form maximizes weighted outputs/weighted inputs subject to all units' ratios ≤ 1; LP form fixes the weighted-input denominator to 1 and maximizes the numerator; variable returns to scale via Banker et al. (1984) — [Wikipedia: DEA](https://en.wikipedia.org/wiki/Data_envelopment_analysis)
- DEA limitations: results sensitive to chosen inputs/outputs; niche mixes can look efficient; number of efficient units grows with dimensions; non-unique weights — [Wikipedia: DEA](https://en.wikipedia.org/wiki/Data_envelopment_analysis)

### Inferences
- CCR input-oriented envelopment LP [standard form, not source-verified]: min θ s.t. Σj λj xij ≤ θ·xio ∀ inputs i; Σj λj yrj ≥ yro ∀ outputs r; λ ≥ 0. BCC adds Σλj = 1. θ* < 1 → the unit could use θ* of its inputs; the slack is the "gap to best practice".
- Rule of thumb [not verified]: number of DMUs ≥ max(m·s, 3(m+s)) for discrimination — single-site use is better done line-vs-line or month-vs-month (each month as a DMU).
- Stochastic frontier analysis (Aigner-Lovell-Schmidt 1977) separates noise from inefficiency but needs MLE estimation — still deterministic given data, but heavier; DEA is easier to audit.
- Theoretical minimum energy: e.g., compressed air isothermal work W = p1V1 ln(p2/p1); cleanroom fan power = V̇·ΔP/η; second-law efficiency = exergy out / exergy in. Gap between actual and theoretical minimum gives the "headroom" bar.

### Gaps
- Pharma-specific energy intensity benchmarks (kWh/m² cleanroom, kWh per 1000 packs, % HVAC share) were not retrieved in this session.

## 6. Equipment physics models (deterministic)

### Takeaway
Use published curve forms (EnergyPlus/DOE-2 chiller EIR curves, affinity laws, DOE compressed-air leak methods, boiler indirect method, ASHRAE psychrometrics) fitted to site data; each gives a closed-form "what-if" savings calculation that is traceable.

### Cited Findings
- EnergyPlus Chiller:Electric:EIR curves: CAPFT = a + b·Tcw,l + c·Tcw,l² + d·Tcond,e + e·Tcond,e² + f·Tcw,l·Tcond,e (biquadratic in leaving chilled-water and entering condenser temperatures, °C); EIRFT has the same biquadratic form; EIRFPLR = a + b·PLR + c·PLR²; PLR = load / available capacity; Qavail = Qref·CAPFT; EIR curves multiply the reference EIR (1/COPref) — [DesignBuilder: Chiller:Electric:EIR Technical Description](https://designbuilder.co.uk/helpv2025.1/Content/ChillerTechnicalDescription.htm); [EnergyPlus Engineering Reference (Big Ladder)](https://bigladdersoftware.com/epx/docs/9-6/engineering-reference/chillerheaterperformance-electric-eir.html)
- Affinity laws assume constant pump/fan efficiency ("rarely exactly true, but can be a good approximation"); fan laws have "a very limited span of validity in practice"; machines must be dynamically similar — [Wikipedia: Affinity laws](https://en.wikipedia.org/wiki/Affinity_laws)
- DOE compressed air sourcebook and leak tip sheet are the standard US references for leak quantification — [DOE Improving Compressed Air System Performance Sourcebook v3](https://www.energy.gov/sites/prod/files/2016/03/f30/Improving%20Compressed%20Air%20Sourcebook%20version%203.pdf); [NREL UMP Compressed Air Systems protocol](https://www.nrel.gov/ump/assets/pdfs/2014-10-01_ump_compressed-air-systems.pdf); [BetterBricks SEM Calculation Guide – Compressed Air Leak](https://betterbricks.com/uploads/resources/SEM_Calculation_Guide_Compressed_Air_Leak.pdf)

### Inferences
[Standard engineering forms — not source-verified this session; verify against DOE sourcebook / ASHRAE Handbook Fundamentals / BS 845 before publishing]
- Chiller power: P = (Qavail / COPref)·EIRFT·EIRFPLR·CyclingRatio. Savings of chilled-water reset = ΔP from evaluating EIRFT at new Tcw,l.
- Affinity laws: Q2/Q1 = N2/N1; H2/H1 = (N2/N1)²; P2/P1 = (N2/N1)³. With static head (pumps) or duct static-pressure reset (fans), use the system curve H = Hstatic + k·Q²; a practical VSD exponent of ~2.5 is often used instead of 3 to account for motor/VFD losses.
- Compressed-air leaks: on/off-load test: Leakage % = T/(T + t)·100 (T = on-load time, t = unload time); pressure decay: Leak (cfm free air) = V·(P1 − P2)/(T·14.7)·1.25 (V ft³, P psig, T min). Leak cost = leak cfm × specific power (kW per 100 cfm) × hours × tariff. Orifice choked flow: ṁ = Cd·A·p0·√(γ/(R·T0))·(2/(γ+1))^((γ+1)/(2(γ−1))).
- Boiler indirect (heat-loss) method (BS 845 / ASME PTC 4): η = 100 − (L_dry flue gas + L_H2 in fuel + L_moisture in fuel + L_moisture in air + L_CO + L_radiation/convection + L_blowdown); dry-flue-gas loss ≈ m_fg·cp·(Tflue − Tamb)/GCV. Siegert approximation: L = k·(Tflue − Tair)/CO2%.
- Cleanroom HVAC: supply airflow V̇ = ACH × room volume / 3600 (m³/s); sensible load Q = ρ·cp·V̇·ΔT ≈ 1.2·V̇·ΔT kW; latent Q = ρ·V̇·hfg·Δw; fan power = V̇·ΔP/ηtotal. Heat-recovery saving = ε·ρ·cp·V̇oa·(Toa − Tex)·hours. Psychrometrics via ASHRAE Fundamentals Ch.1 equations (PsychroLib implements them).
- Pharma-specific levers that these models quantify: occupancy-based ACH turndown in non-operating hours (EU GMP Annex 1 permits reduced airflow if recovery is demonstrated), ΔP-cascade-preserving fan turndown, chilled-water reset, dehumidification via desiccant vs overcooling-reheat.

### Gaps
- DOE compressed-air tip sheet text could not be fetched (archived PDF empty); leak formulas above are unverified in this session.
- No source retrieved for boiler indirect method (BS 845 / BEE India guide) or ASHRAE psychrometric equations.

## 7. Anomaly / fault detection without ML black boxes

### Takeaway
Rule-based FDD (NIST APAR for AHUs, mode-dependent mass/energy-balance rules), SPC charts and CUSUM give explainable, deterministic alarms; ML is optional and only as a secondary layer.

### Cited Findings
- APAR (AHU Performance Assessment Rules): expert rules derived from mass and energy balances; control signals determine the AHU operating mode, then a mode-specific rule subset is evaluated to distinguish mechanical faults from control problems; authors Schein, Bushby, Milesi-Ferretti, House; NISTIR 6994 (2003); field-tested and "found to be successful at finding a wide variety of faults" (with VPACC for VAV boxes) — [NIST NISTIR 6994 abstract](https://www.nist.gov/node/627666); [full report PDF](https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir6994.pdf)
- Embedded AHU/VAV fault-detection lab testing by NIST — [NIST publication](https://www.nist.gov/publications/results-laboratory-testing-embedded-air-handling-unit-and-variable-air-volume-box-fault)
- CUSUM recursion and change detection (Page 1954) — [Wikipedia: CUSUM](https://en.wikipedia.org/wiki/CUSUM)

### Inferences
- APAR modes [from the full NISTIR 6994, not fetched this session]: 1 heating, 2 cooling with outdoor air (economizer), 3 mechanical cooling with 100% OA, 4 mechanical cooling with minimum OA; ~28 rules such as "in heating mode, supply air temp should exceed mixed air temp + fan heat − ε". The engine can implement these as a rule table with thresholds (ε for sensor error) so every alarm cites its rule number.
- SPC: Shewhart limits x̄ ± 3σ on residuals (actual − baseline prediction) rather than raw consumption, so production/weather effects are removed first; CUSUM on residuals detects small persistent drifts (e.g., steam-trap failure); EWMA zt = λxt + (1−λ)zt−1 as an alternative.
- Utility-specific deterministic rules: compressor load/unload ratio at zero production (= leak load), chiller ΔT syndrome (low ΔT < design − x K), boiler O2 out of band, simultaneous heating/cooling in AHUs, after-hours baseload > threshold.

### Gaps
- ASHRAE Guideline 36 FDD rule set (successor to APAR, with fault conditions FC1–FC15) was not fetched; it is the more current reference.

## 8. Carbon accounting (Scope 1 / Scope 2)

### Takeaway
Scope 2 must be computed twice (location-based grid average and market-based with a contractual-instrument hierarchy) when contractual instruments exist; both are activity × emission factor.

### Cited Findings
- Location-based uses average grid emission factors for a geographic area (marginal factors should not be used); market-based reflects contractual choices (EACs, PPAs meeting Scope 2 Quality Criteria, supplier-specific factors, residual mix, then grid average if unavailable — documented); companies must not calculate supplier-specific or residual-mix factors themselves; dual reporting required where contractual instruments exist — [Deloitte DART: GHG Protocol Scope 2, 5.6](https://dart.deloitte.com/USDART/home/publications/deloitte/additional-deloitte-guidance/greenhouse-gas-protocol-reporting-considerations/chapter-5-ghg-protocol-scope-2/5-6-process-for-calculating-ghg)
- Biogenic CH4/N2O reported in scope; biogenic CO2 outside the scopes — [Deloitte DART 5.6](https://dart.deloitte.com/USDART/home/publications/deloitte/additional-deloitte-guidance/greenhouse-gas-protocol-reporting-considerations/chapter-5-ghg-protocol-scope-2/5-6-process-for-calculating-ghg)
- Primary sources: [GHG Protocol Scope 2 Guidance](https://ghgprotocol.org/sites/default/files/ghgp/standards/Scope%202%20Guidance_Final_0.pdf); the Scope 2 standard is under revision (public consultation feedback summary dated 2026-08-25) — [GHG Protocol S2 consultation summary](https://ghgprotocol.org/sites/default/files/2026-08/S2-PublicConsultationSummaryofFeedback-2026.08.25.pdf); [S2 revision framework](https://ghgprotocol.org/sites/default/files/2025-01/S2-RevisionGuideFramework-20241216.pdf)

### Inferences
- Formulas [standard form]: Scope 1 = Σfuels (fuel quantity × NCV × EF_CO2 + EF_CH4·GWP_CH4 + EF_N2O·GWP_N2O) + Σrefrigerants (leak kg × GWP); refrigerant leak by mass balance = (start inventory + purchases − end inventory − disposals). Scope 2 LB = Σ kWh × EF_grid; Scope 2 MB = Σ kWh_covered × EF_instrument + kWh_uncovered × EF_residual-mix.
- For Egypt, there is typically no residual-mix dataset, so MB falls back to grid average unless I-RECs/PPAs exist (needs verification). For pharma, refrigerant (chillers, cold rooms, freeze-dryers) is often a material Scope 1 item.
- Because the Scope 2 standard is being revised (hourly matching under discussion), the engine should version emission-factor tables and calculation methods.

### Gaps
- EU CBAM / "net zero" alignment (SBTi corporate net-zero standard formulas: −4.2%/yr linear for 1.5 °C absolute contraction) not verified this session.
- Egypt grid emission factor and residual-mix availability not retrieved.

## 9. Tooling landscape (MATLAB vs Python vs simulation engines)

### Takeaway
A fully offline Python stack (pandas + statsmodels for regression, Pyomo/linopy + HiGHS for optimization, PsychroLib/CoolProp for properties, pvlib for PV, OpenDSM for CalTRACK-style M&V, oemof/PyPSA for energy-system dispatch, Brick/Haystack for BMS point semantics) covers every method above; MATLAB is a viable but licensed alternative whose Optimization Toolbox now defaults to HiGHS.

### Cited Findings
- MathWorks Optimization Toolbox uses HiGHS as default LP and MIP solver; SciPy also ships HiGHS (linprog, milp) — [Wikipedia: HiGHS](https://en.wikipedia.org/wiki/HiGHS_optimization_solver)
- Pyomo ~2.5k stars, BSD — [Pyomo GitHub](https://github.com/Pyomo/pyomo)
- OpenDSM (formerly OpenEEmeter) 243 stars, Apache-2.0, CalTRACK-based daily/billing/hourly models — [opendsm GitHub](https://github.com/opendsm/opendsm)
- EnergyPlus provides the chiller/curve engineering reference used as curve library — [EnergyPlus Engineering Reference](https://bigladdersoftware.com/epx/docs/9-6/engineering-reference/chillerheaterperformance-electric-eir.html)
- Pinch software options (PinCH, HeatIT, Simulis Pinch, CanmetENERGY Integration) — [Wikipedia: Pinch analysis](https://en.wikipedia.org/wiki/Pinch_analysis)

### Inferences
- Suggested mapping (method → library), all offline-capable: regression/M&V → statsmodels/OpenDSM; CUSUM/SPC → numpy (trivial); MILP → Pyomo or linopy + HiGHS (CBC/SCIP fallback); dispatch → oemof-solph or PyPSA (both LP/MILP generators over linopy/Pyomo); PV → pvlib; refrigerant/steam properties → CoolProp; psychrometrics → PsychroLib; DEA → small LP per DMU in HiGHS; pinch → custom Problem Table (≈100 lines) cross-checked against PinCH; calibrated simulation (IPMVP D) → EnergyPlus/OpenStudio or Modelica Buildings Library; BMS tagging → Brick schema / Project Haystack.
- MATLAB equivalents: `fitlm` (regression), `intlinprog`/`optimproblem` (MILP), `gamultiobj`/`paretosearch` (multi-objective), Simscape Fluids/Thermal (physical models). Advantage: validated toolboxes; disadvantage: licensing for distribution to multinational sites.
- Determinism requirement: fix solver seeds/threads, record solver version, MIP gap and status per run so reruns reproduce identical recommendations (MIP solvers can return different optimal solutions on ties).

### Gaps
- Star counts and last-commit dates for PuLP, CVXPY, oemof-solph, PyPSA, Calliope, pvlib, CoolProp, PsychroLib, HiGHS, OR-Tools, SCIP, EnergyPlus, OpenStudio, Brick, Modelica Buildings, REopt could not be obtained (GitHub API and github.com blocked by the session's network proxy; only Pyomo and OpenDSM pages were readable via cached fetch).
- No Reddit (r/energy, r/HVAC, r/OperationsResearch) content was retrievable; practitioner opinions are limited to the Julia Discourse thread.
- Key textbooks requested (Kemp "Pinch Analysis and Process Integration"; Capehart/Turner/Kennedy "Guide to Energy Management"; Doty & Turner "Energy Management Handbook"; Smith "Chemical Process Design and Integration"; Rardin "Optimization in Operations Research"; Winston "Operations Research"; ASHRAE Handbooks — Fundamentals Ch.1 psychrometrics, Ch.19 energy estimating) were not fetched; they are standard references but edition/chapter details are unverified here.
