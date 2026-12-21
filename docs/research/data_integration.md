# Data Integration Architecture for an Offline Industrial Energy & Sustainability Platform (GMP pharma site)

Scope note: Research pass of 2026-12-21. Sources were fetched where marked. Items marked "[domain knowledge, not re-verified this pass]" are standard engineering facts that the report writer should treat as background, not as cited findings. GitHub API access was blocked in this session, so repo activity levels (stars, last commit) could NOT be measured; see Gaps in section 7.

Site context (from the coordinator brief and the user's memory store, not from web sources): Servier Egypt Cairo site, ISO 50001 certified (renewal in progress), Oracle ERP + Oracle CMMS, live OEE on Power BI, a Microsoft Fabric KPI app, BMS/EMS and energy meters; Significant Energy Uses (SEU) workbooks already exist for both buildings (Acacia, Palmier).

---

## 1. Protocols and how to read them (BACnet, Modbus, OPC UA, MQTT/Sparkplug B, M-Bus, KNX, LonWorks, vendor BMS)

### Takeaway
Only BACnet and OPC UA give real "auto-discovery" (device + point list + some metadata). Modbus, M-Bus (partly) and most meters need a register map / device template library, so the platform's discovery value comes from a curated driver-template library plus semantic tagging, not from the protocol itself. In pharma, the safest first connection is usually to the BMS/EMS server's own export (BACnet/IP, OPC UA server, or CSV/SQL export), read-only, rather than polling field controllers.

### Cited Findings
- BACnet discovery works by broadcast Who-Is / I-Am; tools such as BACpypes3 and BAC0 then read each device's object-list and properties (ReadProperty / ReadPropertyMultiple). Relevant docs found: [BACpypes3 "Running" docs](https://bacpypes3.readthedocs.io/en/latest/gettingstarted/running.html), [BAC0 Discover module](https://bac0.readthedocs.io/en/stable/_modules/BAC0/core/functions/Discover.html), [diy-bacnet-server client guide](https://bbartling.github.io/diy-bacnet-server/client-bacnet.html), [ICONICS: BACnet broadcast messages](https://documentation.iconics.com/v11/Content/Data-Connectivity/BACnet/Getting%20Started%20with%20BACnet/bacnet-broadcast-messages.htm). (Links located by search; content not fetched in this pass.)
- Reading large object lists on some controllers must be done element-by-element (array index) because the full list exceeds the max APDU; reference article: [BACnet4J RemoteDevice: Reading Object Lists Safely](https://industrialmonitordirect.com/blogs/knowledgebase/bacnet4j-remotedevice-reading-object-lists-safely) (located by search, not fetched).
- OPC Foundation has a BACnet-related companion spec with a "NetworkScan" method (OPC 30030), showing that OPC UA can expose BACnet discovery upward: [OPC 30030 §6.1.3.3 NetworkScan](https://reference.opcfoundation.org/specs/OPC-30030/6.1.3.3) (located by search, not fetched).
- BACnet metadata in real buildings is in point names/descriptions, which are what semantic tagging tools must parse (see section 2): [PNNL, Automated Tagging and Semantic Mapping of BACnet Metadata to Brick](https://www.pnnl.gov/publications/automated-tagging-and-semantic-mapping-bacnet-metadata-brick-schema-building).

### Inferences
- [domain knowledge, not re-verified this pass] Protocol cheat-sheet for the architecture:
  - BACnet/IP (UDP 47808): Who-Is/I-Am → device instance; read Device object → object-list; per object read object-name, description, present-value, units, (optional) status-flags, reliability. Key object types for energy: Analog Input/Value (kW, temperature, flow), Accumulator and Pulse Converter (kWh totals), Binary Input/Value (on/off, alarms), Multi-state, Trend Log (historical buffers in controller), Notification Class / Event Enrollment (alarms). Use COV subscriptions where supported, polling otherwise. BBMD/foreign-device registration needed to cross subnets.
  - Modbus TCP/RTU: no discovery and no metadata; only a register address space. You must know per meter model: function code (03/04), register address, data type (int16/uint32/float32/int64), word order (big/little-endian, word-swap), scale factor, units. So the platform needs a "device profile library" (per meter make/model: Schneider PM/iEM, Siemens PAC/SENTRON, ABB, Janitza, Socomec, Carlo Gavazzi etc.). Unit-ID scanning (1..247) and "probe known identification registers / Modbus function 43/14 Read Device Identification" is the only semi-discovery possible.
  - OPC UA: full Browse of the address space (nodes, data types, engineering units, EURange) plus subscriptions and Historical Access. Companion specs (e.g. for energy/machinery/PackML) give typed models; many BMS/SCADA (Desigo CC, WinCC, EcoStruxure, Ignition, Kepware) can act as OPC UA servers, which is the cleanest read-only integration path.
  - MQTT / Sparkplug B: Sparkplug adds birth/death certificates (NBIRTH/DBIRTH carry the full metric list with data types), which is effectively auto-discovery on a broker; plain MQTT has no schema.
  - M-Bus / wM-Bus (EN 13757): common for water/heat/gas meters; primary/secondary address scanning gives meter ID, manufacturer, medium and data records with units (self-describing DIF/VIF), so semi-automatic.
  - KNX and LonWorks: rare for pharma utilities metering; access usually via the BMS gateway or an IP router; KNX requires the ETS project file for meaningful group-address names.
  - Vendor BMS: Siemens Desigo CC, Honeywell EBI, Schneider EcoStruxure Building Operation (EBO), JCI Metasys usually expose BACnet/IP, OPC (DA/UA) and/or vendor REST APIs (e.g. Metasys REST API, EBO EWS web services) plus CSV/SQL trend exports. In a validated pharma BMS, getting read access through an existing server interface (OPC UA / BACnet read-only / export) is usually far easier to approve than adding a new BACnet client on the controller network.
- Design implication: build a pluggable "connector" layer (BACnet, Modbus, OPC UA, MQTT/Sparkplug, M-Bus, file/SQL import) where each connector returns a normalized "raw point" record: {source, device, object id/address, name, description, units, data type, sample value, sample rate}. Everything after that (tagging, mapping, VEE, calculations) is protocol-agnostic.

### Gaps
- Vendor-specific API details (Desigo CC OPC UA licensing, Metasys REST API versions, EBO web services, Honeywell EBI OPC) were not fetched and verified in this pass.
- No fetched primary source (ASHRAE 135, Modbus.org, OPC Foundation spec text, Eclipse Sparkplug 3.0 spec, EN 13757) in this pass; the protocol facts above are background knowledge to be verified against those specs.

---

## 2. Semantic models and auto-tagging of point names (Haystack, Brick, ASHRAE 223P, RealEstateCore; Plaster, Mortar, inference tools)

### Takeaway
Semantic models are mature enough to be the internal "standard plant model" (Brick and Haystack for points/equipment, 223P for topology), but fully automatic tagging of raw point names is NOT reliable: published accuracy ranges from ~28–36% (PNNL 2025, real BACnet names, untrained) up to ~85–100% only with active-learning on per-site labelled examples. So the practical design is "machine-suggested, engineer-confirmed" mapping with per-site/vendor naming rules, not autonomous inference.

### Cited Findings
- PNNL (Jain, Lutes, Katipamula; citation year 2025) built a pipeline combining classifier-based normalization, embedding matching and Llama3 with retrieval-augmented prompting to map BACnet point names to Brick. On 8 PNNL buildings with 7,429+ point names: Mortar-trained classifiers 28.3% accuracy, Llama3 alone 26.6%, Llama3 + retrieval prompting 35.6%. Authors note manual tagging is still needed; rare abbreviations and vendor-specific conventions remain hard — [PNNL publication page](https://www.pnnl.gov/publications/automated-tagging-and-semantic-mapping-bacnet-metadata-brick-schema-building).
- Plaster (Koh, Hong, Gupta, Whitehouse, Wang, Agarwal; ACM BuildSys 2018) benchmarked metadata normalization methods (Zodiac, Scrabble, active-learning method of Hong, ProgSyn, Building Adapter, Quiver). Findings: AL_Hong reaches ~85% point-type accuracy quickly; Zodiac and Scrabble overtake after ~75–125 labelled examples and sometimes reach 100% F1 on a building; "no clear winner"; "no one-size-fits-all solution and properly combining them would produce better results" — [Plaster paper (NSF PAR)](https://par.nsf.gov/servlets/purl/10106908).
- Same paper: transferring labels from another building helped only when it used the same vendor naming convention (starting accuracy rose from 58% to 71% for a same-vendor seed; a different-vendor seed gave no gain or worse) — [Plaster paper](https://par.nsf.gov/servlets/purl/10106908).
- Same paper: time-series features (learning point type from data behaviour) were far less accurate than textual metadata; feature selection on 106 features gave only ~3% gain — [Plaster paper](https://par.nsf.gov/servlets/purl/10106908).
- Recent work frames Brick model completion (predicting feeds / hasPart / hasPoint relations) as knowledge-graph completion using the MORTAR dataset (45 buildings). In-distribution link F1 reached 0.82, but on out-of-distribution buildings (Kaggle set) link F1 fell to 0.41 and one method collapsed to 0.059; a method that scored well on one dataset did so mainly because point URIs were namespaced under equipment IDs, not from real generalization — [Ma et al., "Automated Brick Schema Knowledge Graph Completion Across Buildings", arXiv 2610.27339](https://arxiv.org/pdf/2610.27339).
- ASHRAE Standard 223P "Semantic Modeling for Building Monitoring and Control Applications" defines queryable models of components, connections/topology and sensing/actuation points so software can "discover a building and configure itself", built on W3C RDF, SPARQL and SHACL. A DOE-funded project (Oct 2023–Sep 2025; NREL/"National Laboratory of the Rockies", LBNL, PNNL, NIST, others) builds templates, compliance-checking tools and translators to/from other schemas; related projects listed: VOLTTRON, BOPTEST, Spawn, Open Building Control, Brick, Haystack — [DOE BTO: ASHRAE Standard 223P](https://www.energy.gov/cmei/buildings/ashrae-standard-223p).
- Project Haystack announced Haystack 5 at Haystack Connect 2025 (press release 13 May 2025): new Xeto schema language (formal schema definitions, built-in validation and rule enforcement, inheritance/composition/typing) as an alternative to Haystack 4's protos and defs, and export of Haystack models to RDF/Turtle for interoperability with other ontologies — [EIN Presswire / Project Haystack](https://www.einpresswire.com/article/811898201/project-haystack-unveils-haystack-5-with-xeto-schema-language-and-rdf-integration-at-haystack-connect-2025).
- Earlier academic work on metadata inference and Brick mapping is indexed at [NSF PAR 10048267](https://par.nsf.gov/biblio/10048267), [NSF PAR 10074644](https://par.nsf.gov/biblio/10074644), [Frontiers in Built Environment 2020, 10.3389/fbuil.2020.558034](https://www.frontiersin.org/article/10.3389/fbuil.2020.558034), [OSTI 2229614](https://www.osti.gov/servlets/purl/2229614) (located by search, not fetched).

### Inferences
- Recommended internal model: a small, typed "plant utilities model" aligned to Brick classes (e.g. Electrical_Meter, Chiller, AHU, Boiler, Air_Compressor, Water_Meter, Thermal_Energy_Meter) with Haystack-style tags as a flat index and 223P-style connection topology (meter A feeds sub-meter B, chiller plant serves AHU-x). Keep pharma-specific extensions (PW/WFI generation and loop, clean steam, HVAC grade A/B/C/D zones, WWTP, diesel genset, natural-gas boiler) as local subclasses. RealEstateCore is more real-estate/portfolio oriented and less relevant for a utilities/energy-engineering engine (not verified in this pass).
- Auto-tagging engine design that matches the evidence: (1) per-vendor/per-site regex & abbreviation dictionary (e.g. "AHU", "CHW", "SAT", "kWh", "PW", "WFI", "CA", "DG") — deterministic, explainable; (2) unit-based hints (kWh vs m³ vs °C vs bar) from BACnet units / OPC UA EngineeringUnits; (3) data-behaviour checks (monotonic counter → totalizer; 0/1 → status); (4) human confirmation UI with active learning so each confirmed label generalizes to similar names. LLMs are optional helpers only; their published accuracy (26–36%) is too low for an unattended engine, and the user explicitly wants a deterministic, offline system.
- Since Plaster shows label transfer works only within the same naming convention, the product should ship "vendor naming packs" (Desigo, Metasys, EBO, Honeywell) and let each site save its own pack.

### Gaps
- Brick's "Shepherding"/TagSet inference specific accuracy figures were not found in this pass.
- 223P formal publication status/date: DOE page does not state it; an ASHRAE "Standards Actions June 27 2025" PDF appeared in search ([ASHRAE sajun_27_2025](https://www.ashrae.org/file%20library/technical%20resources/standards%20and%20guidelines/standards%20actions/sajun_27_2025.pdf)) but was not fetched, so whether 223 has been published as final is unconfirmed.
- No field reports from Reddit r/BuildingAutomation / r/PLC were gathered in this pass on real-world tagging effort (hours per 1,000 points).

---

## 3. Historians, time-series stores and edge integration tools

### Takeaway
For an offline single-site product, a relational + time-series database (PostgreSQL/TimescaleDB or embedded SQLite/DuckDB for small installs) behind a protocol-collector layer (Telegraf / Node-RED / PLC4X / native Python drivers) is the practical pattern; where the site already has AVEVA PI or a BMS trend database, read from it rather than duplicate collection.

### Cited Findings
- The DOE 223P programme lists VOLTTRON (PNNL's open-source building/energy agent platform) as a related integration platform — [DOE BTO: ASHRAE 223P](https://www.energy.gov/cmei/buildings/ashrae-standard-223p).
- PNNL's BACnet-to-Brick tagging work was done in the PNNL/VOLTTRON ecosystem on real PNNL buildings — [PNNL publication](https://www.pnnl.gov/publications/automated-tagging-and-semantic-mapping-bacnet-metadata-brick-schema-building).

### Inferences
- [domain knowledge, not re-verified this pass] Options:
  - AVEVA (OSIsoft) PI: de-facto historian in large pharma; has Asset Framework (AF) for equipment hierarchy and event frames for batches; commercial licence. If Servier group already has PI, integrate through PI Web API / OLEDB / AF SDK read-only.
  - InfluxDB (v2/v3) + Telegraf: Telegraf has input plugins for Modbus, OPC UA, MQTT, SNMP; easy offline install. Licence/feature changes between InfluxDB versions should be checked before committing.
  - TimescaleDB (PostgreSQL extension): SQL joins between time series and master data (meters, batches, tariffs) are a big advantage for a calculation engine and for audit trails; continuous aggregates for 15-min/hourly/daily roll-ups.
  - Apache IoTDB: strong compression for many sensors, less common in pharma.
  - Node-RED: fast for connectors and prototyping, but flows are hard to validate/version under GxP-style change control; better as a non-GxP edge helper.
  - Apache PLC4X: one API for many industrial protocols (S7, Modbus, OPC UA, EtherNet/IP, BACnet partial) in Java/Go/Python.
  - Eclipse Ditto: digital-twin "things" service; heavy for a standalone product.
- Recommended layering: Connectors → raw-point registry → buffer (store-and-forward) → time-series DB (raw, immutable) → VEE layer writes a separate "validated" series with quality flags → calculation engine reads only validated series → reports. Keeping raw and validated data separate is also what makes data-integrity review possible (see section 6).

### Gaps
- Current licence terms of InfluxDB 3 Core/Enterprise, TimescaleDB community vs Apache licence, and AVEVA PI pricing were not checked in this pass.
- GitHub activity levels for Telegraf, Node-RED, PLC4X, IoTDB, Ditto could not be retrieved (GitHub API blocked in this session).

---

## 4. ISA-95 / ISA-88 and linking energy to production orders and batches (energy per batch, per tablet)

### Takeaway
Energy per batch/per unit is done by joining time-stamped meter data with batch/order start-stop events from MES/ERP (ISA-95 level 3/4) and ISA-88 equipment/phase states, then allocating shared utilities (HVAC, PW, compressed air) by a documented allocation key. The German VDI 5600 Part 6 treats energy management explicitly as an MES task.

### Cited Findings
- VDI 5600 Part 6 (October 2017, 16 pages, German/English) describes energy management as an MES task: planning energy demand along the production process, then detecting, monitoring, analysing, controlling and reducing it; it describes how energy management integrates into an MES, relationships to other MES tasks, and practical recommendations; mainly aimed at discrete manufacturing — [DIN Media: VDI 5600 Blatt 6](https://www.dinmedia.de/en/technical-rule/vdi-5600-blatt-6/276110839).
- Siemens markets "batch production sustainability" (energy/resource per batch) as part of its process/batch automation portfolio — [Siemens: batch production sustainability](https://www.siemens.com/en-us/industries/consumer-packaged-goods/food-beverage/batch-production-sustainability/) (located by search, not fetched).
- Patent literature exists on monitoring/controlling energy cost per production lot — [US 10845782 "Method for monitoring and controlling the energy cost for the production of a product lot"](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10845782) (located by search, not fetched).
- An academic treatment of energy in batch-process MES/ISA-95 context: [Frontiers in Energy Research 2014, 10.3389/fenrg.2014.00044](https://www.frontiersin.org/articles/10.3389/fenrg.2014.00044/pdf) (located by search, not fetched).

### Inferences
- For this site, the data join is: Oracle ERP process orders / batch numbers + quantities (tablets, packs) + the live OEE application's machine states (run/idle/breakdown per line) + meter series. Practical allocation tiers:
  1. Direct metered (machine/line sub-meter): kWh in the batch window.
  2. Shared process utilities (compressed air, PW, clean steam, chilled water): allocate by measured consumption if sub-metered, else by run-hours × rated load or by engineering keys.
  3. Building HVAC (the largest pharma load, cleanroom air changes run 24/7): allocate by area/grade × hours, or report as a fixed "site base load" not driven by batches. Being explicit about which tier each number comes from is essential for credibility.
- ISA-95 B2MML (XML) is the usual exchange format for orders/batches between ERP and MES; if the site has no MES, export from Oracle ERP + OEE app is the pragmatic source. The platform should accept CSV/SQL imports of orders with start/end timestamps and equipment IDs.
- The site already maintains ISO 50001 SEU workbooks (from memory store); the same SEU list should become the top level of the meter hierarchy and the EnPI (energy performance indicator) definitions in the engine, e.g. kWh per 1,000 tablets, m³ PW per batch, kWh per m³ air.

### Gaps
- No primary ISA-95 (IEC 62264) text or MESA guidance on energy KPIs (ISO 22400-2 includes some energy KPIs) was fetched in this pass.
- No public case study of energy-per-tablet in solid-dose pharma was found in this pass.

---

## 5. Data validation: VEE rules, gap filling, meter-hierarchy reconciliation

### Takeaway
Utility-grade MDM systems (e.g. Oracle MDM) define a ready-made catalogue of deterministic validation and estimation rules that can be copied almost one-to-one into the platform; the key additions for an industrial site are hierarchy balance checks (parent vs sum of children) and counter-rollover handling.

### Cited Findings
- Oracle Utilities Meter Data Management (v25.4) validation rules include: Consecutive Interval Check, Duplicate check, Dynamic Comparison (vs historical sum/min/max/average/median/std-dev), High/Low Check normalized by average daily usage, Inactive Measurement Check, Interval Size Validation, Interval Spike Check, Multiplier Check, Negative Consumption Check, Prolonged Estimation Check, Raise Missing Quantity Exception, Sum Check (interval data vs register/scalar totals over a period), Unit of Measure Check, Zero Consumption Check (with outage awareness) — [Oracle MDM: Configuring VEE Rules](https://docs.oracle.com/en/industries/energy-water/meter-data-management/254/mdm-user-guides/Topics/D1_AG_Configuring_VEE_Rules.html).
- Oracle MDM estimation rules include: Interval Interpolation (linear between prior and next valid intervals), Interval Averaging from history, Profile Estimation, Proxy Day Estimation (days with similar temperature), Interval Adjustment from Scalar (re-scale intervals so they match the register total), Scalar Proration, and creation of a separate estimation record for gaps rather than overwriting data — [Oracle MDM: Configuring VEE Rules](https://docs.oracle.com/en/industries/energy-water/meter-data-management/254/mdm-user-guides/Topics/D1_AG_Configuring_VEE_Rules.html).
- Decision rules (exception handler, VEE groups selected by device/meter characteristics) let different rule sets apply to different meter types — [Oracle MDM: Configuring VEE Rules](https://docs.oracle.com/en/industries/energy-water/meter-data-management/254/mdm-user-guides/Topics/D1_AG_Configuring_VEE_Rules.html).
- Historical utility VEE working documents (California PUC) and a PNNL technical report on data validation are additional references: [CPUC interval VEE](https://files.cpuc.ca.gov/wkgrp/wk-group/dai/pswg3/intervalvee.doc), [PNNL-24331](https://www.pnnl.gov/main/publications/external/technical_reports/PNNL-24331.pdf) (located by search, not fetched).
- Plaster found time-series behaviour alone is a weak signal for identifying point type — so data checks should validate, not identify, points — [Plaster paper](https://par.nsf.gov/servlets/purl/10106908).

### Inferences
- Minimum deterministic VEE set for the product: (a) timestamp checks (duplicates, wrong interval size, clock drift); (b) range/physical-limit checks per point class (e.g. chilled water supply 4–15 °C, power factor 0–1, kW ≤ CT rating); (c) rate-of-change/spike; (d) flat-line/stuck value; (e) negative or zero consumption with operating-state awareness (zero is valid during shutdown); (f) totalizer rollover and meter replacement/reset handling; (g) unit and multiplier (CT/PT ratio) check; (h) hierarchy balance: parent − Σchildren = unmetered/losses, flag when the residual leaves its usual band (e.g. ±5–10% for electrical, wider for water/air — site-specific, to be tuned); (i) energy-balance cross-checks (e.g. chiller kW vs cooling tons → COP plausibility; compressor kW vs air flow → specific power).
- Estimation priority: linear interpolation for short gaps (minutes–hours), totalizer-constrained re-scaling when the cumulative register is valid, same-weekday/same-production-state profile for longer gaps; every estimated value carries a quality flag and the rule ID, and the raw value is never overwritten (audit-trail friendly).

### Gaps
- No authoritative numeric thresholds for industrial sub-meter hierarchy balance were found; tolerances must be set per site from meter accuracy classes (IEC 62053 classes for electricity meters, not verified here).

---

## 6. GMP considerations: GAMP 5 2nd ed., GxP vs non-GxP, Part 11 / Annex 11, cybersecurity

### Takeaway
An energy/sustainability analytics platform that only reads data and produces savings/CO2 reports is normally non-GxP (no product-quality decision), but it touches GxP systems (BMS/EMS that monitor cleanroom conditions), so the integration must be strictly read-only and not alter validated systems. Building it with GAMP 5 good practice (configurable Category 4-style design, audit trail, change control) makes it acceptable in multinational pharma and future-proof against the 2025 Annex 11 draft.

### Cited Findings
- GAMP 5 2nd edition: Category 3 = standard non-configured software; Category 4 = configured (no custom code), e.g. setting alarms and thresholds; Category 5 = custom code, validation effort can be very high. The system owner, not the vendor, decides the category. Continuous monitoring systems are typically Category 4. GAMP 5 2nd edition keeps the categories but treats them as one factor in a risk-based approach; components of different categories can be combined — [Vaisala: Selecting the right GAMP 5 category for your EMS (2024)](https://www.vaisala.com/en/blog/2024-08/selecting-right-gampr-5-software-category-your-environmental-monitoring-system).
- ISPE GAMP 5 Guide 2nd Edition official page and table of contents — [ISPE GAMP 5 2nd Edition](https://ispe.org/publications/guidance-documents/gamp-5-guide-2nd-edition), [TOC PDF](https://ems.ispe.org/sites/default/files/publications/guidance-documents/2022-TOC/ISPE-GAMP5-Ed2_TOC.pdf) (located by search, not fetched).
- EU GMP Annex 11 revision: drafts of Annex 11, Chapter 4 and new Annex 22 (AI) were published 7 July 2025 with comments until 7 October 2025; finals planned from 2026. The draft adds detailed audit-trail requirements with timely review (Section 12), detailed alarm verification and non-erasable alarm logs (Section 8), risk of manual entry instead of electronic interfaces and encryption of critical data (Section 10), detailed IT security (firewalls, patching, virus protection, disaster recovery with RTO/RPO, regular penetration tests for critical systems) (Section 15), a new periodic review section (Section 14), backup/restore testing and archiving (Sections 16–17), and references to 21 CFR Part 11 definitions for e-signatures (Section 13) — [ECA Academy: Annex 11 Draft – First Analysis](https://www.gmp-compliance.org/gmp-news/annex-11-draft-first-analysis) (secondary summary). Consultation page: [European Commission stakeholders consultation](https://health.ec.europa.eu/consultations/stakeholders-consultation-eudralex-volume-4-good-manufacturing-practice-guidelines-chapter-4-annex_en).
- The draft Annex 22 covers AI in GMP; this supports the user's choice of a deterministic, non-AI calculation engine for anything near GxP — [PharmTech, Aug 2025](https://www.pharmtech.com/view/stakeholders-consultation-on-gmp-annex-11-chapter-4-and-new-annex-22) (located by search, not fetched).
- Vendor guidance on GAMP 5 for EMS-type systems also exists from Honeywell and COPA-DATA — [Honeywell: GAMP 5 second edition](https://www.honeywell.com/us/en/insights/articles/gamp-5-second-edition), [COPA-DATA](https://issuu.com/copa-data/docs/iu40_en/s/24902393) (located by search, not fetched).

### Inferences
- GxP impact decision for this platform (to be confirmed by site QA in a system-level impact assessment): non-GxP if it (1) never writes to BMS/EMS/PLC, (2) is not used for batch release, environmental-monitoring excursion decisions or deviation evidence, (3) is not the record of cleanroom temperature/humidity/pressure. If any of those change, it becomes GxP and needs CSV/CSA. Recommendation: design to "GxP-ready" anyway (audit trail, user roles, e-records, change control, backup/restore), because the cost is small at design time and multinational QA will ask.
- Data integrity (ALCOA+) features to build in: immutable raw store; separate validated/estimated series with flags and rule ID; audit trail of every mapping change, VEE edit, emission-factor or tariff change; versioned calculation methods so a report can be re-produced exactly; time sync (NTP) and UTC storage.
- Cybersecurity: [domain knowledge, not re-verified this pass] IEC 62443 zones-and-conduits: place the collector in an OT DMZ (level 3.5); allow only outbound/read-only conduits from BMS/EMS to the platform; for highest assurance use a unidirectional gateway (data diode) so no traffic can flow back into the BMS network. With BACnet, note that BACnet/IP is unauthenticated (BACnet/SC adds TLS) — a read-only client still can write if misconfigured, so the connector code itself must have no write path (enforce in software + firewall rules allowing only read services where the firewall supports BACnet DPI).

### Gaps
- Exact text of 21 CFR Part 11 applicability to non-GxP utility systems and ISPE "GAMP Good Practice Guide: IT Infrastructure Control" / "Operational Technology" guidance were not fetched.
- IEC 62443-3-3 security-level requirements and data-diode vendor specifics (Waterfall, Owl, Hirschmann/Siemens) were not fetched in this pass.
- Whether the final Annex 11 (2026) has been adopted by the date of this research was not confirmed.

---

## 7. Offline/standalone deployment and reusable open-source projects

### Takeaway
Three deployment tiers fit the requirement: (A) single Windows/Linux server with a local database (fully offline, simplest to validate), (B) Docker Compose on an on-prem VM (connectors + DB + web UI), (C) a desktop app (Tauri/Electron) with embedded SQLite/DuckDB for analysis-only use from imported files. Air-gapped updates should be signed offline bundles under change control. Open-source building blocks exist for every protocol and for Brick/Haystack, but their current activity levels could not be measured in this session.

### Cited Findings
- DOE lists VOLTTRON, BOPTEST, Spawn and Open Building Control as related open projects to 223P tooling, and states the 223P team is building templates, compliance validators and translators to/from other schemas — [DOE BTO: ASHRAE 223P](https://www.energy.gov/cmei/buildings/ashrae-standard-223p).
- BACpypes3 (Python BACnet stack) and BAC0 (higher-level BACnet scripting on top of BACpypes) have active documentation sites — [BACpypes3 docs](https://bacpypes3.readthedocs.io/en/latest/gettingstarted/running.html), [BAC0 docs](https://bac0.readthedocs.io/en/stable/_modules/BAC0/core/functions/Discover.html) (located by search, not fetched).
- An open-source DIY BACnet server/client project by Ben Bartling documents client-side discovery of external devices — [diy-bacnet-server](https://bbartling.github.io/diy-bacnet-server/client-bacnet.html) (located by search, not fetched).
- Haystack 5 models can be exported to RDF/Turtle, so a Brick/RDF-based core can still import Haystack-tagged BMS data — [Project Haystack press release](https://www.einpresswire.com/article/811898201/project-haystack-unveils-haystack-5-with-xeto-schema-language-and-rdf-integration-at-haystack-connect-2025).

### Inferences
- [domain knowledge, not re-verified this pass] Candidate reuse list (verify licence and activity before adopting):
  - BACnet: BACpypes3 (MIT), BAC0 (LGPL), bacnet-stack (C).
  - Modbus: pymodbus (BSD).
  - OPC UA: asyncua / opcua-asyncio (LGPL), open62541 (MPL-2.0, C).
  - MQTT/Sparkplug: Eclipse Mosquitto broker, Eclipse Tahu (Sparkplug reference).
  - Semantic: py-brickschema (Brick validation/inference with rdflib + SHACL), NREL BuildingMOTIF (template-based model creation, 223P/Brick), Haystack libraries (j2inn haystack-core, SkySpark-related defs), Xeto.
  - Platforms/edge: VOLTTRON (PNNL), Node-RED, Telegraf, Apache PLC4X.
  - Storage: PostgreSQL + TimescaleDB, SQLite/DuckDB for embedded, InfluxDB.
  - Desktop: Tauri (Rust core, small footprint) or Electron.
- Licensing: LGPL/MPL components are generally fine for a commercial product if used as libraries; GPL/AGPL components (some historians/visualisers) need care for a product to be sold to multinationals.
- Offline update pattern: versioned, digitally signed install bundles (containers exported with `docker save`, or MSI/AppImage) carried on approved media, with release notes and a regression test report per version — this doubles as GAMP change-control evidence.
- Suggested reference architecture (summary for the report writer):
  1. Connectors (read-only): BACnet/IP, Modbus TCP/RTU (via gateway), OPC UA, MQTT/Sparkplug, M-Bus, file/SQL import (BMS trend exports, Oracle ERP orders, OEE states, CMMS asset list, utility bills).
  2. Discovery & raw-point registry.
  3. Semantic mapping service: rule packs + unit hints + human confirmation → plant utilities model (Brick/223P-aligned, Haystack tags exported).
  4. Time-series store: raw (immutable) + validated (VEE flags).
  5. Deterministic calculation engine (EnPIs, baselines/regression per ISO 50006, savings, CO2 Scope 1/2 with versioned emission factors, best-practice gap rules per utility).
  6. Reporting/UI; audit trail; role-based access; backup/restore.
  7. Deployment: single server or Docker on-prem in OT DMZ; optional data diode; desktop "offline analyst" edition reading exported files.

### Gaps
- GitHub stars/last-commit/licence for VOLTTRON, BACpypes3, BAC0, pymodbus, asyncua, open62541, py-brickschema, BuildingMOTIF, PLC4X, Ditto, Node-RED, Telegraf, IoTDB, TimescaleDB, Tahu, Tauri could NOT be retrieved: the GitHub API was blocked for these repos in this session and the OSS-Insight host was blocked by the proxy. The report writer should flag activity levels as unverified, or a follow-up pass with GitHub access should fill them.
- No benchmark of real offline/air-gapped energy platforms in pharma (e.g. how Siemens, Schneider, ABB or AVEVA deploy on-prem EnMS) was gathered in this pass.
