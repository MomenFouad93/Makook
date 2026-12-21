# How McKinsey (and peers) deliver plant-level energy, water, carbon and resource-productivity optimization: reverse-engineered method

Research date: 2026-12-21. Sources fetched directly unless noted. "Inference" = reasoning by the researcher, not stated by the source.

## Q1. McKinsey's named products/platforms in this space: what each does, inputs, outputs, and what still exists in 2025-2026

### Takeaway
The only McKinsey software product verified in this space is **Catalyst Zero**, a company-wide carbon tool: baseline, then MACC, then targets, then tracking, built on a lever library and ML mapping of activities to emission factors. Its page was still live in Dec 2026. Plant-level energy work is delivered as a consulting methodology called **Resource-Productive Operations (RPO)**, which combines lean, theoretical limit, profit per hour, holistic and circular thinking, not as a sold software product. The **Global Lighthouse Network** is run by WEF with McKinsey. In Jan 2026 it launched an AI benchmarking platform called **Lumina**. Names such as "Planet Lab", "Decarbonization Pathway Optimizer" and "Energy Insights" could NOT be verified as current plant-energy products (see Gaps).

### Cited Findings
**Catalyst Zero (McKinsey Sustainability)**
- Official launch on 13 July 2022. Described as an end-to-end solution to "find and remove carbon" from operations: establish the footprint, evaluate options, set targets, and track execution and impact. Uses an "AI-driven mapping engine to match emissions to decarbonization levers" and compares monetary and emission impacts side by side. — [McKinsey blog, 13 Jul 2022](https://www.mckinsey.com/about-us/new-at-mckinsey-blog/new-mckinsey-product-helps-clients-accelerate-decarbonization)
- Client example: a global company used it to find which of its ~300 manufacturing sites emit the most, and set a plan to cut emissions 27%. — [McKinsey blog, 13 Jul 2022](https://www.mckinsey.com/about-us/new-at-mckinsey-blog/new-mckinsey-product-helps-clients-accelerate-decarbonization)
- Four-step approach: **Baseline** (carbon footprint), **Value** (reduction potential plus financial costs and benefits), **Plan** (targets and detailed plans), **Act** (adjust the plan with "automated reporting and full transparency"). Targets are aligned to SBTi, GHG Protocol, TCFD, CDP and GRI. Modules include "Value Chain Twin" and a zero-carbon product module. The MACC tool "leverages data ingestion and machine learning to reduce manual work." — [Catalyst Zero page](https://www.mckinsey.com/capabilities/sustainability/how-we-help-clients/catalyst-zero)
- Case numbers on that page:
  - A pharma company found >4,500 kt CO2 to cut from its supply chains and is on track for a 28% Scope 3 reduction by 2030.
  - An industrial components maker is targeting a 25% cut in purchased-goods emissions by 2030.
  - A logistics company targets a 27% carbon-intensity reduction.
  - AGCO automated its cost-curve building.
  — [Catalyst Zero page](https://www.mckinsey.com/capabilities/sustainability/how-we-help-clients/catalyst-zero)
- "Automating MACC generation" page:
  - **Data pipeline:** collects data from "any major data source system" (ERP, cloud, local), on a schedule; the data is cleaned and converted to a unified format.
  - **Baseline:** an ML model maps activities to "proprietary emission factor values using a semantic language model", which produces the baseline.
  - **Lever library:** cites "more than 1,250 business cases across more than 750 value chains".
  - **MACC:** the tool "calculates abatement potential and cost" (method not disclosed).
  - **Scenarios:** users can "build your own pathway scenarios" against BAU or a target trajectory, to find the "cost-optimal way" to a target.
  - **Outputs:** MACC visualization, a web dashboard for abatement and cost, and prioritization of immediate vs. longer-term actions.
  — [Catalyst Zero: Automating MACC generation](https://www.mckinsey.com/capabilities/sustainability/how-we-help-clients/catalyst-zero/automating-macc-generation)
- Microsoft partnership, 12 Sep 2022: Microsoft Sustainability Manager (data collection and baseline) is integrated with Catalyst Zero (planning and execution engine). An ongoing data feed checks whether forecasted impacts happen. Draws on "tens of thousands" of emission factors and levers across >70 sectors to generate a company-specific MACC. — [McKinsey blog, 12 Sep 2022](https://www.mckinsey.com/about-us/new-at-mckinsey-blog/mckinsey-and-microsoft-join-forces-to-accelerate-decarbonization-transformations)
  - Note the inconsistency in library size: "1,250 business cases / 750 value chains" vs. "tens of thousands of emission factors and levers". The second figure likely counts emission factors and levers together.

**Resource-Productive Operations (RPO): the plant-level consulting method**
- Hammer & Somers (McKinsey, Oct 2021) set out "five core beliefs" of RPO, building on their Feb 2016 handbook *Unlocking Industrial Resource Productivity* — [McKinsey, 18 Oct 2021](https://www.mckinsey.com/capabilities/operations/our-insights/industrial-resource-productivity-and-the-road-to-sustainability):
  - **Think lean:** eliminate waste, empower the frontline, and extend lean tools to energy recovery and waste reuse.
  - **Think limits:** compare current performance with the theoretical maximum efficiency. The gap is the "loss bridge", and this avoids the "benchmarking trap" of comparing only with peers.
  - **Think profit per hour:** one metric that includes sustainability revenues and costs (energy sales, emissions, waste, water, offsets), with real-time optimization including AI control.
  - **Think holistic:** combine technical changes with management systems, incentives, skills and behavior.
  - **Think circular:** take-back, remanufacturing, recycled material, and life-cycle analysis (LCA).
- Tools named in the same article: profit-per-hour model; loss bridge / theoretical-limit analysis; advanced analytics and AI (neural networks) for real-time control; "databases of energy-efficiency levers with automated business cases"; a lean toolkit; energy-efficiency centers of excellence; LCA. — [McKinsey, 2021](https://www.mckinsey.com/capabilities/operations/our-insights/industrial-resource-productivity-and-the-road-to-sustainability)
- Still active in 2026: McKinsey published "From ineffective audits to energy excellence" (10 Mar 2026; Ken Somers, Brussels, and Przemyslaw Leszczynski, Wroclaw). The preview says traditional energy audits have "diminishing returns" and give few actionable insights into losses across complex production systems. The full method is in a 7-page PDF that was not accessible. — [McKinsey, Mar 2026](https://www.mckinsey.com/capabilities/operations/our-insights/from-ineffective-audits-to-energy-excellence)

**Global Lighthouse Network (WEF with McKinsey)**
- In Jan 2026 WEF recognized 23 new sites and launched **Lumina**, an "AI-powered industrial intelligence platform". It combines eight years of GLN data, the Lighthouse Operating System frameworks, and insights from more than 1,000 transformations. It helps leaders benchmark performance, prioritize investments and scale proven use cases. The report draws on more than 220 Lighthouse sites in more than 30 countries. — [WEF press, 15 Jan 2026](https://www.weforum.org/press/2026/01/global-lighthouse-network-recognizes-23-new-sites-launches-ai-platform-for-industrial-transformation/)
- As of Sep 2025: 201 sites, more than 30 countries, 35 sectors, and over 1,000 solutions deployed. — [WEF press, 16 Sep 2025](https://www.weforum.org/media/global-lighthouse-network-2025-world-economic-forum-recognizes-12-new-sites-driving-holistic-transformation-in-manufacturing/)

**Peers for contrast**
- **BCG CO2 AI:** quantifies CO2e, water, waste, air pollution and more across the value chain, with recommendations across Scopes 1-3. Co-developed with CDP as the "CO2 AI Product Ecosystem" for product-level (Scope 3) data sharing. — [BCG press](https://www.bcg.com/press/10february2022-bcg-cdp-build-tech-platform-scope-3-data-accelerate-decarbonization)
  - It became a standalone software company in Sept 2023 (press URL dated 13 Sep 2023). — [BCG press](https://www.bcg.com/press/13september2023-co2-ai-now-standalone-software-company); [Silicon Canals](https://siliconcanals.com/bcgs-co2-ai-becomes-independent/)

### Inferences
- McKinsey splits this work across two layers:
  - **Corporate carbon accounting and MACC software (Catalyst Zero):** top-down, emission-factor driven, ML-assisted for data mapping.
  - **Plant-level physics and lean diagnostics (RPO, theoretical limit, loss bridge, profit per hour):** consultant-delivered, partly in spreadsheets and analytics, plus a lever/business-case database.
- No public McKinsey product does live BMS/EMS ingestion plus deterministic thermodynamic best-practice calculation at plant level. That is the white space the user's platform would occupy.
- Both McKinsey (Catalyst Zero) and BCG (CO2 AI) built software that leans on emission-factor databases and Scope 3. Neither publicly positions itself as an engineering-grade utility optimizer (steam, compressed air, HVAC, chillers, PW/WFI).

### Gaps
- "McKinsey Planet Lab", "Decarbonization Pathway Optimizer", and "Energy Insights" as plant energy tools: no primary source found in this session. Do not cite them as current products without verification.
- QuantumBlack industrial energy-optimization product details (e.g., closed-loop AI control) were not fetched in this session. The 2021 RPO article does mention neural-network real-time control.
- The full method in the Mar 2026 "audits to energy excellence" PDF was not accessible.

## Q2. How the MACC is built (formula, discount rate, ordering, overlap) and known critiques

### Takeaway
McKinsey's published method defines abatement cost per tonne as **(full cost of the low-CO2 alternative − full cost of the reference solution) ÷ (emissions of the reference − emissions of the alternative)**. It is computed from a societal perspective at a 4% real discount rate, excluding taxes, subsidies and transaction costs. Levers are ranked from cheapest to most expensive, and McKinsey itself calls strict-order implementation "highly optimistic". The academic critique (Kesicki & Ekins 2012) focuses on interactions, double counting, baseline inconsistency, non-financial costs, uncertainty, and intertemporal dynamics.

### Cited Findings
- **Formula:** "Abatement cost = [Full cost of CO2e efficient alternative] – [Full cost of reference solution]", divided by the difference in CO2e emissions between the alternative and the reference. — [McKinsey, Pathways to a Low-Carbon Economy v2 (2009), methodology appendix](https://mckinsey.com/~/media/mckinsey/dotcom/client_service/sustainability/cost%20curve%20pdfs/pathways_lowcarbon_economy_version2.ashx)
- **Discount rate:** "Societal interest rate of 4 percent per annum", based on "the real long-term government bond rate of 4 percent". — [Pathways v2](https://mckinsey.com/~/media/mckinsey/dotcom/client_service/sustainability/cost%20curve%20pdfs/pathways_lowcarbon_economy_version2.ashx)
- **Exclusions:** societal perspective that excludes taxes and subsidies; transaction and program costs excluded; firm-level costs would differ. — [Pathways v2](https://mckinsey.com/~/media/mckinsey/dotcom/client_service/sustainability/cost%20curve%20pdfs/pathways_lowcarbon_economy_version2.ashx)
- **Energy prices:** oil at $60/bbl (IEA WEO 2007). Lever savings are based on projected prices of the fuels consumed. — [Pathways v2](https://mckinsey.com/~/media/mckinsey/dotcom/client_service/sustainability/cost%20curve%20pdfs/pathways_lowcarbon_economy_version2.ashx)
- **Lever inclusion criteria:** technologically proven; credibly below €60/tCO2e in 2030; able to have a major abatement impact by 2030. — [Pathways v2](https://mckinsey.com/~/media/mckinsey/dotcom/client_service/sustainability/cost%20curve%20pdfs/pathways_lowcarbon_economy_version2.ashx)
- **Curve construction and ordering:**
  - Each bar's height is a weighted average cost across sub-opportunities, regions and years.
  - Levers are ranked from lowest to highest cost.
  - Assuming implementation in strict order is "highly optimistic".
  - Behavioral potential was estimated after all technical levers were applied, i.e., in sequence.
  - BAU totals sum only direct emissions, while abatement totals include indirect savings.
  — [Pathways v2](https://mckinsey.com/~/media/mckinsey/dotcom/client_service/sustainability/cost%20curve%20pdfs/pathways_lowcarbon_economy_version2.ashx)
- **Headline 2030 figures (historical, 2009):** ~38 GtCO2e/yr technical abatement below €60/t, against 70 Gt BAU. The average cost is ~€4/t and the total ~€150bn, or €200-350bn/yr once transaction costs of €1-5/t are added. — [Pathways v2](https://mckinsey.com/~/media/mckinsey/dotcom/client_service/sustainability/cost%20curve%20pdfs/pathways_lowcarbon_economy_version2.ashx)
- The original US cost curve was 2007 ("Reducing US greenhouse gas emissions: how much at what cost?"). — [Wikipedia: Marginal abatement cost](https://en.wikipedia.org/wiki/Marginal_abatement_cost)
- **Critique, Kesicki & Ekins (Climate Policy 12(2), 2012), "Marginal abatement cost curves: a call for caution"** — [IDEAS/RePEc abstract](https://ideas.repec.org/a/taf/tcpoxx/v12y2012i2p219-236.html):
  - **General shortcomings:** ancillary benefits are omitted; uncertainty is handled poorly; intertemporal dynamics are missing; assumptions lack transparency.
  - **Expert-based (measure-by-measure) curves, additionally:** interactions between measures are ignored; non-financial costs are ignored; the baseline may be inconsistent; double counting is possible; behavioral factors are treated narrowly.
  - **Recommendation:** use MAC curves cautiously, examine the assumptions, and consider non-financial costs, uncertainty and path dependencies.
  - Earlier UCL working paper: Ekins, Kesicki & Smith (2011). — [UCL](https://www.ucl.ac.uk/bartlett/sustainable/publications/2011/jan/marginal-abatement-cost-curves-call-caution)
- Other cited critiques:
  - Negative-cost options can bias the ranking.
  - Curves shouldn't be read as supply curves, because the options "would take decades to implement".
  - See also Vogt-Schilb & Hallegatte (Energy Policy 2014): "When starting with the most expensive option makes sense".
  — [Wikipedia](https://en.wikipedia.org/wiki/Marginal_abatement_cost); [World Bank WP 5803](https://ideas.repec.org:443/p/wbk/wbrwps/5803.html)

### Inferences
These are standard engineering-economics steps that a replicating engineer would use, consistent with McKinsey's "full cost" definition. Exact McKinsey spreadsheet steps are not public.
- **Annualize capex with the capital recovery factor:** CRF = r(1+r)^n / ((1+r)^n − 1).
- **Cost per tonne:** MAC_i = [CRF·Capex_i + ΔO&M_i − ΔEnergyCost_i] / ΔCO2e_i, in €/t per year.
  - ΔCO2e_i = Σ (energy saved by carrier × emission factor of that carrier).
  - Grid factors must be location-based for Egypt and/or market-based for PPAs.
- **Corporate vs. societal view:** for a firm (the user's case), use the corporate WACC or hurdle rate and include taxes and tariffs. Show both views, as McKinsey's 4% societal figures understate firm-level cost.
- **Handling interactions deterministically:** apply levers sequentially in MAC order and recompute each lever's residual savings on the updated baseline.
  - Example: steam-leak repair reduces the steam load available to a heat pump.
  - Example: grid decarbonization or a solar PPA shrinks the CO2 benefit of later electrical-efficiency levers.
  - This is the standard fix for the double counting flagged by Kesicki & Ekins.
- **Add constraints that MACCs ignore:** capex budget per year, GMP change-control or validation lead time (in pharma, utility changes need requalification), and mutually exclusive levers (e.g., heat pump vs. biomass boiler for the same load).
- With those constraints, the problem becomes a small mixed-integer optimization (knapsack or pathway), which is deterministic and solvable offline.

### Gaps
- The exact McKinsey treatment of interactions in the 2009 curve (beyond the "implemented in order" note) was not in the excerpt retrieved.
- Catalyst Zero's internal cost-per-tonne algorithm is not disclosed.

## Q3. The "theoretical limit / technical limit / entitlement" approach and quantifying the gap

### Takeaway
McKinsey's signature plant-level idea is to measure losses against the **theoretical limit**, defined as "the level of resource efficiency that the process could achieve under perfect conditions", rather than against peers. The gap is decomposed into a **loss bridge** and visualized with value-stream maps and Sankey diagrams. Public articles describe the concept and results but not the formulas.

### Cited Findings
- **Definition:** theoretical limit = "the level of resource efficiency that the process could achieve under perfect conditions". The gap between the limit and actual consumption is labeled a loss, and the authors argue this framing motivates people more than simply "reducing consumption". — [McKinsey Quarterly, "More from less", Aug 2015, Hammer & Somers](https://mckinsey.com/capabilities/operations/our-insights/more-from-less-making-resources-more-productive)
- **Value-stream mapping:** products are followed through the process and shown as a Sankey diagram of inputs and losses. — [McKinsey 2015](https://mckinsey.com/capabilities/operations/our-insights/more-from-less-making-resources-more-productive)
- **Think limits:** compare with the theoretical maximum efficiency, call the gap the "loss bridge", and avoid the "benchmarking trap". — [McKinsey 2021](https://www.mckinsey.com/capabilities/operations/our-insights/industrial-resource-productivity-and-the-road-to-sustainability)
- **Theoretical-limit analysis in practice:** at a chemical manufacturer it found process-control improvements, thermodynamic energy losses, and mechanical-equipment optimization. A European chemical company compared theoretical minimum raw material per stage with actual use, and found up to 30% of raw-material inputs wasted and >€50m/yr savings. Loss mapping and statistical analysis were used on a pharma company's biological reactors. — [McKinsey Quarterly, "Bringing lean thinking to energy", Feb 2014](https://www.mckinsey.com/capabilities/operations/our-insights/bringing-lean-thinking-to-energy)
- Glass furnaces showed a 20-40% gap to theoretical performance; losses were cut by up to half, worth ~€1.5m/yr at two pilot furnaces. Loss drivers were grouped into load, operation, condition and design. — [McKinsey 2021](https://www.mckinsey.com/capabilities/operations/our-insights/industrial-resource-productivity-and-the-road-to-sustainability)
- **Profit per hour:** compare products by margin per hour of bottleneck equipment rather than per tonne. — [McKinsey 2015](https://mckinsey.com/capabilities/operations/our-insights/more-from-less-making-resources-more-productive)
- Further detail is pointed to the book *Resource-Productive Operations* (Hammer & Somers). — [McKinsey 2015](https://mckinsey.com/capabilities/operations/our-insights/more-from-less-making-resources-more-productive)

### Inferences
Below is a deterministic reconstruction for a pharma utilities context. It is the researcher's engineering translation; McKinsey does not publish these equations.
- **Limit hierarchy.** Model three nested references per energy service:
  1. Theoretical limit (physics minimum).
  2. Technical limit (best available technology, BAT).
  3. Operational best (the site's own best demonstrated performance, e.g., best-week or best-shift).
  Then: Actual − Operational best = discipline/control loss; Operational best − Technical = equipment/design loss; Technical − Theoretical = unavoidable or technology-frontier loss. These form the "loss bridge" bars.
- **Example limits:**
  - HVAC: minimum air changes per hour (ACH) required by the cleanroom grade, with occupancy setback.
  - Steam: sensible plus latent heat actually required by the process, divided by best boiler efficiency.
  - Compressed air: actual end-use demand at minimum required pressure, versus generated volume (gap = leaks, artificial demand, pressure-band losses).
  - Chilled water: minimum lift for the Carnot COP versus actual kW/TR.
  - Purified water: theoretical permeate recovery versus actual reject and sanitization water.
- **Loss categories:** the 2021 furnace taxonomy (load, operation, condition, design) maps well onto utilities.
  - Load: demand above need.
  - Operation: setpoints and schedules.
  - Condition: fouling, leaks, failed traps.
  - Design: oversized or obsolete equipment.

### Gaps
- No public McKinsey formula sheet for theoretical limits per equipment type. The 2016 handbook and the *Resource-Productive Operations* book were not accessible in this session.

## Q4. Rapid energy/resource diagnostic: data request, baseline, energy balance/Sankey, loss tree, prioritization, value at stake, waves

### Takeaway
Public material confirms the building blocks: value-stream and Sankey loss mapping, loss bridges, lever databases with automated business cases, frontline lean initiatives, and profit per hour. It also confirms typical outcomes: 10-30 initiatives per site, 7-13% energy reduction, about one-third of the net-zero path from frontline actions. The exact McKinsey data-request template, prioritization matrix and wave plan are not published.

### Cited Findings
- Chemicals lean energy program: 10-30 initiatives per site, 7-13% energy reduction, almost $50m annual savings. — [McKinsey 2021](https://www.mckinsey.com/capabilities/operations/our-insights/industrial-resource-productivity-and-the-road-to-sustainability)
- Frontline actions deliver about one-third of the path to net zero: 10% from cost-free procedure changes, and the rest from investments with payback under two years. Carbon can be cut by up to one-third in three to five years. — [McKinsey 2021](https://www.mckinsey.com/capabilities/operations/our-insights/industrial-resource-productivity-and-the-road-to-sustainability)
- Typical frontline levers: repairing leaking steam traps, adjusting boiler excess O2, enforcing correct machine settings. Oil and gas levers: asset selection, equipment speed, storage capacity, pressure losses, giving 15-25% savings with 2-5 year payback. — [McKinsey 2021](https://www.mckinsey.com/capabilities/operations/our-insights/industrial-resource-productivity-and-the-road-to-sustainability)
- Energy use "could potentially fall by up to 30%". Energy is up to 15%+ of production cost for upstream manufacturers. — [McKinsey 2014](https://www.mckinsey.com/capabilities/operations/our-insights/bringing-lean-thinking-to-energy)
- Traditional energy audits now give "diminishing returns" and few actionable insights into losses across complex systems (Mar 2026). — [McKinsey 2026](https://www.mckinsey.com/capabilities/operations/our-insights/from-ineffective-audits-to-energy-excellence)
- Free public analogs for replication:
  - LBNL Facility Sankey Tool user guide (2025). — [LBNL](https://industrialapplications.lbl.gov/sites/default/files/2025-03/User%20Guide%20for%20Facility%20Sankey%20Tool.pdf)
  - DOE Better Plants software tools. — [DOE Better Buildings](https://betterbuildingssolutioncenter.energy.gov/better-plants/software-tools)

### Inferences
Proposed deterministic pipeline: the typical consulting sequence, reconstructed.
1. **Data request.** 12-36 months of utility bills (electricity, natural gas, diesel, water), sub-meter and BMS/EMS trends (15-min), production volumes by product and line, equipment list with nameplate data, setpoints and schedules, cleanroom classification and ACH, steam and condensate data, compressed-air data, refrigerants, waste streams.
2. **Baseline and normalization.** Fit an energy-vs.-driver regression (production, cooling degree days, heating degree days). This matches the ISO 50001/50006 EnPI/EnB logic the site already uses.
3. **Energy balance and Sankey.** Reconcile meters to within ±5-10%.
4. **Limit analysis.** Calculate the loss bridge per utility (see Q3).
5. **Lever library match.** Rule-based: if the condition is met, the lever applies, with savings computed by an engineering equation.
6. **Business case per lever.** Capex, savings, payback, NPV, IRR, €/tCO2e.
7. **MACC plus constraints.** See Q2.
8. **Waves.** Wave 1: no-cost operational/frontline levers (0-6 months). Wave 2: <2-year payback capex. Wave 3: structural decarbonization such as electrification, heat pumps and PPAs.
9. **Tracking.** Measurement and verification of savings, in the spirit of IPMVP.

The waves mirror McKinsey's "10% cost-free plus <2-year payback" split.

### Gaps
- No published McKinsey data-request list, prioritization (impact × ease) template, or diagnostic duration (e.g., "6-8 weeks") was found in primary sources this session.

## Q5. Lighthouse factories: sustainability results, pharma ones

### Takeaway
Few pharma sites in the GLN are recognized specifically for sustainability. The pharma site in the Jan 2026 cohort, **BMS Devens**, was recognized under Productivity, with emissions down >40%. Sustainability-category lighthouses report Scope 1 & 2 cuts of 28-90%, energy cuts of 18-31%, and water cuts of 17-31%.

### Cited Findings
- **Jan 2026 cohort** — [WEF, 15 Jan 2026](https://www.weforum.org/press/2026/01/global-lighthouse-network-recognizes-23-new-sites-launches-ai-platform-for-industrial-transformation/):
  - BMS Devens, USA (biologics and cell therapy): New Product Introduction time −42%, emissions >−40%.
  - CATL Yibin: carbon footprint −56%, Scope 1&2 −16%, Scope 3 per unit −45%.
  - Foxconn Vietnam: Scope 1&2 −34%, Scope 3 −22%.
  - Unilever Gandhidham: Scope 1&2 −90%, water −17%, waste −48%.
  - ACG Packaging (pharma packaging, India): energy −31%.
  - SOCAR Carbamide: gas efficiency +24%.
  - Siemens Numerical Control (SNC) Nanjing: Scope 1&2 −28%.
- **Sep 2025 cohort** — [WEF, 16 Sep 2025](https://www.weforum.org/media/global-lighthouse-network-2025-world-economic-forum-recognizes-12-new-sites-driving-holistic-transformation-in-manufacturing/):
  - Hisensehitachi: Scope 1&2 −48%, refrigerant leakage −56%.
  - Schneider Evreux: energy −18%.
  - Tüpraş: CO2 −8%, water −31%.
  - Tongwei Solar: CO2 −33%.
  - Lenovo Monterrey: carbon −30%.
  - Qatar Shell GTL: emissions −7%.
  - No pharma sites in this cohort.
- **2021 sustainability analysis:** 64% of lighthouses reported sustainability impact; 16 had dedicated sustainability use cases. In consumer packaged goods (CPG), digital twins of sustainability cut energy by more than one-third and water by more than one-quarter. AI process control cut process energy intensity by >10% at one oil and gas site. — [WEF, Oct 2021](https://www.weforum.org/stories/2021/10/lighthouses-sustainability-manufacturing-4ir-technologies/)
- Takeda Vienna: a heat pump reportedly cut the plant's emissions by 90% (cited by McKinsey, not GLN). — [McKinsey, Jul 2024](https://www.mckinsey.com/industries/life-sciences/our-insights/decarbonizing-api-manufacturing-unpacking-the-cost-and-regulatory-requirements)

### Inferences
- Lighthouse sustainability results come mostly from digital use cases: energy digital twins, AI setpoint optimization, and real-time energy monitoring. These rest on sub-metering plus analytics, which supports the user's BMS/EMS-ingestion concept.

### Gaps
- Pharma lighthouse sustainability figures for Novartis, J&J, Sanofi, Pfizer and Teva sites were not retrieved in this session. Searches returned company sustainability pages but no GLN-specific figures. These need a separate lookup in GLN white papers (2019-2025).

## Q6. Published case studies with numbers (pharma and process)

### Takeaway
McKinsey's pharma decarbonization numbers are mostly about Scope 3 (APIs and solvents). For Scope 1&2 in pharma, public McKinsey figures are thin. Process-industry cases give 7-25% energy savings with 0-5 year paybacks.

### Cited Findings
- **Pharma, ~40 companies** — [McKinsey, Aug 2023](https://www.mckinsey.com/industries/life-sciences/our-insights/accelerating-the-transition-to-net-zero-in-life-sciences):
  - ~75% of emissions are Scope 3, and 50% of the total comes from purchased goods and services.
  - ~90% is abatable by 2040 at ~$100/tCO2.
  - ~30% of abatement is NPV-positive and ~15% NPV-neutral, so ~60% is at net-zero cost.
  - Carbon tax projected at $40-200/t by 2030.
- **API decarbonization** — [McKinsey, Jul 2024](https://www.mckinsey.com/industries/life-sciences/our-insights/decarbonizing-api-manufacturing-unpacking-the-cost-and-regulatory-requirements):
  - APIs are ~25% of pharma emissions.
  - Solvents are 40-50% of the API footprint; incineration emits 2-4 kgCO2/kg vs. 0.1-0.5 for recycling.
  - Lever potentials:
    - Process efficiency: 5-10%, NPV-positive.
    - Green chemistry: ~30%.
    - Renewable energy: 5-10% at $25-75/t.
    - Supplier/feedstock switch: ~50%, at up to >$250/t.
  - ~35% of abatement is NPV-positive.
  - Regulatory variations can take months to years.
- **Process-industry cases** — [McKinsey 2021](https://www.mckinsey.com/capabilities/operations/our-insights/industrial-resource-productivity-and-the-road-to-sustainability):
  - Chemicals: 7-13% energy reduction.
  - Midstream oil and gas: 15-25%, 2-5 year payback.
  - Cement AI control: +11.6% throughput.
  - A 10-year program: 10% carbon cut, €100m/yr savings.
- **Earlier cases** — [McKinsey 2014](https://www.mckinsey.com/capabilities/operations/our-insights/bringing-lean-thinking-to-energy):
  - Chemical maker: energy −15%, yields +20%.
  - Pharma bioreactors: expected yield +50% without added cost.
- **Steel and mining** — [McKinsey 2015](https://mckinsey.com/capabilities/operations/our-insights/more-from-less-making-resources-more-productive):
  - Steel: waste-heat power +25%, more than $1/t cost reduction.
  - Mining: yield +8% in 3 months.

### Inferences
- For a formulation/packaging pharma site such as Servier Cairo, Scope 1&2 is dominated by HVAC/cleanrooms, steam/hot water, chillers, compressed air and PW. The relevant McKinsey levers are "process efficiency" and "renewable energy", each worth ~5-10% of the footprint. Site-level utility savings of 10-30% are consistent with the RPO ranges above.

### Gaps
- No McKinsey-published Scope 1&2 MACC specifically for oral-solid-dose pharma sites was found. The exhibits in the 2023/2024 articles are images that could not be read.

## Q7. What is deterministic math vs. expert judgement vs. ML in McKinsey's method?

### Takeaway
- **Deterministic:** the MACC arithmetic, discounting, emission-factor multiplication, and theoretical-limit and loss-bridge calculations.
- **Machine learning:** data ingestion and mapping of activities to emission factors (Catalyst Zero's "semantic language model"), plus real-time process control (neural networks, AI control).
- **Expert judgement:** lever selection and applicability, reference solutions, adoption rates, sequencing and implementation feasibility. McKinsey itself admits strict cost-order implementation is "highly optimistic".

### Cited Findings
- Catalyst Zero uses ML to map activities to emission factors and "data ingestion and machine learning" to cut manual MACC work. — [Catalyst Zero MACC page](https://www.mckinsey.com/capabilities/sustainability/how-we-help-clients/catalyst-zero/automating-macc-generation); [Catalyst Zero](https://www.mckinsey.com/capabilities/sustainability/how-we-help-clients/catalyst-zero)
- MACC cost is an explicit formula: full-cost difference over emissions difference, at a 4% discount rate. — [Pathways v2](https://mckinsey.com/~/media/mckinsey/dotcom/client_service/sustainability/cost%20curve%20pdfs/pathways_lowcarbon_economy_version2.ashx)
- RPO uses neural networks and AI for real-time control, alongside lever databases with automated business cases. — [McKinsey 2021](https://www.mckinsey.com/capabilities/operations/our-insights/industrial-resource-productivity-and-the-road-to-sustainability)
- A precious-metals company used neural networks to find that raising O2 concentration offset the yield loss from lower ore grades. — [McKinsey 2015](https://mckinsey.com/capabilities/operations/our-insights/more-from-less-making-resources-more-productive)
- Measure-by-measure (expert-based) MACCs carry judgement-driven risks: interactions, baseline inconsistency, double counting. — [Kesicki & Ekins 2012](https://ideas.repec.org/a/taf/tcpoxx/v12y2012i2p219-236.html)

### Inferences
- An offline, deterministic platform can replicate the full calculation core: baseline regression, limit and loss-bridge physics, the lever rule library, NPV/MACC, constrained optimization, and M&V.
- It replaces ML only where ML is used for convenience, such as mapping data to emission factors, with an explicit tag-to-meter mapping table and a curated emission-factor table (IPCC/DEFRA/IEA, Egypt grid factor).
- It replaces the "expert judgement" layer with transparent, auditable rules and user-editable assumptions. This is a direct answer to the Kesicki & Ekins transparency critique and suits GMP/ISO 50001 audit trails.
- Differentiation versus McKinsey and BCG: they lead with Scope 3 and corporate carbon. A plant-level engine driven by BMS/EMS data, using physics-based limits and validated-utility constraints (GMP change control), is a gap neither publicly fills.

### Gaps
- The proportion of Catalyst Zero's lever savings that is engineering-computed vs. benchmark-percentage-based (e.g., "lever X saves 15% of HVAC energy") is not disclosed.
