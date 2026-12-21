# Quantified Best-Practice Library (Rules & Benchmarks Knowledge Base) for a Deterministic Energy / Water / Carbon Engine — Oral-Solid-Dose Pharma Plant, Cairo

Scope note: notes for the report writer. Each rule below is written so it can become an engine rule of the form *IF condition (measured KPI vs. benchmark) THEN measure, saving = formula × range*. Unit conversions marked "(conv.)" are my own arithmetic on the cited figure, not a figure from the source. Climate notes for Cairo are marked **[CAIRO]**.

---

## 1. Cleanroom HVAC (largest energy user): ACH reduction, setback, humidity band, heat recovery, fans

### Takeaway
HVAC is 45–85% of a pharma site's energy, and published cases show ACH reduction to risk-based values (e.g., ISO 8 from 25 to 12–16 ACH) plus validated non-operational setback (~50% airflow) give the biggest deterministic savings: 14% of whole-site energy at Genentech; ~30% of HVAC cost for setback; ~69% fan energy during at-rest hours by the cube law. Every measure needs a QRM/recovery-test validation gate, not just a calculation.

### Cited Findings
**Energy share (sets the priority weighting in the engine)**
- In the LBNL/ENERGY STAR pharma guide, HVAC is about 65% of total pharma energy, plug loads/process ~25%, lighting ~10%. Formulation/packaging is ~15% of the sector's energy, bulk manufacturing 35%, R&D 30%. — [LBNL-57260, Galitsky & Worrell, ENERGY STAR Guide for the Pharmaceutical Industry (OSTI)](https://www.osti.gov/servlets/purl/929403)
- In the same guide, HVAC is 36–67% of cleanroom energy (Tschudi et al. 2001). Another split: cooling 56%, heating 36%, fans 5%, pumps 3%. — [LBNL-57260](https://www.osti.gov/servlets/purl/929403)
- Audits of 11 sites of a top-10 pharma company found HVAC was 45–70% of site energy demand. HVAC + BMS controls were ~50% of all identified savings, and total identified savings were >$6M/yr, ~25% of utility cost. About 60% of the HVAC savings were in GMP space (CNC, Grade D, some Grade C). — [ISPE Pharmaceutical Engineering, "Two Real-World Experiences in Global Sustainability" (Mar–Apr 2020)](https://ispe.org/pharmaceutical-engineering/march-april-2020/two-real-world-experiences-global-sustainability)
- BEE India's mapping of MSME pharma units puts HVAC (chillers, AHUs, pumps, cooling towers) at ~85% of electricity. Chillers + AHUs + compressors + pumps + vacuum pumps are 92%. — [BEE India, Pharma Sector Energy & Resource Mapping](https://beeindia.gov.in/sites/default/files/Pharma_Sector_Energy_and_Resource_Mapping.pdf)

**ACH reduction (in-operation)**
- Roche/Genentech results by room type:
  - Low-risk ISO 8 (corridors): 25 → 12 ACH
  - Medium-risk ISO 8 (closed process): 25 → 14 ACH
  - High-risk ISO 8 (open process): 25 → 16 ACH
  - ISO 7: 48 → 28 ACH
  - Airflow fell by 165,000 cfm, giving a 14% cut in site energy and GHG and >$678,000/yr saved.
  - Pre-screening estimated ~297,000 therms gas, 2.44 GWh electricity and >2,400 tCO2/yr, valued at $4.33 per cfm per year (2018 rates).
  — [ISPE PE, "Air Change Rate Reduction during Operation: Success at Roche/Genentech" (Jul–Aug 2023)](https://ispe.org/pharmaceutical-engineering/july-august-2023/air-change-rate-reduction-during-operation-success)
- Roche/Genentech validation method:
  - A QRM risk matrix (low/medium/high) set the length of the EMPQ.
  - Recovery test: spike 0.5 µm particles above the ISO 8 limit and require decay below 10% of the limit (a 1-log reduction) within a set time.
  - Daily viable and non-viable monitoring during requalification.
  - Staged rollout across 15 AHU systems.
  - Constraints: 6–8 ACH was judged infeasible for systems designed at 25 ACH, and a south-facing corridor needed 14 ACH because of solar gain.
  — [ISPE PE 2023](https://ispe.org/pharmaceutical-engineering/july-august-2023/air-change-rate-reduction-during-operation-success)
- Guidance ACH ranges:
  - ISPE: 6–20 ACH for CNC/Grade D, 20–40 for Grade C, 40–60 for Grade B. WHO non-sterile: 6–20 ACH.
  - The latest EU GMP revision removed the minimum ACH indication.
  - FDA guidance cites ≥20 ACH for ISO 8 support rooms. A Grade C example sized on clean-up need came to 13.2 ACH.
  - Clean-up (recovery) period: 15–20 min.
  - Annex 1 clause 53 requires the pressure cascade "under all operating conditions."
  — [ISPE PE, "Pharmaceutical Cleanroom Design & ISO 14644-16" (Sep–Oct 2021)](https://ispe.org/pharmaceutical-engineering/september-october-2021/pharmaceutical-cleanroom-design-iso-14644-16)
- ISO 14644-16 (2019) covers energy efficiency in design, commissioning and operation of new and existing cleanrooms. — [ISPE PE 2023](https://ispe.org/pharmaceutical-engineering/july-august-2023/air-change-rate-reduction-during-operation-success)

**Night/weekend setback (non-operational mode)**
- Worked example, 50% airflow at rest: fan power drops from 4.3 to 1.3 kW and fan energy from 16,601 to 5,181 kWh/yr over 3,900 at-rest h/yr. That saves 11,420 kWh/yr (~69%), by the cube law P1/P2 = (Q1/Q2)³. — [ISPE PE 2021](https://ispe.org/pharmaceutical-engineering/september-october-2021/pharmaceutical-cleanroom-design-iso-14644-16)
- ECA/GMP-compliance position:
  - Switching ventilation fully off is not advised (it would require requalification). A validated reduced-flow mode is acceptable.
  - Pressure conditions must be held at all times, with no flow reversal.
  - Particle, T and RH limits must be defined for the reduced mode.
  - Recovery time must be measured like a full failure, and both states qualified and periodically requalified.
  - Estimated saving: "about 30%" of energy cost, depending on shift model.
  — [GMP-Compliance.org (ECA), "Can the ventilation of GMP clean rooms be switched off overnight?"](https://www.gmp-compliance.org/gmp-news/can-the-ventilation-of-gmp-clean-rooms-be-switched-off-overnight)
- Merck Rahway lowered non-production rooms from 72°F to 64°F nights/weekends (a heating setback). This saved ~30,000 MBtu/yr and >1,700 tCO2/yr. — [LBNL-57260](https://www.osti.gov/servlets/purl/929403)
- Company B (European pilot) combined:
  - ACH reduction
  - demand-based ventilation
  - converting 100% fresh air to recirculation
  - unoccupied switch-off/setback
  - return-air humidity control

  Result: €120k/yr in 6 months and ~400 tCO2/yr. Company A's pilot (scheduled shutdown, supply-air reset, deadband, CO2 demand control) saved >$190k/yr for ~$100k, a ~6-month payback. — [ISPE PE 2020](https://ispe.org/pharmaceutical-engineering/march-april-2020/two-real-world-experiences-global-sustainability)

**Temperature/humidity band, supply-air reset, duct leakage, heat recovery, fans**
- Widening RH from 50/40% (summer/winter) to 60/30% lowered make-up-air cost from €1.62 to €1.43 per (m³/h)·yr. Make-up air costs about €1.5–2.0 per (m³/h)·yr. Each 1°C of excess cooling + reheat at 10,000 m³/h costs ~3.4 kWh thermal and 0.56 kWh electric. Widening the band is allowed only if product and operator comfort are confirmed unaffected. — [ISPE PE 2021](https://ispe.org/pharmaceutical-engineering/september-october-2021/pharmaceutical-cleanroom-design-iso-14644-16)
- Duct airtightness ATC 3 vs. ATC 4 saves ~2% of make-up air (~€1,500/yr for 50,000 m³/h). Openings: Q(l/s) = 840·A(m²)·√ΔP(Pa). — [ISPE PE 2021](https://ispe.org/pharmaceutical-engineering/september-october-2021/pharmaceutical-cleanroom-design-iso-14644-16)
- Other measures in the LBNL guide:
  - Discharge-air reset 55→60°F at Genentech Vacaville: ~$150k/yr.
  - VAV with ASDs: 30–50% less energy.
  - Duct-leak repair: up to 30% of HVAC energy.
  - HVAC recommissioning at Pfizer: −21% energy per degree-day. At Ethicon: 1.1-year payback.
  - HVAC controls: ~1.3-year average payback.
  - Monitoring and control systems: typically ≥5%.
  - Low-pressure-drop filters roughly halved air-handling energy in a Nutek test.
  - Cleanroom declassification at Motorola: >$150k/yr, 7-month payback.
  — [LBNL-57260](https://www.osti.gov/servlets/purl/929403)
- Heat-recovery rules of thumb (LBNL-57260):
  - Each 1°F of intake-air preconditioning cuts heating/cooling cost ~3% in 100% make-up-air areas; payback ≤3 years.
  - Heat wheel ~75% effective; heat pipes 45–65%; run-around loops 55–65%.
  - Merck run-around loop: ~265 MBtu/yr.
  — [LBNL-57260](https://www.osti.gov/servlets/purl/929403)
- AHU specific power (BEE India MSME pharma): present 0.00102 kW/CFM vs. benchmark 0.00022 kW/CFM, ~78% potential. Recommended: EC motors in AHUs and VFDs. — [BEE India](https://beeindia.gov.in/sites/default/files/Pharma_Sector_Energy_and_Resource_Mapping.pdf)

### Inferences
- Engine rules to encode:
  - (a) Measured ACH > the guidance band for the grade (e.g., Grade D/ISO 8 >20) → flag "ACH reduction candidate". Saving = fan kW × (1 − (Q₂/Q₁)³) × h + thermal saving on make-up/recirculated air (ṁ·cp·ΔT and latent load). Status stays "requires QRM + recovery test" until validated.
  - (b) Hours with no production > 0 and no validated setback mode → flag setback. Use 50% flow and the cube law, and check the pressure cascade constraint.
  - (c) Fixed RH setpoint narrower than product needs → band-widening savings via psychrometric enthalpy difference on make-up air.
  - (d) Reheat simultaneous with cooling → reheat penalty = 3.4 kWh_th + 0.56 kWh_el per °C per 10,000 m³/h.
- Unit conversion for the engine (conv.): 0.00102 kW/CFM ≈ 2.16 kW/(m³/s) SFP; 0.00022 kW/CFM ≈ 0.47 kW/(m³/s). The BEE benchmark looks low for cleanroom AHUs with terminal HEPA filters. Treat it as a general-AHU value and use an ISO 14644-16/EN 16798-type SFP class instead for cleanroom AHUs.
- **[CAIRO]** Cooling dominates (3,085 cooling degree-days °F vs. 945 heating; see Section 2). Make-up-air dehumidification (summer dew point ~22°C) and reheat are the main thermal penalties. Heat recovery's value is mostly on the cooling/latent side, so enthalpy wheels or run-around loops on 100% fresh-air systems matter more than heating-oriented heat recovery.

### Gaps
- No published Novartis / AstraZeneca / Pfizer / Sanofi / Takeda site-level kWh figures for OSD cleanroom ACH or setback were retrieved. The ISPE 2020 cases are anonymised ("top-10 pharma").
- The ISO 14644-16 text itself (SFP classes, demand-controlled filtration rules) was not retrieved; it is a paid standard.
- No primary source was found quantifying demand-controlled (particle-counter-based) ventilation savings in OSD Grade D areas.

---

## 2. Chillers & chilled-water plant (incl. Cairo free-cooling suitability)

### Takeaway
Best-practice whole plant is ~0.6 kW/TR vs. typical 0.8–1.3 kW/TR. Condenser-water temperature and CHW reset/ΔT are the main deterministic levers. **[CAIRO]** Hot, moderately dry climate (0.4% design 100°F DB / 76°F evaporative WB) means waterside free cooling is only marginally available (~1,228 h/yr below 60°F dry bulb).

### Cited Findings
- Plant benchmarks: packaged units 1.1–1.4 kW/ton. Whole chiller plant at full load 0.8–1.0 kW/ton typical. Efficient plants use 30–50% less annual energy than code-minimum, with ~48% total shown (chillers 39%, pumps 65%, towers 40%). — [LBNL Design Brief: Chiller Plant Efficiency](https://datacenters.lbl.gov/sites/default/files/Design%20Brief_Chiller%20Efficiency.pdf)
- Chiller efficiency improves ~1–2% per °F of entering condenser water below 85°F. At 65°F ECWT the chiller is 20–40% more efficient than at 85°F. — [LBNL Design Brief](https://datacenters.lbl.gov/sites/default/files/Design%20Brief_Chiller%20Efficiency.pdf)
- A VSD chiller with low ECWT averages ~30% annual savings, up to 75% at light load (York literature, as cited). — [LBNL Design Brief](https://datacenters.lbl.gov/sites/default/files/Design%20Brief_Chiller%20Efficiency.pdf)
- Pumping: a 10°F ΔT needs ~2.4 gpm/ton; 20°F needs ~1.2 gpm/ton, ~50% less pump energy. Halving flow cuts pump power to ~1/8. — [LBNL Design Brief](https://datacenters.lbl.gov/sites/default/files/Design%20Brief_Chiller%20Efficiency.pdf)
- Tower derating: a tower rated 500 tons at 71°F WB gives only ~340 tons at 78°F WB. IPLV weighting is 1%/42%/45%/12% at 100/75/50/25% load. — [LBNL Design Brief](https://datacenters.lbl.gov/sites/default/files/Design%20Brief_Chiller%20Efficiency.pdf)
- Chiller benchmark (BEE India pharma MSME): present 1.27 kW/TR vs. benchmark 0.60 kW/TR, ~52.7% potential. Chillers are the largest single saving pool (2,926 GWh of 5,521 GWh sector-wide). VFD screw chillers are recommended. — [BEE India](https://beeindia.gov.in/sites/default/files/Pharma_Sector_Energy_and_Resource_Mapping.pdf)
- Refrigeration rules (LBNL-57260):
  - Each 1°F higher evaporator temperature cuts compressor power ~3%.
  - 3 mm of condenser scale raises power 30% and cuts capacity 20%.
  - ~1 in 6 DX systems is under-charged, which can raise energy 20%.
  - Genentech chiller right-sizing saved ~$113k/yr.
  — [LBNL-57260](https://www.osti.gov/servlets/purl/929403)
- **[CAIRO]** Climate data (WMO 623660):
  - Cooling design 0.4%: 100°F DB / 69°F MCWB.
  - Evaporative design WB 0.4%: 76°F (24.4°C), MCDB 88°F.
  - Dehumidification 1%: dew point 71.6°F (~22°C), 118 gr/lb.
  - CDD65 = 3,085; HDD65 = 945.
  - Hours below 50°F DB: 214/yr; below 60°F DB: 1,228/yr.
  — [NOAA/ASHRAE Engineering Weather Data, Cairo](https://www.ncei.noaa.gov/pub/data/EngineeringWeatherData_CDROM/engwx/cairo_eg.pdf)

### Inferences
- Engine KPI: plant kW/TR = (chiller + CHW pumps + CW pumps + tower fans kW) ÷ (cooling TR). With ṁ in kg/s and ΔT in K, cooling TR = ṁ·cp·ΔT / 3.517. Benchmark bands: ≤0.6 best, 0.6–0.8 good, 0.8–1.0 typical, >1.0 poor (synthesised from LBNL and BEE).
- Savings rules:
  - CHW supply reset: ~3%/°F of evaporator rise (LBNL-57260), so ~5.4%/°C (conv.). Limit by AHU dehumidification needs: cleanroom AHUs needing ~10–12°C off-coil for dew-point control constrain CHW reset in Cairo summer.
  - Condenser optimisation: 1–2%/°F ECWT.
  - Low-ΔT syndrome: pump energy ∝ flow³.
- **[CAIRO]** Design WB of 24.4°C means a realistic minimum ECWT of ~27–29°C in summer (approach 3–4 K). Low ECWT gains exist mainly Nov–Mar. Waterside economiser hours are few: only ~1,228 h <15.5°C dry bulb, and WB is lower, but no WB bin data was retrieved. Treat free cooling as "check with hourly TMY data", not a default measure.

### Gaps
- Hourly wet-bulb bin data for Cairo, needed to compute free-cooling hours precisely, was not retrieved. A TMY/EPW file is required.
- No pharma-specific chiller benchmarks for Egypt were found.

---

## 3. Compressed air

### Takeaway
Leaks are typically 20–30% of output (some sources say 25–45%). Best practice is <10%, or <5% with ultrasonic detection. Energy rises ~1% per 2 psi (≈7% per bar), about 1.6–2% per 2 psi including unregulated demand. >80% of input power is recoverable as heat. A full program can cut compressed-air energy up to ~50%.

### Cited Findings
- Poorly maintained plants leak ~20% (range 20–30%) of capacity; well maintained is <10%.
- Leak test formulas:
  - Start/stop control: Leakage% = T×100/(T+t), with T = on-load and t = off-load minutes.
  - Other controls: Leak (cfm) = [V×(P1−P2)/(T×14.7)]×1.25.
- Leak testing should be done quarterly.
— [Compressed Air Challenge Fact Sheet 7 (2026 update)](https://www.compressedairchallenge.org/data/sites/1/media/library/factsheets2026/fact-sheet-7-compressed-air-system-leaks_updated2026.pdf)
- Leaks are typically 25–45% of air; fixing them saves up to 30%; ultrasonic programs get leakage under 5%. Implementing all actions on an unoptimised system can save up to 50%. Typical savings by measure:
  - sequencing: 25%+
  - pressure band: 2–15%
  - remote sensing: 4–15%
  - servicing: 5–20%
  - filters: 2–15%
  - drains: up to 20%
  - regulator settings: 5–30%
  - removing inappropriate uses: up to 100% of that use
  - vacuum changes: >50% of vacuum air

  Other rules from the same guide:
  - 7 → 5 barg at a regulator cuts demand 29%.
  - 0.4 bar extra filter drop costs ~2–2.5% more energy.
  - Formulas: duty cycle %DC = 100·TL/(TL+TU); QAV = QR·%DC/100; annual kWh = average kW × h.
  — [NSW Government Compressed Air Energy Savings Guide (2017)](https://www.energy.nsw.gov.au/sites/default/files/2022-08/2017_NSW_CompressedAirGuidepdf.pdf) (note the higher leak range vs. CAC/LBNL)
- Each 2 psi of discharge pressure ≈ 1% energy at full flow, ~1.6–2% including unregulated usage. >80% of electrical input becomes recoverable heat. Wire-to-work efficiency is ~10%. Pneumatic tools use 7–8× the energy of electric tools. A 1/4" personnel-cooling tube uses 15–25 hp of air. Venturi vacuum generators cost up to 5× a vacuum pump if run >30% of the time. — [US DOE/CAC, Improving Compressed Air System Performance Sourcebook v3](https://www.energy.gov/sites/prod/files/2016/03/f30/Improving%20Compressed%20Air%20Sourcebook%20version%203.pdf)
- LBNL-57260 figures:
  - Leak repair: ~20% of compressed-air energy, payback <2 months.
  - Pressure-drop minimisation: payback <3 months.
  - Heat recovery: 50–90% of recoverable energy, payback <1 year.
  - Sophisticated controls: ~12%.
  - Each 5°F cooler inlet air: ~1%.
  - Mead-Johnson: $102k/yr (4% of plant power).
  — [LBNL-57260](https://www.osti.gov/servlets/purl/929403)
- Specific-power benchmarks:
  - Industry norm for a typical single-stage lubricant-injected screw: ~22 bhp/100 acfm at 100 psig. Compare CAGI data sheets on total package kW per acfm at the same test conditions (ISO 1217 Annex C/E; 1 bar, 20°C, 0% RH). — [CAC Fact Sheet 8 (2026)](https://www.compressedairchallenge.org/data/sites/1/media/library/factsheets2026/fact-sheet-8-packaged-compressor-efficiency-ratings_updated2026.pdf)
  - BEE India pharma: present 0.18 kW/CFM vs. benchmark 0.14 kW/CFM. — [BEE India](https://beeindia.gov.in/sites/default/files/Pharma_Sector_Energy_and_Resource_Mapping.pdf)

### Inferences
- Conversions (conv.):
  - 22 bhp/100 acfm ≈ 16.4 kW/100 acfm ≈ 5.8 kW/(m³/min) shaft.
  - BEE 0.18 kW/CFM ≈ 6.4 kW/(m³/min); 0.14 kW/CFM ≈ 4.9 kW/(m³/min).
  - So engine bands at ~7 barg, system level: ≤5.5 kW/(m³/min) good, 5.5–6.5 typical, >7 poor.
- 2 psi = 0.138 bar, so 1%/2 psi ≈ 7%/bar (direct conversion). This is consistent with the user's "~7% per bar" rule. Use 7%/bar for compressor energy plus leak/unregulated flow reduction (orifice flow ∝ absolute upstream pressure) for the total.
- Leak cost = leak flow (m³/min) × specific power (kW per m³/min) × hours × tariff.
- Heat recovery: 0.8 × compressor kW × hours = available kWh_th; value it only where a heat sink exists.
- **[CAIRO]** Hot intake air (up to ~38°C) penalises output. The ~1% per 5°F rule means ducting cooler inlet air is worthwhile. Heat recovery has limited winter space-heating use, so target boiler feedwater, PW sanitisation, or reheat.

### Gaps
- No primary published part-load efficiency curves (load/unload vs. VSD) were retrieved. The DOE AIRMaster+/MEASUR control-curve tables would supply these.
- No primary data was found on typical leak rates in pharma OSD plants specifically.

---

## 4. Steam / boilers (and electrification)

### Takeaway
Classic deterministic levers each carry a published rule of thumb:
- excess-air trim: ~1% efficiency per 15% excess-air reduction
- economiser: ~1% fuel per 45°F (25°C) stack-temperature drop
- trap program: ~10%
- distribution insulation: 3–13%
- condensate return
- blowdown recovery: ~1.3%

High-temperature heat pumps can replace low-pressure steam where a waste-heat source exists, but COP falls with lift (~4.5 at a 70 K lift).

### Cited Findings
- Steam and boiler measures (LBNL-57260):
  - Boiler process control (O2/CO trim): payback ~1.7 years.
  - Excess air: ~1% efficiency per 15% excess-air reduction.
  - Flue-gas leak repair: 2–5%.
  - Right-sized boilers: 3–8% gas.
  - Maintenance: ~10%. Without maintenance, systems lose 20–30% efficiency over 2–3 years.
  - Economiser: ~1% fuel per 45°F stack drop, average payback 2.7 years.
  - Blowdown recovery: ~1.3%.
  - Steam-trap maintenance: ~10%, payback <4 months; automated monitoring adds ~5%.
  - Steam-leak repair: ~3%.
  - Distribution insulation: 3–13%.
  - Pfizer Groton condensate upgrade: −9% electricity, −8% water, ~$175k/yr.
  - Merck Elkton heat recovery: −2.85% boiler fuel, ~2,350 tCO2/yr.
  - CHP: 20–30% vs. separate production. J&J La Jolla trigeneration (2.2 MW): >90% of power, >$1M/yr.
  — [LBNL-57260](https://www.osti.gov/servlets/purl/929403)
- Boiler/thermic-fluid-heater efficiency (BEE India MSME pharma): present 61.68% vs. benchmark 75%. Recommended: economiser/APH and combustion control. — [BEE India](https://beeindia.gov.in/sites/default/files/Pharma_Sector_Energy_and_Resource_Mapping.pdf)
- Heat pumps:
  - MVR/MVC of ~60°C waste vapour to ~130°C (~70 K lift) has a COP of ~4.5. COP falls as lift rises (Carnot/Lorenz).
  - MVC covers ~0.1 to >10 bar steam (45–200°C). Heat-booster systems make 80–90°C water, flash it, then compress.
  - Integration cost can equal or exceed the heat-pump cost. Pinch analysis is recommended for choosing source/sink.
  — [EECA (NZ) High-Temperature Heat Pumps Guidance](https://www.eeca.govt.nz/assets/EECA-Resources/Product-regulations/High-temperature-heat-pumps-guidance.pdf)
- In ISPE's pharma water analysis, 80°C hot-water sanitisation can be zero-emission with an electric heater or heat pump on renewable power. Weighted-average electricity is ~4× the price of natural gas per unit energy, a key economic barrier to electrification. — [ISPE, "Cold Systems as a Solution to Decarbonize Water Purification"](https://ispe.org/node/265231)

### Inferences
- Engine KPIs and rules:
  - Boiler efficiency: indirect method per stack-loss calculation (O2%, stack T, ambient T). Rules: O2 > ~3% on gas → trim; stack T > feedwater T + ~80 K → economiser candidate.
  - Condensate return %: (condensate returned ÷ steam produced). Saving = unreturned mass × (h_condensate − h_makeup) / η_boiler + water + treatment chemicals.
  - Trap losses: survey results × an orifice-loss table (Napier equation, steam lb/h = 24.24 × P_abs(psia) × d²(in) — standard engineering relation, not retrieved from a source here) × hours.
- **[CAIRO]** An OSD plant's steam load is mainly AHU reheat/humidification, coater/FBD air heating, and PW/WFI sanitisation. Much of it is low-grade (<90°C), which suits heat pumps fed by chiller condenser heat (simultaneous cooling + heating demand year-round). A "heat-recovery chiller" rule would be: IF simultaneous CHW load and LTHW/reheat load in the same hour → recover condenser heat, COP_combined ~ COP_c + COP_h.
- Egypt gas vs. electricity price ratio must be fed into the engine; electrification is carbon-positive only when grid factor × 1/COP < gas factor × 1/η_boiler (see Section 8 for the grid factor).

### Gaps
- The DOE Steam Tip Sheet #1 (trap failure statistics and Napier table) did not load (empty archive page). The Napier constant above is standard engineering knowledge, not cited.
- No pharma OSD steam-to-heat-pump conversion case with measured COP was retrieved.

---

## 5. Purified Water / WFI

### Takeaway
Ambient (cold) storage with ozone sanitisation, and membrane-based WFI (allowed in Ph. Eur. since 2017), are the main levers. Cold WFI uses up to 50% less electricity than vapour compression and <1/10 of the energy of multi-effect distillation. Ambient loops are 5–7× cheaper and up to 80% less polluting than hot loops. RO reject recirculation can halve wastewater.

### Cited Findings
- Cold vs. hot comparison (ISPE):
  - Cold (membrane) WFI uses up to 50% less electricity than VC distillation and less than one-tenth the energy per volume of ME distillation.
  - Ambient storage/distribution loops are 5–7× less expensive and up to 80% less polluting than hot loops.
  - Membrane systems are up to 43% cheaper in capex; payback can be ~4 years.
  - VFDs on loop pumps save up to 20%.
  - Recirculating RO concentrate through a second stage (temperature/pH control) cuts drained wastewater by up to 50%.
  - Hot sub-loops >65°C can serve the few hot users.
  - Continuous ozone in ambient loops avoids heat/cool cycles and point-of-use coolers.
  - >70% of installed WFI capacity is hot, and ~80% of WFI generation relies on fossil steam.
  - Since 2017 all pharmacopoeias except the Chinese allow non-distillation WFI (per ISPE GPG 2022 Table 2.1).
  — [ISPE, "Cold Systems as a Solution to Decarbonize Water Purification"](https://ispe.org/node/265231)
- Related search results show the regulatory evolution of non-distillation WFI, but these pages were not fetched: [ECA, "WFI obtained by non-distillation methods"](https://www.gmp-compliance.org/gmp-news/wfi-obtained-by-non-distillation-methods-what-are-the-next-steps); [Manufacturing Chemist, "Revised WFI guidelines"](https://manufacturingchemist.com/revised-wfi-guidelines-offer-greater-choice-of-techniques-145673).
- Membranes use 40–55% less energy than evaporation for specific separations. Ultra-low-pressure thin-film membranes use 50% less than cellulose acetate. — [LBNL-57260](https://www.osti.gov/servlets/purl/929403)

### Inferences
- An OSD plant usually needs PW only (no WFI), so a hot PW loop (65–80°C) or a periodic thermal-sanitisation regime is the target. Rule: IF PW loop held hot continuously → evaluate ambient loop + ozone (with UV destruction before points of use). Saving = loop heat loss (UA·ΔT) + POU cooling energy + sanitisation heat cycles.
- Water KPIs:
  - RO recovery % = permeate / feed. Flag if <75% single-pass without concentrate recovery.
  - PW generated per m³ consumed (loop losses).
  - m³ water per 1,000 tablets or per tonne of product.
  - Reject reuse (cooling tower makeup, scrubbers).
- **[CAIRO]** Feed water quality (Nile/municipal) and high ambient temperature (warm loop temperature, harder microbial control in ambient loops) need validation. Higher ambient water temperature raises RO flux at lower pressure but raises microbial risk. Ozone at ambient conditions is the usual answer.

### Gaps
- The Mettler-Toledo ozone-vs-hot sanitisation page failed to load. No quantified ozone-vs-thermal kWh figure was retrieved.
- No published PW/WFI m³-per-unit benchmark for OSD plants was found.

---

## 6. Process equipment (tablet press, granulation/FBD, coaters)

### Takeaway
Process air heating in coaters and fluid-bed dryers is the main thermal process load. Exhaust-to-supply heat recovery can cut coater thermal energy up to ~50% (≈20% of the coater's total), and suppliers claim up to 60% for fluid-bed processes. Model-based optimisation of wet-granulation lines showed 72–83% energy reductions in simulation.

### Cited Findings
- Romaco Tecpharm energy-recovery system for tablet coaters:
  - Cross-flow plate exchanger in the AHU cuts thermal energy by up to 50%, ≈20% of total coater energy.
  - Case: inlet air dehumidified to ~10°C, preheated to 35–40°C by the exchanger, then heated to ~70°C. The heating ΔT drops from ~60 K to ~30 K, and exhaust falls from 45–50°C to ~20°C.
  - The HMI monitors kWh and CO2 saved.
  — [Romaco/Express Pharma, Sept 2024](https://www.romaco.com/files/website/07_Partner-References-Publications/Publications/2024/Files/EN_ERS-Tecpharm_Express-Pharma_September-2024-1.pdf)
- Fluid-bed heat recovery is claimed at "up to 60% energy saving" (headline only; article not fetched). — [Express Pharma via Magzter, "Heat recovery in fluid bed processes: up to 60% energy saving"](https://www.magzter.com/en/stories/health/Express-Pharma/HEAT-RECOVERY-IN-FLUID-BED-PROCESSES-UP-TO-60-ENERGY-SAVING)
- Optimising a wet-granulation flowsheet model cut energy 71.7% (optimised batch) and 83.3% (optimised continuous) vs. nominal batch operation. No unit-operation kWh figures were given in the abstract. — [Optimization of key energy and performance metrics for drug product manufacturing (PubMed 36521636)](https://pubmed.ncbi.nlm.nih.gov/36521636/)
- Motors and drives (LBNL-57260):
  - Premium-efficiency motors are economical above ~2,000 h/yr. Rewind only if cost <60% of a new motor (0.5–1% loss).
  - Predictive maintenance: 2–30% of motor-system energy.
  - Pump right-sizing: 15–25%. Impeller trim example: −26%.
  — [LBNL-57260](https://www.osti.gov/servlets/purl/929403)
- Vacuum pumps (BEE India): 0.044 vs. 0.0264 kWh/m³ (~40% potential). Oil-sealed screw vacuum pumps can save up to 50% over fixed-speed units. — [BEE India](https://beeindia.gov.in/sites/default/files/Pharma_Sector_Energy_and_Resource_Mapping.pdf)

### Inferences
- Engine rules:
  - Coater/FBD process-air heating kWh = ṁ_air·cp·(T_inlet − T_after-dehum) × batch hours. If no exhaust heat recovery → saving = ε × ṁ·cp·(T_exhaust − T_supply-in) with ε ~0.5–0.7 (plate HX).
  - Idle/standby energy of tablet presses, coaters and dust collectors between batches. Rule: equipment kW > threshold while OEE status = idle → idle-loss kWh.
  - Dust-collector and process exhaust fans on VFD.
- Batch-level energy KPIs (kWh per batch, kWh per kg granulate, kWh per 1,000 tablets) should be derived by linking energy meters to MES/batch records. No public OSD benchmark was found (see Gaps).

### Gaps
- No public kWh per batch / per kg benchmarks for tablet presses, FBDs or coaters were retrieved.
- The fluid-bed 60% figure is a vendor headline only.

---

## 7. Solar PV, renewables & Egypt-specific rules

### Takeaway
Egypt has excellent irradiance (~1,970–3,200 kWh/m²/yr north to south). Cairo's optimal fixed tilt is ~26° south. Net metering was paused in Oct 2025 and resumed under Circular 4 of 2026, now decided case by case by distribution companies, with a 25% local-component rule. A Cairo-specific PVOUT should be taken from Global Solar Atlas/PVGIS rather than the rough figure below.

### Cited Findings
- Egypt irradiance is ~1,970–3,200 kWh/m²/yr (north to south).
- Net-metering history:
  - Circular 3/2017: single-system cap 20 MW.
  - Circular 2/2020: 300 MW national cap; per-distributor DRE ≤1.5% of its peak.
  - Circular 6/2022: 1,000 MW national cap; 30 MW per user (25 MW per project). Plants on adjacent land were allowed.
  - Net metering halted Oct 2025 and resumed with Circular 4/2026: case-by-case approval by each distribution company, a 25% local-component rule and maintenance rules.
  - Circular 5/2026: binding grid-connection timeline and BESS licensing.
- Tariffs cited at 1–5.7 US¢/kWh.
— [Greenpeace MENA, Decentralized Renewable Energy in Egypt (Oct 2026)](https://www.greenpeace.org/static/planet4-mena-stateless/2026/11/d42c5d7d-decentralized-renewable-energy-final-oct-26-2026.pdf)
- Cairo, 1 kWp fixed at 26° south (year-round optimum), seasonal average-day yields:
  - summer 8.45 kWh/day
  - autumn 5.62 kWh/day
  - spring 7.53 kWh/day
  - winter 4.01 kWh/day

  Based on NASA POWER 2021. — [ProfileSolar, Cairo](https://profilesolar.com/locations/Egypt/Cairo/)
- PVOUT (Solargis/World Bank) is defined as long-term specific yield in kWh/kWp. Standard loss assumptions: soiling 3.5%, other losses 7.5%; degradation 0.8% in year 1 then 0.5%/yr. — [World Bank/ESMAP, Global Photovoltaic Power Potential by Country](https://documents1.worldbank.org/curated/en/466331592817725242/text/Global-Photovoltaic-Power-Potential-by-Country.txt)
- Egypt installed ~800 MW of solar in 2025 (headline). — [pv magazine, May 2026](https://www.pv-magazine.com/2026/05/11/egypt-installs-800-mw-of-solar-in-2025/)
- 2026 tariff moves:
  - Residential higher brackets +16–28% (first six tiers unchanged).
  - Commercial +20–91%; the earlier Aug 2024 round was +23.5–46% commercial.
  - Industrial rates were not given in the article.
  — [Zawya, "Understanding Egypt's electricity tariff increases"](https://www.zawya.com/en/economy/north-africa/understanding-egypts-electricity-tariff-increases-mmvvqa6k)

### Inferences
- Averaging ProfileSolar's seasonal values gives ~6.4 kWh/kWp/day ≈ 2,340 kWh/kWp/yr (conv.). This looks high for a fixed-tilt system after soiling, temperature and inverter losses. In a hot, dusty Cairo setting, expect ~10%+ of losses on top. The engine should store PVOUT as a site parameter imported from Global Solar Atlas/PVGIS, with a soiling factor (≥3.5%, higher in Cairo dust) and a high-temperature derate.
- Rooftop PV sizing rule: PV kWp ≤ min(roof area / ~6–7 m² per kWp, daytime base load, the net-metering cap per the current circular). A typical OSD plant's daytime HVAC base load absorbs most PV output, which limits export exposure under uncertain net-metering rules.
- Thermal storage (chilled-water/ice) fits Cairo if Egypt applies a peak/off-peak tariff to the site's voltage level. The current industrial tariff structure must be entered manually (gap below).

### Gaps
- Current (2026) Egyptian industrial tariffs (HV/MV/LV, EGP/kWh, any time-of-use) were not found in a primary source. The EgyptERA tariff schedule should be consulted.
- No authoritative Cairo PVOUT (Global Solar Atlas) figure was retrieved; the World Bank text was truncated before Egypt.
- Private PPA/wheeling rules for industrial offtakers were not covered by the sources found.

---

## 8. Industry benchmarks (energy/water intensity) & carbon factors

### Takeaway
No public, normalised OSD benchmark (kWh/m², kWh per 1,000 tablets, m³ per unit) was found in primary sources. The engine should use internal baselines (regression vs. production and cooling degree-days, per ISO 50006) plus equipment-level benchmarks (kW/TR, kW/(m³/min), SFP, boiler %) rather than whole-site intensity. Egypt grid factor: 0.411–0.483 tCO2/MWh (UNFCCC harmonised, 2019 publication).

### Cited Findings
- Equipment-level "present vs. benchmark" values (BEE India MSME pharma):
  - Chiller: 1.27 → 0.60 kW/TR
  - AHU: 0.00102 → 0.00022 kW/CFM
  - Air compressor: 0.18 → 0.14 kW/CFM
  - Pump efficiency: 50% → 70%
  - Vacuum: 0.044 → 0.0264 kWh/m³
  - Boiler: 61.68% → 75%

  Sector electrical saving potential is 34% of the upgraded utilities' baseline; thermal is 22.9%. — [BEE India](https://beeindia.gov.in/sites/default/files/Pharma_Sector_Energy_and_Resource_Mapping.pdf)
- ENERGY STAR has a pharmaceutical-manufacturing sector page and an "Energy 11" plant benchmarking scheme. Content not fetched; presence noted from search. — [ENERGY STAR Pharmaceutical Manufacturing](https://www.energystar.gov/buildings/market-sector/pharmaceutical-manufacturing); [ENERGY STAR Energy 11](https://www.energystar.gov/industrial_plants/measure-track-and-benchmark/energy-star-energy-11)
- Egypt combined-margin grid emission factor: 0.411 tCO2/MWh (firm energy / energy efficiency projects) and 0.483 tCO2/MWh (intermittent: solar, wind). — [UNFCCC Harmonized Grid Emission Factor dataset v2.0 (Jul 2019)](https://unfccc.int/sites/default/files/resource/Harmonized_Grid_Emission_factor_data_set.pdf)
- An IEA 2025 emission-factor dataset exists for Egypt but is paywalled (Climatiq shows placeholder values). — [Climatiq/IEA](https://www.climatiq.io/data/emission-factor/feaad51b-da6c-47b0-81ff-09c0ee145fab)
- Monitoring and control systems typically save ≥5%. Wyeth Campinas cut electricity 48% and utility cost 10% via monitoring/control. — [LBNL-57260](https://www.osti.gov/servlets/purl/929403)

### Inferences
- For energy-efficiency savings use the 0.411 factor (the UNFCCC convention for EE projects). For PV-displaced electricity use 0.483. Flag the data vintage (pre-2019) and allow override with the latest Egypt BTR / IEA factor. Scope 1 factors (natural gas, diesel) should come from IPCC 2006 defaults. Not retrieved here; the standard IPCC defaults are ~56.1 tCO2/TJ for natural gas and ~74.1 tCO2/TJ for diesel, which must be verified before use.
- Baseline method: an ISO 50001/50006 EnPI regression, kWh = a + b·production + c·CDD. Savings are reported as the deviation from the baseline (IPMVP Option B/C). This is what makes the engine deterministic and auditable.

### Gaps
- No public OSD-specific site intensity benchmarks (kWh/m², kWh/1,000 tablets, m³ water/unit) were found.
- Company sustainability reports (Novartis, AZ, Pfizer, Sanofi, Takeda) were not mined in this pass for intensity KPIs. Their intensities are usually per revenue or absolute, not per unit.
- Egypt's latest grid factor (BTR1, 2025) was not extracted.

---

## 9. Reusable calculation logic (DOE MEASUR / AIRMaster+ / PHAST / SSAT-style)

### Takeaway
The engine can reuse a small set of physics-based formulas, all evidenced above:
- fan/pump affinity laws (cube law)
- leak tests (start/stop and pressure-decay)
- the 1%/2 psi rule
- excess-air and stack-loss rules
- the ~3%/°F evaporator rule
- condenser-temperature rules
- psychrometric make-up-air enthalpy
- heat-recovery effectiveness

Each saving should be expressed as (baseline − proposed) × hours × tariff, with emission factors applied.

### Cited Findings
- Fan cube law P1/P2 = (Q1/Q2)³ (example: 50% flow cuts power ~69% after losses). Opening leakage Q = 840·A·√ΔP. — [ISPE PE 2021](https://ispe.org/pharmaceutical-engineering/september-october-2021/pharmaceutical-cleanroom-design-iso-14644-16)
- Leak-test formulas (start/stop and pressure-decay with ×1.25 correction). — [CAC Fact Sheet 7](https://www.compressedairchallenge.org/data/sites/1/media/library/factsheets2026/fact-sheet-7-compressed-air-system-leaks_updated2026.pdf)
- Duty-cycle and average-flow formulas. — [NSW Compressed Air Guide](https://www.energy.nsw.gov.au/sites/default/files/2022-08/2017_NSW_CompressedAirGuidepdf.pdf)
- Pressure rule (1%/2 psi; 1.6–2% with unregulated demand) and >80% heat recoverable. — [DOE Compressed Air Sourcebook](https://www.energy.gov/sites/prod/files/2016/03/f30/Improving%20Compressed%20Air%20Sourcebook%20version%203.pdf)
- Boiler (1%/15% excess air; 1%/45°F stack), refrigeration (3%/°F evaporator), heat recovery (3%/°F intake; effectiveness by device). — [LBNL-57260](https://www.osti.gov/servlets/purl/929403)
- Chiller ECWT (1–2%/°F), ΔT pumping, IPLV weights. — [LBNL Chiller Design Brief](https://datacenters.lbl.gov/sites/default/files/Design%20Brief_Chiller%20Efficiency.pdf)

### Inferences
- Recommended engine architecture for deterministic rules, each with: KPI definition → benchmark band (source) → trigger → savings formula → uncertainty range (low/typical/high from the cited ranges) → GMP gate (none / change control / QRM + requalification) → capex/payback field → CO2 conversion.
- GMP gating is essential in pharma. HVAC ACH/setback/RH band measures and PW loop changes need change control and validation. Compressed-air leak repair, boiler trim and chiller-plant optimisation are usually non-GMP-impacting (except where clean compressed air is a product-contact utility).
- **[CAIRO]** The climate parameters (CDD, design WB, dew point) must come from a stored TMY/EPW file so that weather-dependent rules (free cooling, ECWT reset, PV yield, heat-recovery value) are computed hour by hour rather than as fixed percentages.

### Gaps
- MEASUR/AIRMaster+/PHAST/SSAT internal algorithms and default tables were not fetched. These are open-source (DOE MEASUR on GitHub), and the report writer should note they exist as a reference implementation without citing specific internals from this research.
