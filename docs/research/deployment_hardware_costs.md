# Deployment Benchmark: How Industrial Energy/Utilities Optimization Platforms Are Delivered at Customer Plants, What Hardware/Software a Site Needs, and What It Costs (2024–2026 view)

Scope note: this builds on market_benchmark.md (who the vendors are) and data_integration.md (protocols, historians, GxP). It does not repeat them. All prices are indicative list or distributor prices on the date shown. Real project prices are negotiated, and most industrial vendors do not publish prices.

---

## Q1. Delivery models with named examples, and which ones pharma/regulated plants prefer

### Takeaway
Four delivery models exist side by side. (1) Pure SaaS is used for carbon ledgers and portfolio EMIS. (2) Hybrid edge plus cloud is now the default for OEM energy managers: Siemens offers the same product on-premises, on Industrial Edge, or in the cloud. (3) Embedded controllers or appliances are used for single utilities: the Atlas Copco Optimizer 4.0 is a 32 kg panel with its own algorithm and web server. (4) On-prem servers are used for site-wide optimizers and historians. For regulated plants, a vendor that offers a fully on-prem option, with read-only data flow out of the OT network, has an advantage. This is an inference from the GxP/OT-security material in data_integration.md and from vendors listing on-prem as a first-class option.

### Cited Findings
- **Hybrid / multi-deployment (Siemens):** SIMATIC Energy Manager offers three deployment options. "On-Premises" is described as "full control, seamless IT integration". "Industrial Edge" is described as "real-time machine-level processing". "Insights Hub (Cloud)" is for "cross-location access". The page claims ISO 50001 compliance support and ISO 50006 baseline analysis. Its only customer example is Diehl Aviation (load management), with no savings figure stated. — [Siemens SIMATIC Energy Manager](https://www.siemens.com/en-us/products/simatic-energy-management/energy-manager/)
- **Embedded controller / appliance (Atlas Copco Optimizer 4.0):**
  - Hardware: a central compressed-air and blower controller with a 12" touch display, IP54, 600×600×210 mm, 32 kg and 4 Ethernet ports.
  - Capacity: up to 60 connected machines (up to 30 load/unload, VSD or turbo units), up to 30 dryers, and up to 3 air nets.
  - Connectivity: REMOTEVIEW is an embedded web server and comes as standard. SMARTVIEW (remote monitoring) and SMARTLINK (cloud) are optional. SMART2SCADA adds Modbus TCP and EtherNet/IP with no extra hardware. A Mk5 gateway adds Modbus RTU and Profibus.
  - Data and integration: it logs at least 30 days of measured data and 2 years of energy data. Non-Atlas Copco machines connect through an Interface Module or Box.
  - Rule of thumb stated in the leaflet: 1 bar less pressure means 7% less energy and 13% less leakage.
  - The leaflet is hosted on Atlas Copco's Egypt site, so the product is sold locally.
  — [Atlas Copco Optimizer 4.0 leaflet (Egypt)](https://atlascopco.com/content/dam/atlas-copco/local-countries/egypt/documents/Optimizer%204.0%20Leaflet.pdf)
- **Chiller-plant optimizer sold through an OEM (Exergenics, now on Siemens' site):** the page claims "Save 5–35% energy" and "Maximize your BMS", plus "no black box, no training, no security issues". It does not say whether the product runs in the cloud or at the edge, what hardware it needs, or whether control is advisory or closed-loop. — [Siemens: Exergenics AI chilled water plant optimization](https://www.siemens.com/en-gb/products/exergenics-ai-chilled-water-plant-optimization/)
- **Software added to a redesigned chiller plant (Optimum Energy OptimumHVAC):** used at a pharma R&D lab in San Diego in 2010 (details in Q7). — [ACHR News, 1 Oct 2010](https://www.achrnews.com/articles/157011-optimization-process-locates-cure-for-pharma-labs-energy-ailments-params-article-94445)
- **Edge-controller pattern in pharma (Schneider at Takeda Singapore):** EcoStruxure Building Operation (BMS), AVEVA System Platform (industrial automation) and Modicon Edge Control hardware. — [Schneider Electric: Takeda case](https://www.se.com/ae/en/work/campaign/life-is-on/case-study/takeda/)
- **On-site BMS plus long-term operator contract (Siemens at Ferring):** Siemens Desigo was used for control, visualisation and operation of a new energy centre with CHP, boilers, chillers and compressors. Siemens runs it under a 12-year full-service contract with a performance guarantee. — [Siemens: Ferring](https://www.siemens.com/en-us/campaigns/ferring-climate-friendly-energy-supply/)
- **Pure SaaS (federal EMIS with automated system optimization):** GSA/NREL assessed Prescriptive Data's EMIS with ASO. It was priced as a SaaS subscription at $0.10 per sq ft per year (GSA, Sep 2022). — [GSA EMIS with ASO infographic](https://www.gsa.gov/system/files/050-EMIS%20with%20ASO-Infographic-508.pdf)
- **SCADA/integration platforms with both on-prem and cloud editions (Ignition):**
  - Standard Ignition and Ignition Edge are perpetual, one-time purchases. Ignition Cloud Edition has an ongoing usage-based fee.
  - Standard Ignition includes unlimited tags, users and devices. Edge includes unlimited tags and devices but only 2 concurrent client views.
  — [Inductive Automation pricing](https://inductiveautomation.com/pricing)
- Desktop tools (DOE MEASUR) and on-prem optimizers (KBC Visual MESA, Aspen Utilities) are already covered in market_benchmark.md. No new deployment detail was gathered on them in this pass.

### Inferences
- The same product increasingly ships in more than one way: the Siemens on-prem/edge/cloud triad, and the Ignition perpetual vs cloud editions. A new entrant should plan one codebase with at least two targets: (a) an on-prem server or Docker host in the OT DMZ, and (b) optionally a cloud or multi-site roll-up.
- Single-utility optimizers that close the loop (compressed air, chiller plant) are sold as hardware or embedded controllers owned by the equipment OEM. That is a hard market to enter. A deterministic site-wide advisory layer that reads from these controllers (Optimizer 4.0 exposes Modbus TCP/EtherNet/IP via SMART2SCADA) complements them rather than competing with them.
- Pharma preference for on-prem or edge with a read-only export is inferred from data_integration.md (GxP impact, Annex 11 draft IT-security sections) and from vendors offering on-prem as standard. No published survey of pharma deployment preference was found.

### Gaps
- No public source states the share of pharma sites using cloud vs on-prem energy platforms.
- Honeywell Forge, ABB Ability, Cognite and Schneider Resource Advisor deployment specifics were not fetched in this pass. Their deployment patterns are therefore unverified here.

---

## Q2. Typical site hardware and indicative unit prices

### Takeaway
A mid-size plant's hardware bill is dominated by sub-meters and their installation: power meters about $1–3k each, clamp-on ultrasonic water/CHW flow meters about $3.5k each, compressed-air flow meters about $1.2–2.7k each. Gateways (about £700 each) and an industrial edge PC (about €1.6k) are small items. A hardware data diode, if security requires one, adds about $5–25k plus about 20% per year for support (unverified range).

### Cited Findings
- **Power-quality meter, Schneider PowerLogic PM5560 (METSEPM5560):** Class 0.2S active energy (IEC 62053-22), 2 Ethernet ports, harmonics up to the 63rd, 4 DI / 2 DO. — [Schneider eShop Egypt](https://eshop.se.com/eg/pm5560-power-meter-63rd-h-8t-cl0-2-4i2o-metsepm5560.html)
  - The Egypt eShop listing shows no EGP price ("prices vary for your region") and says "No sellers found". — [Schneider eShop Egypt](https://eshop.se.com/eg/pm5560-power-meter-63rd-h-8t-cl0-2-4i2o-metsepm5560.html)
  - A marketplace listing showed $2,879.99. This was seen only in a search-result title and not verified on the page. Treat it as an upper-end retail figure. — [Newegg listing](https://www.newegg.com/p/2A7-00FK-00034)
- **Protocol gateway, Moxa MGate 5217I-600-T:** a 2-port Modbus-to-BACnet/IP gateway, per the RS Poland listing title "2 port Modbus-to-BACnet/IP gateway, 600". Price £675.92 ex VAT / £811.10 inc VAT. Out of stock at fetch time. Rated -40 to 75 °C, IEC 62443. — [RS UK 255-2490](https://uk.rs-online.com/web/p/iot-gateways/2552490); [RS PL](https://pl.rs-online.com/web/p/bramy-iot/2552490)
- **Industrial edge PC, Siemens SIMATIC IPC127E (6AG40210AB121BA0):** Intel Atom E3940, 4 GB DDR4, Windows 10 Enterprise LTSB 2016. €1,639.84 ex VAT / €2,017 inc VAT (indicative, retrieved Oct 2026). Industrial Edge preinstallation is not mentioned on the listing. — [RS Ireland 251-9145](https://ie.rs-online.com/web/p/iot-gateways/2519145)
- **Clamp-on transit-time ultrasonic flow meter (clean water / CHW), DwyerOmega UFM-DWG series:** for 2.5–10 in (DN65–DN250) pipes. Listed "from $3,493.38" with 6 variations. Accuracy ±1%. Outputs: Modbus RTU over RS-485 (BACnet MS/TP option), isolated 4–20 mA, and pulse. — [DwyerOmega UFM-DWG](https://www.dwyeromega.com/en-in/clamp-on-transit-time-ultrasonic-flow-meter-for-2-5-in-to-10-in-pipes/p/UFM-DWG-Series)
  - An Omega India search result showed a configured model at USD 3,375.42. — [Omega India (search result)](https://in.omega.com/pptst/UFM-DWG-SERIES.html)
- **Compressed-air flow meters, VPInstruments VPFlowScope:**
  - In-line model "starting at $1,200". — [Instrumart VPFlowScope In-line](https://www.instrumart.com/products/174084/vpinstruments-vpflowscope-in-line-flow-meter)
  - VPFlowScope M (insertion) "starting at $2,708"; an older cached listing showed $2,335. — [Instrumart VPFlowScope M](https://www.instrumart.com/products/174092/vpinstruments-vpflowscope-m-flow-meter); [Instrumart (cached)](https://core.instrumart.com/products/174092)
  - Both prices were seen in search-result titles only and not page-verified.
- **Data diodes / unidirectional gateways:**
  - An unsourced blog gives tiers: entry-level OT $5–10k, mid-range enterprise $10–25k, critical infrastructure $25–50k+, and software "diodes" about $1–3k. It also lists database-replication add-on licences at $2–5k, support at 15–25% per year (about 20%), installation at $3–10k, and training at about $5k. It names no vendors for these figures, so treat them as low-reliability. — [Oreate AI blog](https://resources.oreateai.com/resources/how-much-does-a-data-diode-really-cost)
  - Vendor explainers (no prices): [Waterfall: Firewalls vs Data Diodes vs Unidirectional Gateways](https://waterfall-security.com/ot-insights-center/ot-cybersecurity-insights-center/firewalls-vs-data-diodes-vs-unidirectional-security-gateways); [OPSWAT data diode comparison](https://www.opswat.com/blog/data-diodes-delivering-air-gap-security-at-a-fraction-of-the-cost)
- **Embedded compressor controller:** see Q1 for the Optimizer 4.0 hardware. No public price was found.

### Inferences
- Illustrative sub-meter set for a mid-size pharma site. This is the author's engineering estimate, not from a source:
  - 15–30 electrical meters: main incomers, MCCs, chillers, compressors, AHUs, PW/WFI, HVAC panels.
  - 4–8 CHW/HW thermal (BTU) points.
  - 2–4 compressed-air flow meters.
  - 1–3 steam meters.
  - 5–10 water meters: city water, PW generation, cooling towers, WWTP.
- Applying the unit prices above to that set gives roughly $60–150k in meters before installation and commissioning. Installation labour is often similar to or larger than hardware cost (see Q5, where LBNL excludes it). This range is an inference and must be validated with local quotes. Egyptian prices may differ because of import duties and distributor margins.
- Many pharma sites already have main and MCC power meters inside the BMS/EMS. The first step of any deployment should be a metering-gap audit against the utilities model, so that only missing meters are bought.
- A Raspberry-class board is not appropriate for production OT. Industrial PCs (Siemens IPC, Advantech, Moxa) carry IEC 62443 and wide-temperature ratings, as seen in the Moxa listing.

### Gaps
- Advantech UNO, Moxa UC, Dell edge gateway, steam vortex meter and BTU meter (e.g., Onicon, Siemens SITRANS FUE) prices were not retrieved.
- Installed cost per meter (CTs, panel work, cabling, commissioning) was not found in a citable source.
- No named-vendor data diode price list was found. Waterfall, Owl and OPSWAT do not publish prices.

---

## Q3. Typical software stack and licence costs

### Takeaway
Integration and SCADA layers have published prices; historians and solvers mostly do not. Ignition: $1,200 for the platform, $3,500 for the Industrial Historian suite, $11,225 for Perspective, with support at 16–24% per year. Gurobi: median about $25.8k/yr from buyer-reported data. PI System: reportedly over $25k/yr for 5,000 tags, per a competitor's estimate. Open-source HiGHS (MIT) avoids solver fees entirely. Kepware is now sold by Velotic with no public list prices.

### Cited Findings
- **Ignition (Inductive Automation) price list, USD, single licence, marked as estimates:**
  - Platform/gateway $1,200; Edge IIoT $945; Edge Panel $1,950.
  - Perspective $11,225; Vision $8,330; SQL Bridge $2,300; Alarm Notification $2,245; Reporting $3,900; OPC COM $885.
  - Suites: Industrial Historian $3,500; DataOps $5,500; Enterprise Integration $4,100; Alarm Management $3,200; Application Building $13,500.
  — [Ignition price list](https://inductiveautomation.com/pricing/list) (retrieved Dec 2026)
  - Support is billed yearly as a share of retail price: BasicCare 16%, TotalCare 20%, PriorityCare 24%. Without support, a major upgrade costs 65% of current retail. — [Ignition pricing](https://inductiveautomation.com/pricing)
- **Kepware:** PTC's Kepware packages page now redirects to Velotic. Velotic describes itself as a new independent company formed from Kepware (from PTC) and Proficy and ThingWorx (from GE Vernova). The page gives no list prices: it says pricing is "priced and packaged to meet the needs of your organization", with an online store for point connectivity. — [Velotic Kepware page](https://www.velotic.com/products/kepware)
  - A third-party explainer on perpetual vs subscription licensing exists. It was not fetched. — [TTPSC blog](https://ttpsc.com/en/blog/kepware-perpetual-vs-subscription/)
- **AVEVA PI System:** AVEVA does not publish prices. A competitor (TDengine, article dated 4 Nov 2025, written by its VP Product) estimates typical annual cost at over $25k for 5,000 tags, over $45k for 10,000 tags and over $90k for 50,000 tags. It cites no sources, so treat it as biased and indicative only. — [TDengine vs PI pricing](https://tdengine.com/pricing-comparison-tdengine-vs-pi-system/)
- **Gurobi (commercial MIP solver):** Vendr buyer data shows a median of $25,800 per year, with a range of $11,364–$110,886. No date or licence breakdown is given. — [Vendr: Gurobi](https://www.vendr.com/marketplace/gurobi)
  - HiGHS (MIT licence) is the default LP/MIP solver in SciPy and MATLAB. Practitioner benchmarks show Gurobi far faster on hard unit-commitment MILPs. Both points are in algorithms_engine.md.
- **GAMS** publishes machine-based price lists (not fetched). — [GAMS price list](https://www.gams.com/sales/pricing_machine_based_regular/)

### Inferences
- Indicative perpetual licence for an Ignition-based collector, historian and web UI on one site (Platform + Industrial Historian suite + Perspective): about $16k list, plus 16–24% per year support. This is a useful reference price for what a site expects to pay for an integration/visualisation layer.
- For an offline deterministic product, open-source components (Telegraf/Node-RED, PostgreSQL/TimescaleDB, HiGHS, Grafana) avoid per-tag fees. Site-wide utility dispatch models are small (tens of units, 96 time steps/day), so HiGHS should be adequate, and the Gurobi fee (median about $26k/yr) is hard to justify for a single site. The size estimate is an inference; validate it with benchmarks.
- Where the customer already owns PI or Kepware, read from them rather than replacing them. Their per-tag costs are a reason buyers welcome a product that adds no new tag licences.

### Gaps
- Kepware list prices after the move to Velotic, and the current Grafana Enterprise and InfluxDB 3 Enterprise prices, were not retrieved.
- No published price for Siemens SIMATIC Energy Manager (licensed by measuring points, per older Siemens literature; not verified this pass), Schneider EcoStruxure Resource Advisor, Honeywell Forge or Cognite.

---

## Q4. Pricing models seen in the market

### Takeaway
Six pricing models are in use: (a) perpetual licence plus about 16–25% per year maintenance (Ignition, historians, data diodes); (b) annual subscription by size or meters (SaaS EMIS at $0.10/sq ft/yr; carbon ledgers from about $4k/month to $100k+/yr, see market_benchmark.md); (c) per meter or per point (LBNL medians: about $149 per meter per year for EIS, $5 per point per year for FDD); (d) per tag (historians); (e) performance-based: guaranteed or shared-savings energy performance contracts, typically 2–20 years; (f) Efficiency-as-a-Service: a charge per unit of energy saved, 5–15 years, usually projects of $250k or more. Long full-service contracts with a performance guarantee also appear, for example Siemens–Ferring at 12 years.

### Cited Findings
- **Per-meter and per-point medians (LBNL Smart Energy Analytics Campaign, Nov 2019).** Costs exclude meter hardware, new BAS points and retrofits.
  - EIS base: $0.01/sq ft, $333 per meter, $1,500 per building.
  - EIS recurring: $0.01/sq ft/yr, $149 per meter/yr, $408 per building/yr.
  - FDD base: $0.05/sq ft, $8 per point, $12,500 per building.
  - FDD recurring: $0.02/sq ft/yr, $5 per point/yr, $3,503 per building/yr.
  — [LBNL Year 3 report](https://bies.lbl.gov/sites/default/files/Smart%20Energy%20Analytics%20Campaign%20Year%203%20Report_LBNL_11.1.19.pdf)
- **SaaS EMIS with automated optimization:** $0.10 per sq ft per year (GSA/NREL, Sep 2022). Across 504 facilities, net annual savings after subscription would range from $1.49M at 5% savings to $14.77M at 12.5%. Cash-flow-positive facilities rise from 90 to 424 across that range. — [GSA EMIS with ASO](https://www.gsa.gov/system/files/050-EMIS%20with%20ASO-Infographic-508.pdf)
- **Energy performance contracts (IEA):**
  - Guaranteed savings: the ESCO takes technical risk and the client finances.
  - Shared savings: the ESCO finances and takes technical and credit risk; savings are split over the contract.
  - Contracts typically run 2–20 years. Shared savings is used for over 75% of contracts in Japan and the Philippines.
  - No standard split percentages are given.
  — [IEA: ESCO contracts](https://www.iea.org/reports/energy-service-companies-escos-2/esco-contracts)
- **Efficiency-as-a-Service (US DOE Better Buildings):**
  - The customer pays per unit of energy saved, priced below the baseline utility price (a % of the utility rate or a fixed $/kWh).
  - Terms are 5–15 years. The provider (often an SPE) owns and maintains the equipment, and the structure is designed to be off-balance-sheet.
  - Projects are typically $250k or more, and providers prefer $1M+.
  — [DOE Better Buildings: EaaS](https://betterbuildingssolutioncenter.energy.gov/financing-navigator/option/efficiency-a-service)
- **Long-term O&M with performance guarantee:** Siemens runs Ferring's energy centre under a 12-year full-service contract with an efficiency and availability guarantee. €1M in subsidies helped payback. — [Siemens: Ferring](https://www.siemens.com/en-us/campaigns/ferring-climate-friendly-energy-supply/)
- **Perpetual plus maintenance:** Ignition support is 16–24% per year ([Ignition pricing](https://inductiveautomation.com/pricing)). Data diode support is about 15–25% per year ([Oreate AI blog, low reliability](https://resources.oreateai.com/resources/how-much-does-a-data-diode-really-cost)).

### Inferences
- A deterministic advisory product for multinational pharma fits best as an annual per-site licence, tiered by number of utility assets or meters, with optional paid implementation. A shared-savings option can sit on top once IPMVP-style baselines exist.
- EaaS and shared savings need capital and M&V discipline. They suit a later phase or a partnership with a local ESCO or financier.
- LBNL per-meter and per-point medians are a useful external anchor for "reasonable" software pricing: about $150 per meter per year for monitoring, and about $3.5k per building per year for analytics.

### Gaps
- No published per-site price was found for chiller-plant or compressed-air optimizers (Exergenics, Optimum Energy, Atlas Copco Optimizer).
- No Egypt or MENA pricing data was found.

---

## Q5. Implementation effort: timelines, roles, number of meters and points

### Takeaway
LBNL's multi-site data shows most EMIS installations took under 6 months. Some took years because of metering and communication problems. Ongoing use needs about 1 h/month per building for EIS and about 9 h/month for FDD. Monitoring systems connect about 4 meters per building, while FDD typically integrates 1,700+ BAS points. A full ISO 50001 (SEP) programme cost on average $319k per facility, of which 67% was internal staff time and only 9% was metering.

### Cited Findings
- **Timeline and labour:** most campaign participants needed under six months to install, but some took years because of metering and communication problems. Ongoing use takes about 1 h/month per building for EIS and about 9 h/month per building for FDD. — [LBNL Year 3 report (2019)](https://bies.lbl.gov/sites/default/files/Smart%20Energy%20Analytics%20Campaign%20Year%203%20Report_LBNL_11.1.19.pdf)
- **Points:** EIS connects about 4 meters per building, and FDD typically integrates more than 1,700 BAS points per building. 40% of participants had submeter data. Lack of metering and poor data quality are listed as major barriers. — [LBNL Year 3 report](https://bies.lbl.gov/sites/default/files/Smart%20Energy%20Analytics%20Campaign%20Year%203%20Report_LBNL_11.1.19.pdf)
- **ISO 50001 / Superior Energy Performance cost structure (LBNL, Mar 2014, 9 certified facilities):**
  - Average implementation cost: $319k per facility.
  - Split: internal staff time 67%, external technical assistance 18%, metering equipment 9%, third-party audits 6% (about $19k).
  - Four facilities installed no new metering.
  - Average energy cost savings: about $503k/yr. Average payback: 1.7 years.
  — [LBNL ETA news](https://eta.lbl.gov/news/57582/superior-energy-performance-pro)

### Inferences
- The binding constraint is data plumbing and people, not software licences. Internal time is two-thirds of ISO 50001 cost, and installations are delayed by metering and communication problems.
- A product that ships with a meter-gap audit, a point-mapping workflow (see data_integration.md, Brick/Haystack auto-tagging) and pre-built utility models directly cuts the largest cost item.
- Suggested team for a pilot: 1 integration/OT engineer, 1 energy/utilities engineer, and 1 modeller/analyst, with part-time QA/IT-security input. A 3–6 month pilot is consistent with LBNL timelines. This team and timeline are inferences, not sourced.

### Gaps
- No pharma-specific count of meters or points per plant was found.
- No published breakdown of vendor implementation fees (e.g., % of licence) was found.

---

## Q6. How investment level changes achievable savings and accuracy

### Takeaway
There is a clear evidence ladder. Monitoring-only EIS gives a median of about 4% whole-building savings after 2 years. Analytics/FDD gives about 9%. Automated system optimization gives 5–11% in GSA testbeds. Equipment-level optimization of a chiller plant, combined with hardware changes, cut kW/ton by 58% at a pharma lab. Paybacks are 1.1–2.3 years across these sources. ISO 50001 programmes average a 1.7-year payback.

### Cited Findings
- **EIS vs FDD (LBNL, 2019).** These savings cannot be attributed solely to the EMIS.
  - Median year-2 savings: EIS 4% ($0.04/sq ft), range −6% to 31%. FDD 9% ($0.24/sq ft), range −2% to 26%.
  - First-year estimated payback: EIS 1.5 yr (n=7), FDD 1.1 yr (n=17).
  — [LBNL Year 3 report](https://bies.lbl.gov/sites/default/files/Smart%20Energy%20Analytics%20Campaign%20Year%203%20Report_LBNL_11.1.19.pdf); [DOE summary (96 organizations, ~6,000 buildings, 518M sq ft)](https://www.energy.gov/cmei/buildings/articles/smart-energy-analytics-campaign-reveals-continued-energy-and-cost-savings)
- **ASO market share:** only about 2% of installed systems used automated system optimization, and there was too little data to report its savings. — [LBNL Year 3 report](https://bies.lbl.gov/sites/default/files/Smart%20Energy%20Analytics%20Campaign%20Year%203%20Report_LBNL_11.1.19.pdf)
- **EMIS with ASO (GSA/NREL testbeds, 2022):** 5–11% whole-building savings. The infographic also quotes "up to 30%" from AHU fan-speed control as a general, not measured, figure. — [GSA EMIS with ASO](https://www.gsa.gov/system/files/050-EMIS%20with%20ASO-Infographic-508.pdf)
- **Sub-metering with tenant billing (NYSERDA, multifamily, Aug 2016):** first-year savings averaged 6% across 68 buildings (range −9% to 23%), and about 10–12% in years 2–5. NYSERDA advises projecting no more than 9% for the first year. This is a residential behavioural effect from billing, so it transfers poorly to factories. — [NYSERDA Savings from Submetering](https://www.nyserda.ny.gov/-/media/Project/Nyserda/Files/Programs/MPP-Existing-Buildings/library/Savings-from-Submetering.pdf)
- **Equipment-level optimizer claims:** Exergenics claims 5–35% chiller-plant energy savings (vendor claim). — [Siemens: Exergenics](https://www.siemens.com/en-gb/products/exergenics-ai-chilled-water-plant-optimization/)
- **Pressure optimization (Atlas Copco rule):** 1 bar lower pressure gives 7% less compressor energy and 13% less leakage. — [Atlas Copco Optimizer 4.0 leaflet](https://atlascopco.com/content/dam/atlas-copco/local-countries/egypt/documents/Optimizer%204.0%20Leaflet.pdf)
- **ISO 50001/SEP:** average 1.7-year payback including all costs. Metering was only 9% of programme cost. — [LBNL ETA news](https://eta.lbl.gov/news/57582/superior-energy-performance-pro)

### Inferences
- The investment ladder for the product roadmap below is the author's inference from the sources above, not a single source:
  - Level 1: bills plus main meters plus a deterministic gap/benchmark engine. Expect monitoring-class savings, about 3–5%.
  - Level 2: sub-meters on major utilities plus rule-based diagnostics and advisory optimization (chiller staging, setpoint reset, compressor pressure band, HVAC setback, tariff shifting). Expect FDD-class savings, about 8–10%, if operators act on advice.
  - Level 3: closed-loop or supervisory control of specific plants (chillers, air), done by partners or OEM controllers. Plant-level savings can be much higher (e.g., 58% kW/ton reduction in the pharma lab case, which included hardware), but whole-site savings are smaller.
- The step from Level 1 to Level 2 is where most value per dollar sits (LBNL: 4% to 9% for about 5× base cost). For a product without control output, operator follow-through workflows (action tracking, M&V) are what turn advice into savings.

### Gaps
- No rigorous industrial (not commercial-building) study linking metering density to savings was found.
- The often-quoted "5% from monitoring, 10–20% from control" figures were not found as such in a primary source. The closest primary evidence is LBNL (4% EIS / 9% FDD) and GSA (5–11% ASO).

---

## Q7. Pharma and regulated-plant case studies

### Takeaway
Published pharma cases describe what was installed and the savings, but rarely the software cost. The best-documented case is an unnamed big-pharma R&D lab in San Diego (2010). There, a chiller-plant redesign plus OptimumHVAC software cut kW/ton from 1.60 to 0.67 and saved 1.14 GWh (about $171k) per year, with a 2.3-year payback. Siemens–Ferring (energy centre plus Desigo, €925k/yr, 2.4 kt CO2/yr, 12-year service contract) and Schneider–Takeda Singapore (EBO + AVEVA + edge control, energy-positive site) show what multinational OEMs deliver.

### Cited Findings
- **Unnamed top-pharma research lab, San Diego (ACHR News, 1 Oct 2010):**
  - Scope: redesign to an all-variable-speed, primary-only centrifugal chiller plant using the existing chillers, plus Optimum Energy OptimumHVAC software and hardware upgrades. The engineer of record was Randall Lamb.
  - First-year savings: 1,140,600 kWh, about $171k/yr, and over 1,185,100 lb CO2. kW/ton fell from 1.60 to 0.67 (−58%).
  - Payback: about 2.3 years including hardware and software. No project cost is stated.
  — [ACHR News](https://www.achrnews.com/articles/157011-optimization-process-locates-cure-for-pharma-labs-energy-ailments-params-article-94445)
- **Ferring (Siemens):**
  - Scope: a new energy centre (CHP, boilers, chillers, air compressors) with Siemens Desigo for control and visualisation. Energy data is recorded continuously for proactive maintenance.
  - Results: about €925k/yr saved and about 2,400 t CO2/yr avoided.
  - Contract: a 12-year full-service contract with a performance guarantee, helped by €1M in subsidies. No year is stated.
  — [Siemens: Ferring](https://www.siemens.com/en-us/campaigns/ferring-climate-friendly-energy-supply/)
- **Takeda Singapore (Schneider):** EcoStruxure Building Operation, AVEVA System Platform and Modicon Edge Control. The site is described as producing 15% more electricity than it consumes. No cost, year or savings breakdown is given. — [Schneider: Takeda](https://www.se.com/ae/en/work/campaign/life-is-on/case-study/takeda/)
- **Roche/Genentech Oceanside air-change reduction:** 14% energy cut, more than $678k/yr. Already in market_benchmark.md; no software is named there.
- **Other leads (located by search, not fetched):**
  - Johnson Controls: pharma HQ projecting over $100k/yr savings. — [JCI customer story](https://www.johnsoncontrols.com/customer-stories/pharma-leader-east-coast-usa)
  - Schneider blog on power monitoring in pharma manufacturing (2019). — [SE blog](https://blog.se.com/industry/food-and-beverage/2019/10/29/how-innovative-power-monitoring-is-driving-pharmaceutical-manufacturing-efficiencies/)
  - Siemens pharma infrastructure campaign page. — [Siemens pharma infrastructure](https://www.siemens.com/en-us/campaigns/pharma-infrastructure/)
  - CLEAResult: medical-device manufacturer case. — [CLEAResult PDF](https://www.clearesult.com/sites/default/files/design-build/Case_Study_Medical_Device_Manufacturer.pdf)
  - Pharmaceutical Processing World: HVAC optimization in pharma. — [PPW](https://www.pharmaceuticalprocessingworld.com/making-hvac-optimization-pay/)

### Inferences
- Published pharma wins come from utility plants (chillers, CHP, HVAC air changes). The money is in deterministic plant-level engineering, not in dashboards. This supports a product built around utility-plant models and validated-change workflows.
- OEM cases bundle hardware, controls and long service contracts. A software-only entrant should position as the vendor-neutral analysis and decision layer that tells the site which of these projects to do and verifies the savings afterwards.

### Gaps
- No case was found for Novartis, AstraZeneca, Pfizer, Lilly, J&J, GSK or Sanofi that gives installed hardware, software cost and savings together. Their sustainability reports were not opened in this pass.
- No year is given for the Ferring or Takeda cases, and the San Diego case is from 2010.
