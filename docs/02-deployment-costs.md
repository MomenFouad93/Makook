# ابنِ offline أولاً: كيف يُسلَّم «مكوك للمرافق» وكم يكلّف

**ملحق للتقرير الرئيسي «منصة تحسين الطاقة والاستدامة للمصانع». لا يعيد كتابته، بل يجيب عن: كيف يسلّم الآخرون هذا المنتج، وماذا يحتاج الموقع، وماذا ستحتاج أنت وكم ستصرف، وما الذي يشتريه كل إنفاق إضافي.**

**الخلاصة أولاً (BLUF):** خارج مصر، المنتج نفسه يُشحن بأكثر من شكل. Siemens تبيع SIMATIC Energy Manager على ثلاثة أهداف: On-Premises وIndustrial Edge وسحابة Insights Hub ([Siemens](https://www.siemens.com/en-us/products/simatic-energy-management/energy-manager/)). وKBC تبيع Visual MESA «on premise or on the cloud» وهو Docker-ready ([KBC](https://www.kbc.global/resources/downloads/visual-mesa-energy-management-system-data-sheet.pdf)). أما دفاتر الكربون فكلها سحابية فقط. لمصنع أدوية، الشكل الرابح هو **on-prem في OT DMZ بقراءة فقط، والسحابة اختيارية لاحقاً**. لذلك التوصية الواحدة: **محرك Python واحد بهدفين:** (أ) حزمة offline من ملفات (Excel وHTML مستقل ومحرك محلي) تعمل على لابتوب لا يفتح روابط claude.ai، وهي الـ demo، و(ب) خادم Docker داخل الموقع للمراحل الحية. **المرحلة 0 لا تحتاج أي هاردوير جديد**. ربط القراءة الحي يحتاج نحو **2,600 دولار** (edge PC وgateway) مع برمجيات مفتوحة المصدر بلا رسوم. العدادات الفرعية هي البند الثقيل: نحو **60 إلى 150 ألف دولار** لموقع متوسط قبل التركيب **[تقديري]**. أدلة العائد متدرجة: المراقبة وحدها وسيط **4%**، والـ FDD وسيط **9%** ([LBNL](https://bies.lbl.gov/sites/default/files/Smart%20Energy%20Analytics%20Campaign%20Year%203%20Report_LBNL_11.1.19.pdf))، والتحسين الآلي **5% إلى 11%** في اختبارات GSA ([GSA](https://www.gsa.gov/system/files/050-EMIS%20with%20ASO-Infographic-508.pdf)). أما ما فوق ذلك فادعاءات بائعين أو حالات مفردة. كمؤسس، تكلفتك في المرحلة 0 هي وقتك فقط. الـ MVP بفريق صغير نحو **35 إلى 45 ألف دولار**، والشركة v1 نحو **160 إلى 250 ألف دولار سنوياً** **[تقديري]**. أقرب نموذج لمسارك هو **Exergenics**: مهندس واحد، ومرفق واحد (chillers)، ومنحة حكومية، ثم نحو 100 موقع بعشرة موظفين، ثم بيع لـ Munters في ديسمبر 2026 ([Startup Daily](https://www.startupdaily.net/topic/business/melbourne-software-startup-exergenics-get-muntersed-in-cool-25-acquisition-deal/?source=newscura)). **قبل أي خطوة:** حسم الملكية الفكرية مع جهة عملك، لأن المنتج قريب جداً من نطاق وظيفتك.

**سعر الصرف المستخدم في كل التقرير:**

| العملة | السعر المستخدم | المصدر والتاريخ |
|---|---|---|
| USD | **54.2 جنيه** (البنك المركزي: 54.15 شراء / 54.25 بيع) | البنك المركزي المصري، الخميس 17 ديسمبر 2026 ([بنوك 24](https://www.bnok24.com/2026/12/سعر-الدولار-اليوم-الخميس-17-ديسمبر-2026-مقاب/)) |
| EUR | **58.2 جنيه** (58.10 / 58.34) | البنك المركزي المصري، 16 ديسمبر 2026 ([بنوك 24](https://www.bnok24.com/2026/12/أسعار-العملات-العربية-والأجنبية-في-ا-554/)) |
| GBP | **69.6 جنيه** (69.44 / 69.80) | المصدر نفسه |

التحويلات كلها حسابنا، والأسعار الأصلية قوائم أو موزّعين بالخارج، **ولا تشمل جمارك مصر أو هامش الموزّع المحلي أو ضريبة القيمة المضافة**.

**مفتاح العلامات:** **[تقديري]** = استنتاجنا الهندسي أو حسابنا، وليس من مصدر. **[غير مُتحقق]** = رقم ظهر في عنوان نتيجة بحث أو مصدر ضعيف. **[ادعاء بائع]** = رقم تسويقي بلا قياس مستقل.

---

## الملاحظة (Observe): كيف يسلّم العالم هذا المنتج

### خمسة نماذج تسليم، والصناعات المنظَّمة تختار on-prem أو edge

| النموذج | أمثلة حقيقية بالاسم | كيف يعمل | يناسب | لا يناسب |
|---|---|---|---|---|
| **1. SaaS سحابي** | Microsoft Sustainability Manager من **4,000 دولار شهرياً لكل tenant** ([TrustRadius](https://www.trustradius.com/products/microsoft-cloud-for-sustainability)). Watershed من منتصف خانة عشرات الآلاف إلى أكثر من **100 ألف دولار سنوياً** ([ESG News](https://esgnews.com/persefoni-vs-watershed/)). Prescriptive Data EMIS بسعر **0.10 دولار/قدم²/سنة** ([GSA](https://www.gsa.gov/system/files/050-EMIS%20with%20ASO-Infographic-508.pdf)). Schneider Resource Advisor+ | البيانات تُرفع إلى سحابة البائع، والتحديث مركزي | دفاتر الكربون، والتقارير متعددة المواقع | بيانات OT من مصنع GMP لا تخرج بسهولة. كل دفاتر الكربون التي راجعناها سحابية فقط، ولم نرَ لها خياراً on-prem **[ملاحظة من مراجعتنا للسوق]** |
| **2. Hybrid: edge مع سحابة** | Siemens SIMATIC Energy Manager: On-Premises وIndustrial Edge وInsights Hub ([Siemens](https://www.siemens.com/en-us/products/simatic-energy-management/energy-manager/)). Schneider عند Takeda سنغافورة: EcoStruxure Building Operation وAVEVA System Platform وModicon Edge Control ([Schneider](https://www.se.com/ae/en/work/campaign/life-is-on/case-study/takeda/)). Ignition Edge مع Cloud Edition ([Inductive Automation](https://inductiveautomation.com/pricing)) | جهاز في الموقع يجمع ويحسب، ونسخة مجمّعة في السحابة | الشركات متعددة المواقع | يحتاج موافقة IT/OT على أي اتصال خارجي |
| **3. On-prem server أو Docker** | KBC Visual MESA: on-prem أو سحابي، Docker-ready ([KBC](https://www.kbc.global/resources/downloads/visual-mesa-energy-management-system-data-sheet.pdf)). Aspen Utilities Planner ([AspenTech](https://www.aspentech.com/ja/products/pages/aspen-utilities-planner)). Makkook DIOS: API أو standalone أو on-prem، و«Live in 3 months» ([makkook.ai/dios](https://makkook.ai/dios)). Ignition Standard بترخيص دائم ([Inductive Automation](https://inductiveautomation.com/pricing)) | خادم داخل شبكة العميل، بلا اتصال خارجي إلزامي | المحسِّنات على مستوى الموقع، والصناعات المنظَّمة | التحديثات أبطأ، وتحتاج حزماً موقّعة |
| **4. Appliance مدمج** | Atlas Copco Optimizer 4.0: لوحة **32 kg**، شاشة 12"، IP54، حتى 60 آلة، مع web server مدمج، ويُباع في مصر ([Atlas Copco Egypt](https://atlascopco.com/content/dam/atlas-copco/local-countries/egypt/documents/Optimizer%204.0%20Leaflet.pdf)) | جهاز تحكم يملك الخوارزمية ويكتب على المعدات | مرفق واحد بحلقة مغلقة | لا يغطي الموقع كله. سوق الـ OEMs صعب الدخول |
| **5. Desktop/offline** | DOE MEASUR (أداة سطح مكتب مجانية) **[غير مُتحقق في هذه الجولة]** | تحليل من ملفات مستوردة على جهاز المحلل | التدقيق والـ replay والتدريب | لا يعمل لحظياً |

**ملاحظتان حاسمتان من الأدلة:**
- **المنتج نفسه يُشحن بأكثر من شكل.** Siemens بثلاثة أهداف، وIgnition بترخيص دائم أو سحابي. معنى ذلك: قاعدة كود واحدة وأهداف نشر متعددة.
- **محسِّنات المرفق الواحد** (الهواء المضغوط والـ chillers) تبيعها الشركات المصنّعة كأجهزة. Optimizer 4.0 يتيح Modbus TCP وEtherNet/IP عبر SMART2SCADA ([Atlas Copco](https://atlascopco.com/content/dam/atlas-copco/local-countries/egypt/documents/Optimizer%204.0%20Leaflet.pdf)). إذن منتجك **يقرأ منها ولا ينافسها**.

لم نجد مسحاً منشوراً لنسبة مواقع الأدوية التي تستخدم السحابة مقابل on-prem. تفضيل on-prem في الأدوية **استنتاج** من متطلبات GxP ومسودة Annex 11، ومن أن الموردين الكبار يعرضون on-prem كخيار أساسي.

### ما يُركَّب في الموقع: البوابات رخيصة، والعدادات هي التكلفة

| البند | المنتج المرجعي | السعر الأصلي | بالدولار | بالجنيه |
|---|---|---|---|---|
| Edge PC صناعي | Siemens SIMATIC IPC127E، Atom E3940، 4 GB ([RS Ireland](https://ie.rs-online.com/web/p/iot-gateways/2519145)) | €1,639.84 قبل الضريبة | ~1,760 | ~95,400 |
| Gateway بروتوكولات | Moxa MGate 5217I-600-T، Modbus إلى BACnet/IP، IEC 62443 ([RS UK](https://uk.rs-online.com/web/p/iot-gateways/2552490)) | £675.92 قبل الضريبة | ~870 | ~47,000 |
| عداد كهرباء Class 0.2S | Schneider PowerLogic PM5560 ([Schneider Egypt](https://eshop.se.com/eg/pm5560-power-meter-63rd-h-8t-cl0-2-4i2o-metsepm5560.html)). المتجر المصري بلا سعر | ~2,880 **[غير مُتحقق، سعر تجزئة مرتفع]** ([Newegg](https://www.newegg.com/p/2A7-00FK-00034)) | ~2,880 | ~156,000 |
| عداد تدفق ultrasonic clamp-on (مياه/CHW) | DwyerOmega UFM-DWG، ±1%، Modbus RTU ([DwyerOmega](https://www.dwyeromega.com/en-in/clamp-on-transit-time-ultrasonic-flow-meter-for-2-5-in-to-10-in-pipes/p/UFM-DWG-Series)) | من $3,375 إلى $3,493 | 3,375–3,493 | 183,000–189,000 |
| عداد هواء مضغوط | VPInstruments VPFlowScope ([Instrumart](https://www.instrumart.com/products/174084/vpinstruments-vpflowscope-in-line-flow-meter)) | من $1,200 (in-line) إلى $2,708 (insertion) **[غير مُتحقق]** | 1,200–2,708 | 65,000–147,000 |
| Data diode (اختياري) | فئة دخول OT ([مدونة، موثوقية منخفضة](https://resources.oreateai.com/resources/how-much-does-a-data-diode-really-cost)) | $5k–25k + نحو 20% دعم سنوي | 5,000–25,000 | 271,000–1,355,000 |

**ما لم نجد له سعراً:** تكلفة تركيب العداد (CTs، والعمل في اللوحة، والكابلات، والتشغيل)، وعدادات البخار وBTU، وأسعار data diode بأسماء موردين. **تكلفة التركيب كثيراً ما تساوي ثمن العداد أو تزيد عليه** **[تقديري]**. ملاحظة مهمة: تقرير LBNL يستبعد تكلفة العدادات من أرقامه ([LBNL](https://bies.lbl.gov/sites/default/files/Smart%20Energy%20Analytics%20Campaign%20Year%203%20Report_LBNL_11.1.19.pdf)).

### البرمجيات: الطبقة المفتوحة المصدر تغطي كل شيء بلا رسوم

| الطبقة | الخيار المفتوح المصدر | الترخيص والتكلفة | الخيار التجاري | السعر |
|---|---|---|---|---|
| **Solver (LP/MIP)** | HiGHS، الافتراضي في SciPy وMATLAB ([Wikipedia](https://en.wikipedia.org/wiki/HiGHS_optimization_solver)) | MIT، **$0** | Gurobi | وسيط **25,800 دولار/سنة** (نحو **1.40 مليون جنيه**)، ونطاق من 11,364 إلى 110,886 ([Vendr](https://www.vendr.com/marketplace/gurobi)). الرخصة الأكاديمية مجانية **لغير الاستخدام التجاري فقط** ([Gurobi](https://www.gurobi.com/academia/academic-program-and-licenses/)) |
| **لغة النمذجة** | Pyomo ([GitHub](https://github.com/Pyomo/pyomo)) | BSD، $0 | GAMS | قائمة أسعار حسب الجهاز (لم تُجلب) ([GAMS](https://www.gams.com/sales/pricing_machine_based_regular/)) |
| **Baseline وM&V** | OpenDSM ([GitHub](https://github.com/opendsm/opendsm)) | Apache-2.0، $0 | داخل أجنحة Siemens وSchneider | غير منشور |
| **الموصِّلات** | BACpypes3، وpymodbus، وasyncua **[تراخيص غير مُتحققة]** | MIT / BSD / LGPL | Kepware، أصبح تابعاً لشركة Velotic | بلا قائمة أسعار عامة ([Velotic](https://www.velotic.com/products/kepware)) |
| | | | Ignition Edge IIoT | **945 دولار** (~51,000 جنيه) ([Ignition](https://inductiveautomation.com/pricing/list)) |
| **Historian/DB** | PostgreSQL مع TimescaleDB، وDuckDB/SQLite **[غير مُتحقق]** | $0 | AVEVA PI | **أكثر من 25 ألف دولار/سنة لـ 5,000 tag** (أكثر من 1.36 مليون جنيه)، وهو تقدير منافس متحيّز ([TDengine](https://tdengine.com/pricing-comparison-tdengine-vs-pi-system/)) |
| | | | Ignition Industrial Historian suite | 3,500 دولار ([Ignition](https://inductiveautomation.com/pricing/list)) |
| **الواجهة** | واجهة ويب خاصة بك | $0 | Ignition Perspective | 11,225 دولار ([Ignition](https://inductiveautomation.com/pricing/list)) |
| **حزمة Ignition كاملة لموقع** | — | — | Platform + Historian + Perspective | **~15,925 دولار** (~863,000 جنيه) ترخيص دائم، و**16% إلى 24%** دعم سنوي ([Ignition](https://inductiveautomation.com/pricing)) **[الجمع حسابنا]** |
| **توقيع الكود** | — | — | Sectigo OV إلى DigiCert EV | **219 إلى 685 دولار/سنة** (12,000 إلى 37,000 جنيه)، والمفتاح على hardware token إلزامياً منذ 2023 ([SSL Dragon](https://www.ssldragon.com/ssl-certificates/code-signing/)) |

**قاعدة الترخيص (من التقرير الرئيسي):** مكتبات LGPL وMPL مقبولة كمكتبات. أما GPL وAGPL فتُستبعد من أي مكوّن تبيعه. مثال ذلك واجهة OpenEMS المرخّصة بـ AGPL-3.0 ([GitHub](https://github.com/OpenEMS/openems)).

**هل تحتاج Gurobi؟** ليس في البداية. مسألة dispatch لمرافق موقع واحد صغيرة (عشرات الوحدات، و96 فترة يومياً). HiGHS يكفي غالباً **[تقديري]**. لكن في حالة unit-commitment صعبة منشورة احتاج HiGHS أكثر من 5,643 ثانية، مقابل 80 ثانية لـ Gurobi ([Julia Discourse](https://discourse.julialang.org/t/142786)). القرار يُتخذ بعد قياس زمن الحل على بيانات حقيقية، لا قبله.

### ستة نماذج تسعير في السوق

| النموذج | المرجع | الرقم |
|---|---|---|
| ترخيص دائم + صيانة | Ignition | دعم من 16% إلى 24% سنوياً ([Ignition](https://inductiveautomation.com/pricing)) |
| اشتراك حسب الحجم | GSA EMIS | 0.10 دولار/قدم²/سنة ([GSA](https://www.gsa.gov/system/files/050-EMIS%20with%20ASO-Infographic-508.pdf)) |
| لكل عداد أو نقطة | LBNL (وسيط، بدون هاردوير) | EIS: **149 دولار/عداد/سنة** و408 دولار/مبنى/سنة. FDD: **5 دولار/نقطة/سنة** و**3,503 دولار/مبنى/سنة**، ورسوم أولية 12,500 دولار/مبنى ([LBNL](https://bies.lbl.gov/sites/default/files/Smart%20Energy%20Analytics%20Campaign%20Year%203%20Report_LBNL_11.1.19.pdf)) |
| ترخيص سنوي لكل engine + رسوم تنفيذ | Makkook DIOS | بلا أسعار منشورة ([makkook.ai/dios](https://makkook.ai/dios)) |
| Shared savings وعقود أداء | IEA | من 2 إلى 20 سنة. أكثر من 75% من العقود في اليابان والفلبين shared savings. لا توجد نسب تقسيم قياسية ([IEA](https://www.iea.org/reports/energy-service-companies-escos-2/esco-contracts)) |
| Efficiency-as-a-Service | DOE | الدفع لكل وحدة طاقة موفّرة، من 5 إلى 15 سنة، ومشاريع من **250 ألف دولار فأكثر** ([DOE](https://betterbuildingssolutioncenter.energy.gov/financing-navigator/option/efficiency-a-service)) |
| عقد تشغيل طويل بضمان أداء | Siemens عند Ferring | 12 سنة full-service، ووفر نحو 925 ألف يورو/سنة ([Siemens](https://www.siemens.com/en-us/campaigns/ferring-climate-friendly-energy-supply/)) |

**عن الـ Pilot:** مثال ممارس صناعي: POC بـ **25 ألف دولار** على 3 أشهر، والنتائج حول اليوم 45. العميل يراه مشروعاً بـ **150 ألف دولار** بعد إضافة التكامل والتحكم والسفر. والنصيحة: سعّر الـ POC «لتحصل على بيانات التكلفة الكاملة عندهم، لا لتغلق الصفقة» ([Deploy95](https://deploy95.substack.com/p/pricing-beyond-the-poc)).

### الشركات المشابهة: مهندس واحد ومرفق واحد ثم بيع لـ OEM

| الشركة | البداية | التمويل | الحجم | النهاية |
|---|---|---|---|---|
| **Exergenics** (ملبورن، chillers) | Iain Stewart، طالب هندسة بيئية، بدأ من تدريب صيفي 2016، والإطلاق نحو 2019 | Melbourne Accelerator وEnergyLab وArtesian وMirvac، ومنحة حكومية **656,200** (دولار أسترالي على الأرجح) | **نحو 1.5 مليون مبيعات سنوية، وأكثر من 100 موقع، و10 موظفين**. ومدرج كمنتج على موقع Siemens | Munters تستحوذ عليها بما يصل إلى نحو **25 مليون** مع earn-outs (نحو 17 ضعف المبيعات)، مقال 3 ديسمبر 2026 ([Startup Daily](https://www.startupdaily.net/topic/business/melbourne-software-startup-exergenics-get-muntersed-in-cool-25-acquisition-deal/?source=newscura)) |
| **BrainBox AI** (مونتريال، HVAC ذاتي) | 2017، والمنتج 2019 | أكثر من 80 مليون دولار | 190 موظفاً | Trane، أُغلقت يناير 2025 ([BetaKit](https://betakit.com/brainbox-ai-acquired-by-irish-hvac-giant-trane-to-cut-building-emissions-using-ai/)) |
| **Phaidra** (سياتل، تحكم صناعي) | 2019، مؤسسون من DeepMind | نحو 60.5 مليون دولار | نحو 100 | مستمرة. تبيع لمراكز البيانات والأدوية والطاقة ([GeekWire](https://www.geekwire.com/2024/phaidra-raises-12m-for-ai-software-that-helps-data-centers-boost-energy-efficiency/)) |
| **Fero Labs** (نيويورك، ML قابل للتفسير) | 2015، دكتوراه من Columbia | Seed 1.6 مليون، وSeries A 9 ملايين، ثم 15 مليون للـ decarbonisation | — | مستمرة. Henkel وVolvo Trucks وCovestro ([AlleyWatch](https://alleywatch.com/2021/08/fero-labs-machine-learning-optimize-manufacturing-industrial-factory-platform-berk-birand/)) |
| **Seeq** (تحليلات صناعية) | 2012، مؤسس باع شركة سابقة لـ Boeing | نحو 165 مليون دولار، منها Saudi Aramco Energy Ventures | عملاء في 36 دولة | مستمرة ([GeekWire](https://www.geekwire.com/2024/industrial-analytics-startup-seeq-lands-50m-to-continue-its-growth/)) |
| **Makkook AI** (القاهرة والمنامة، OR للتخطيط) | فريق أكاديمي من جامعة القاهرة | **35 مليون جنيه من شارك تانك مصر مقابل 7% أسهم و13% advisory shares** ([Scoop Empire](https://scoopempire.com/makkook-ai-lands-egp-35-million-investment-from-two-shark-tank-egypt-investors/)) | — | ترخيص سنوي لكل engine |

---

## التوجّه (Orient): ماذا يعني هذا لك

### نموذج التسليم الموصى به: نواة واحدة بهدفين، ولا سحابة في البداية

| المعيار | SaaS | Hybrid | **On-prem/Docker** | Appliance | **Desktop/offline** |
|---|---|---|---|---|---|
| أمن OT (IEC 62443، OT DMZ، قراءة فقط) | ضعيف | متوسط | **قوي** | قوي | **قوي، لا اتصال أصلاً** |
| GxP: يبقى non-GxP إن لم يكتب ([GAMP 5](https://www.vaisala.com/en/blog/2024-08/selecting-right-gampr-5-software-category-your-environmental-monitoring-system)) | صعب الإثبات | ممكن | **سهل** | يكتب، فهو أصعب | **الأسهل** |
| متطلبك: offline وحتمي | لا | جزئياً | **نعم** | نعم | **نعم** |
| يعمل على لابتوب الشركة الذي يحجب روابط claude.ai | لا | لا | عبر المتصفح المحلي | — | **نعم: ملفات Excel وHTML مستقلة** |
| تكلفة البدء عليك | سحابة وأمن | عالية | منخفضة | هاردوير ومعتمد كـ OEM | **صفر** |
| التحديث | فوري | فوري | حزم موقّعة | firmware | حزم موقّعة |
| **الدور** | لاحقاً، لتجميع بيانات مجهّلة متعددة المواقع | لاحقاً | **المنتج من Tier 1 فما فوق** | لا. نقرأ منه | **الـ demo وTier 0 وأداة المحلل** |

**الحكم:** النموذجان 3 و5 معاً، **من قاعدة كود واحدة**:
- **نواة الحساب** (VEE وbaseline وMILP والقواعد) مكتبة Python واحدة.
- **الهدف الأول:** حزمة offline تقرأ ملفات وتُخرج تقريراً وHTML مستقلاً.
- **الهدف الثاني:** نفس النواة داخل Docker مع موصِّلات قراءة فقط في OT DMZ.

السحابة تأتي فقط عندما يطلب عميل متعدد المواقع تجميعاً، وببيانات مجهّلة. هذا يطابق ما تفعله Siemens وKBC وIgnition، ويميّزك عن دفاتر الكربون السحابية كلها.

### أربع درجات للموقع: كل درجة تشتري دقة أعلى بتكلفة أعلى

| الدرجة | ماذا يُركَّب | الهاردوير والبرمجيات (دولار / جنيه) | ما يكسبه في الدقة | الوفر المتوقع ودرجة الدليل |
|---|---|---|---|---|
| **Tier 0: ملفات فقط (الـ demo)** | لا شيء جديد. تصدير CSV من BMS/EMS، وفواتير 24 إلى 36 شهراً، وملفات SEU، وnameplates، وخطة الإنتاج وOEE | **$0**. لابتوب شخصي، وPython، وHiGHS | دقة محدودة بدقة التصدير (ساعة أو 15 دقيقة) وبالعدادات الموجودة. Baseline شهري يجتاز بوابات ISO 50006 (R²≥0.50، و12 شهراً على الأقل) ([50001 Ready](https://bptraining.ornl.gov/wp-content/uploads/2021/02/2017_04_19-50001-Ready-MV-Protocol.pdf)). مناسب لـ M&V على مستوى الموقع كله | فئة المراقبة: **وسيط 4% بعد سنتين، ونطاق من −6% إلى 31%**، واسترداد 1.5 سنة (n=7) ([LBNL](https://bies.lbl.gov/sites/default/files/Smart%20Energy%20Analytics%20Campaign%20Year%203%20Report_LBNL_11.1.19.pdf)). دليل متعدد المواقع، لكن في مبانٍ تجارية، والوفر غير منسوب للنظام وحده |
| **Tier 1: قراءة حية من BMS/EMS الموجود** | Edge PC وgateway في OT DMZ، والقراءة من خادم BMS (OPC UA أو BACnet/IP read-only)، وfirewall rules، وdata diode اختياري | Edge PC ~1,760 + gateway ~870 = **~2,630 دولار (~142,000 جنيه)**، وبرمجيات مفتوحة $0. **أو** Ignition كامل ~15,925 دولار (~863,000 جنيه). **أو** data diode بين 5 و25 ألف دولار (271,000 إلى 1.36 مليون جنيه). العمل والتكامل **[غير مُسعَّر]** | دقة 15 دقيقة أو أقل، وكشف الأعطال (FDD) لحظياً، وإعادة تحسين كل 15 دقيقة | فئة الـ FDD: **وسيط 9%، ونطاق من −2% إلى 26%**، واسترداد 1.1 سنة (n=17) ([LBNL](https://bies.lbl.gov/sites/default/files/Smart%20Energy%20Analytics%20Campaign%20Year%203%20Report_LBNL_11.1.19.pdf)). **شرط:** أن يعمل المشغّلون بالتوصيات. الاستخدام الجاري يحتاج نحو 9 ساعات شهرياً لكل مبنى |
| **Tier 2: عدادات فرعية + advisory حي** | تدقيق فجوة العدادات أولاً، ثم شراء الناقص فقط. مجموعة توضيحية: 15 إلى 30 عداد كهرباء، و4 إلى 8 BTU، و2 إلى 4 هواء، و1 إلى 3 بخار، و5 إلى 10 مياه **[تقديري]** | **60 إلى 150 ألف دولار (3.25 إلى 8.13 مليون جنيه) للعدادات وحدها [تقديري]**، والتركيب قد يساويها | توزيع الأحمال بالقياس لا بالتقدير (HVAC يمثل 45% إلى 70% من الطاقة وكثيراً بلا عدادات) ([ISPE 2020](https://ispe.org/pharmaceutical-engineering/march-april-2020/two-real-world-experiences-global-sustainability)). معايرة منحنيات المعدات، وM&V على مستوى النظام الفرعي **[قياسي: IPMVP Option B]** | التحسين الآلي ASO: **5% إلى 11% من المبنى كله** في اختبارات GSA ([GSA](https://www.gsa.gov/system/files/050-EMIS%20with%20ASO-Infographic-508.pdf)). ASO كان فقط نحو 2% من الأنظمة المركّبة في حملة LBNL، وبيانات وفره غير كافية |
| **Tier 3: كتابة supervisory** | Conduit منفصل ومُصدَّق، فيه allow-list لنقاط setpoint، وhandshake من المشغّل، وwatchdog. أو الشراكة مع controllers الشركات المصنّعة (Optimizer 4.0، وExergenics) | التكلفة يغلب عليها **CSV/validation والوقت الداخلي**، وهي **[غير مُسعَّرة]**. مرجع: برنامج ISO 50001 كامل كلّف في المتوسط **319 ألف دولار للمنشأة، منها 67% وقت موظفين و9% فقط عدادات**، بوفر 503 آلاف دولار سنوياً واسترداد 1.7 سنة ([LBNL ETA](https://eta.lbl.gov/news/57582/superior-energy-performance-pro)) | دقة التنفيذ: القرار يُطبَّق فعلاً بدل الاعتماد على المشغّل | على مستوى المحطة يمكن أن يكون كبيراً: مختبر أدوية في سان دييجو خفّض kW/ton من 1.60 إلى 0.67 (**−58%**)، لكن مع إعادة تصميم هاردوير، واسترداد 2.3 سنة ([ACHR News 2010](https://www.achrnews.com/articles/157011-optimization-process-locates-cure-for-pharma-labs-energy-ailments-params-article-94445)). Exergenics من 5% إلى 35% **[ادعاء بائع]** ([Siemens](https://www.siemens.com/en-gb/products/exergenics-ai-chilled-water-plant-optimization/)). BrainBox حتى 25% **[ادعاء بائع]** |

**قراءة السلم:**
- **أعلى قيمة مقابل كل دولار هي القفزة من Tier 0 إلى Tier 1**: من 4% إلى 9% وسيطاً، مقابل نحو 5 أضعاف التكلفة الأساسية حسب LBNL **[استنتاجنا من الوسيطين]**.
- **من Tier 2 فما فوق، الأدلة أضعف.** لا يوجد وسيط مستقل لمرحلتي التحسين والتحكم المغلق في المصانع. الموجود اختبارات GSA في مبانٍ، وحالات مفردة، وادعاءات بائعين.
- **الرقم الشائع «5% من المراقبة و10% إلى 20% من التحكم» لم نجده بهذا الشكل في أي مصدر أولي.** لا تستخدمه في عرض بيع.
- **الوفر في كل الدرجات مشروط بالتنفيذ.** المنتج advisory، فما يحوّل التوصية إلى وفر هو action tracking وM&V، لا المحسِّن وحده.

### ما الذي يشتريه كل إنفاق إضافي في دقة المنتج نفسه

| الإنفاق الإضافي | ماذا يشتري | متى يستحق |
|---|---|---|
| عدادات فرعية على SEUs | ينتقل الوفر من «تقدير موزّع» إلى «قياس». يصبح M&V بمستوى النظام الفرعي ممكناً | عندما يطلب العميل ضمان وفر أو shared savings |
| مهندس طاقة ومرافق متفرغ | مكتبة قواعد دوائية موثقة، ومعايرة منحنيات، وبوابات GMP صحيحة | من الـ MVP. هذه هي الميزة الدفاعية |
| Solver تجاري (Gurobi) | زمن حل أقل في المسائل الصعبة، وMIP gap أصغر ضمن الحد الزمني | فقط لو فشل HiGHS في الحل خلال الحد الزمني على بيانات حقيقية |
| تأكيد المهندس للوسوم مع active learning | من 26.6% إلى 35.6% دقة آلية فقط ([PNNL](https://www.pnnl.gov/publications/automated-tagging-and-semantic-mapping-bacnet-metadata-brick-schema-building)) إلى نحو 85% بسرعة ([Plaster](https://par.nsf.gov/servlets/purl/10106908)) | دائماً، قبل أي حساب |
| ISO 27001 | لا يرفع الدقة، لكنه يفتح باب الشركات متعددة الجنسيات | عند أول عميل يطلبه، لا قبل ذلك |
| Data diode | يمنع فيزيائياً أي مسار عودة إلى شبكة BMS | عندما يرفض أمن OT الـ firewall وحده |

### القيد الحاكم: نقل البيانات والناس، لا تراخيص البرمجيات

- **ثلثا تكلفة ISO 50001 وقت موظفين داخليين.** العدادات 9% فقط، والتدقيق الخارجي 6% ([LBNL ETA](https://eta.lbl.gov/news/57582/superior-energy-performance-pro)).
- **معظم تركيبات EMIS استغرقت أقل من 6 أشهر، وبعضها سنوات بسبب مشاكل العدادات والاتصال.** 40% فقط من المشاركين كان لديهم بيانات عدادات فرعية ([LBNL](https://bies.lbl.gov/sites/default/files/Smart%20Energy%20Analytics%20Campaign%20Year%203%20Report_LBNL_11.1.19.pdf)).
- **العميل يرى التكلفة الكلية من 4 إلى 6 أضعاف سعرك** (25 ألف POC تصبح 150 ألفاً) ([Deploy95](https://deploy95.substack.com/p/pricing-beyond-the-poc)).

**الاستنتاج:** منتج يأتي معه **تدقيق فجوة العدادات، وworkflow لربط النقاط، ونماذج مرافق جاهزة** يقطع أكبر بند تكلفة عند العميل. هذا أهم من أي ميزة في الواجهة.

### دروس الشركات المشابهة

| الدرس | الدليل |
|---|---|
| **ابدأ بمرفق واحد ضيق.** Exergenics بدأت بالـ chillers فقط، ووصلت إلى أكثر من 100 موقع بعشرة أشخاص | ([Startup Daily](https://www.startupdaily.net/topic/business/melbourne-software-startup-exergenics-get-muntersed-in-cool-25-acquisition-deal/?source=newscura)) |
| **الإيراد لكل موقع صغير نسبياً.** نحو 1.5 مليون ÷ 100 موقع ≈ **15 ألف دولار أسترالي للموقع سنوياً** **[حسابنا، والمبيعات قد تشمل غير الترخيص]** | المصدر نفسه |
| **المشترون هم الشركات المصنّعة** (Trane وMunters، وSiemens كموزّع) | ([BetaKit](https://betakit.com/brainbox-ai-acquired-by-irish-hvac-giant-trane-to-cut-building-emissions-using-ai/))، ([Siemens](https://www.siemens.com/en-gb/products/exergenics-ai-chilled-water-plant-optimization/)) |
| **المنح والمسرّعات قبل VC.** منحة حكومية ثم مسرّع جامعي | ([Startup Daily](https://www.startupdaily.net/topic/business/melbourne-software-startup-exergenics-get-muntersed-in-cool-25-acquisition-deal/?source=newscura)) |
| **إثبات البيع رقم وفر لموقع مسمّى.** Sydney Airport: نحو 1.74 مليون kWh، ونحو 244 ألفاً **[ادعاء بائع]** | المصدر نفسه |
| **لا يلزم جمع عشرات الملايين لإثبات الفكرة.** Phaidra وBrainBox جمعتا عشرات الملايين وبلغتا 100 إلى 190 موظفاً، أما Exergenics فأثبتت نيشاً مربحاً بعشرة | ([GeekWire](https://www.geekwire.com/2024/phaidra-raises-12m-for-ai-software-that-helps-data-centers-boost-energy-efficiency/)) |
| **مسار «استشارة أولاً ثم منتج» لم نجد له دليلاً** عند هذه الشركات. أصولها تدريب صيفي أو بحث جامعي. لكنه يبقى مساراً معقولاً لك: تدقيقات طاقة مدفوعة تموّل التطوير **[تقديري]** | — |

---

## القرار (Decide): توصية واحدة

**القرار:** ابنِ **محرك Python واحداً حتمياً، offline-first**، بهدفين:
1. **حزمة ملفات** للـ demo والـ replay (Tier 0).
2. **Docker on-prem** بقراءة فقط للمراحل الحية (Tier 1 وTier 2).

**بِعه بهذا الترتيب:** pilot مدفوع على مرفق واحد (chillers أو الهواء المضغوط)، ثم ترخيص سنوي لكل موقع، ثم shared savings اختيارياً بعد إثبات M&V. **لا تبنِ سحابة، ولا مسار كتابة، ولا تشترِ هاردوير قبل عميل مدفوع.**

**لماذا هذا وليس غيره:**
- يطابق ما يفعله الكبار (Siemens وKBC) في on-prem.
- يبقى non-GxP بالتصميم ما دام لا يكتب.
- يعمل على لابتوب لا يفتح روابط claude.ai.
- كلفته عليك في البداية صفر.
- يتبع المسار الوحيد المثبت لمؤسس واحد صغير، وهو مسار Exergenics.

### التسعير المقترح للبيع **[تقديري، مبني على المراجع أعلاه]**

| المرحلة التجارية | الشكل | السعر الاسترشادي | المرجع الذي بُني عليه |
|---|---|---|---|
| **Diagnostic/Replay** على 12 شهراً من الملفات | مبلغ ثابت، من 6 إلى 10 أسابيع، والمخرج loss bridge بالجنيه وبالـ tCO2e | **10 إلى 25 ألف دولار** (0.54 إلى 1.36 مليون جنيه) | POC بـ 25 ألف دولار ([Deploy95](https://deploy95.substack.com/p/pricing-beyond-the-poc))، ورسوم FDD الأولية 12,500 دولار/مبنى ([LBNL](https://bies.lbl.gov/sites/default/files/Smart%20Energy%20Analytics%20Campaign%20Year%203%20Report_LBNL_11.1.19.pdf)) |
| **Pilot حي** (Tier 1) على مرفق أو اثنين | من 8 إلى 12 أسبوعاً بـ baseline على نمط IPMVP. الهاردوير على العميل | ضمن النطاق نفسه، أو يُخصم من ترخيص السنة الأولى | Deploy95: النتائج حول اليوم 45 |
| **ترخيص سنوي لكل موقع** | حسب عدد أصول المرافق أو العدادات، مع رسوم onboarding | **12 إلى 36 ألف دولار/سنة** (0.65 إلى 1.95 مليون جنيه) | Exergenics نحو 15 ألف دولار أسترالي للموقع، وLBNL FDD نحو 3.5 ألف دولار للمبنى، وMicrosoft نحو 48 ألف دولار/tenant/سنة، وMakkook ترخيص لكل engine |
| **Shared savings** | نسبة من الوفر المقاس | **لا توجد نسب قياسية منشورة** | ([IEA](https://www.iea.org/reports/energy-service-companies-escos-2/esco-contracts)). يحتاج رأس مال وانضباط M&V، فهو لمرحلة لاحقة أو مع ESCO محلي |

**رافعة البيع في مصر:** خط **EBRD GEFF Egypt بقيمة 140 مليون يورو** يموّل استثمارات كفاءة الطاقة للشركات الخاصة عبر البنوك، مع منحة عند إتمام المشروع ([EBRD GEFF](https://ebrdgeff.com/egypt/the-programme/the-facility/)). محركك يحدد الإجراءات ويقيس وفرها، فيصبح أداة العميل للحصول على التمويل. أهلية البرمجيات نفسها للتمويل **غير مذكورة**.

---

## الفعل (Act): ماذا تصرف، ومن يبني ماذا، ومتى

### ميزانية المؤسس على أربع مراحل

| المرحلة | المدة | الفريق | التكلفة النقدية | المخرج | بوابة الانتقال |
|---|---|---|---|---|---|
| **0: وقتك + Claude + لابتوبك** | 2 إلى 3 أشهر | أنت + Claude | **تقريباً $0**: لابتوب شخصي، وPython، وHiGHS، وGitHub. لا هاردوير | Demo Tier 0: قوالب Excel للإدخال، ومحرك replay، وHTML مستقل بمثال عمل مدمج، على بيانات **مجهّلة أو اصطناعية** | الحسم القانوني، وdemo يعمل على حالة حقيقية بإذن |
| **1: MVP** | 6 إلى 9 أشهر | أنت (المجال والطاقة) + مهندس OR وPython + مطوّر full-stack + مهندس بيانات وتكامل + QA جزئي | رواتب سنوية **[تقديري]**: OR senior نحو 1.18 مليون جنيه (وسيط senior في القاهرة) ([levels.fyi](https://www.levels.fyi/t/software-engineer/levels/senior/locations/cairo-egy))، واثنان بنحو 519 ألفاً (كل المستويات في القاهرة)، وQA بنصف وقت نحو 260 ألفاً = **نحو 2.48 مليون جنيه/سنة**. لتسعة أشهر نحو **1.86 مليون جنيه (~34 ألف دولار)**، مع أدوات وتوقيع كود بنحو 2 إلى 3 آلاف دولار. **الإجمالي نحو 35 إلى 45 ألف دولار** | المحركات 1 و3 من التقرير الرئيسي، وTier 0 كامل، وموصِّلات قراءة مختبرة على simulators | معايير go/no-go في التقرير الرئيسي |
| **بديل MVP أخف** | — | أنت + Claude + مهندس OR بدوام جزئي أو freelance | **نحو 0.5 إلى 0.9 مليون جنيه/سنة [تقديري، أسعار الـ freelance غير مُتحققة]** | النطاق نفسه، أبطأ | — |
| **2: Pilot مدفوع** | 3 إلى 6 أشهر | + مهندس تنفيذ وطاقة بدوام جزئي | هاردوير Tier 1 على العميل (~2,630 دولار). عليك: الفريق، والتنقل، وردود استبيانات الأمن والـ supplier qualification | Tier 1 حي على مرفق واحد، وM&V بـ 3 أشهر | وفر مقاس يقارب المتوقع، وعميل ثانٍ |
| **3: v1 شركة** | 12 إلى 18 شهراً | من 8 إلى 12 شخصاً: + مهندس OR ثانٍ، وDevOps وأمن، وcustomer success، وsales/BD | رواتب: 8 إلى 12 بمتوسط نحو 0.8 مليون جنيه = **6.4 إلى 9.6 مليون جنيه/سنة (118 إلى 177 ألف دولار) [تقديري]**. ISO 27001 في السنة الأولى **23 إلى 49 ألف يورو (1.34 إلى 2.85 مليون جنيه)**، ومراقبة سنوية 4 إلى 7 آلاف يورو ([Kertos](https://www.kertos.io/en/compliance-hub/iso-27001-cost)). **الإجمالي نحو 160 إلى 250 ألف دولار/سنة (8.7 إلى 13.5 مليون جنيه) [تقديري]** | منتج قابل للتكرار، وTier 2، ومحرك استراتيجي | ARR يغطي الحرق |

**تحفظات على الرواتب:**
- levels.fyi منحاز نحو الشركات متعددة الجنسيات. وسيط الـ senior في القاهرة 1.18 مليون جنيه (الـ 25th percentile نحو 832 ألفاً، محدَّث 19 ديسمبر 2026) ([levels.fyi](https://www.levels.fyi/t/software-engineer/levels/senior/locations/cairo-egy)).
- وسيط المبتدئ في مصر نحو 309 آلاف جنيه، لكنه **بيانات يوليو 2024 قديمة** ([levels.fyi](https://www.levels.fyi/t/software-engineer/levels/entry-level/locations/egypt)).
- **لا توجد أرقام موثقة لرواتب مهندسي OR أو مهندسي الطاقة في مصر تحديداً.**

**التمويل في مصر:**

| المصدر | ماذا يعطي | الشرط الحاسم لك |
|---|---|---|
| **ITIDA Start IT** (الدورة 47) | **480 ألف جنيه** نقداً وعيناً (~8,900 دولار) + **10 آلاف دولار AWS credits** + 12 شهر احتضان في TIEC ([Zawya](https://www.zawya.com/en/press-release/companies-news/itida-launches-47th-round-of-start-it-incubation-program-with-new-incentives-to-boost-startup-readiness-oxbcjsmh)) | **نموذج أولي يعمل، ومؤسسون متفرغون** |
| **Flat6Labs Cairo** | حتى **1.5 مليون جنيه** seed (~27,700 دولار)، وfollow-on حتى 3 ملايين، و4 أشهر ([Flat6Labs](https://www.flat6labs.com/?p=2890)) | **فريق متفرغ بالكامل ومقيم في القاهرة**. 8 إلى 10 فرق لكل دورة |
| **Pre-seed من VC** | من يونيو إلى نوفمبر 2025: 524 مليون دولار في 71 صفقة، منها **23 شركة جمعت بين 100 و500 ألف دولار** ([TechCabal](https://techcabal.com/2025/12/19/how-egypts-startup-ecosystem-fared-in-2025/)) | يطابق حجم المرحلة 3 أعلاه |
| **EBRD GEFF** | **ليس تمويلاً لك، بل لعملائك** (140 مليون يورو) ([EBRD](https://ebrdgeff.com/egypt/the-programme/the-facility/)) | رافعة مبيعات |

**تنبيه حاسم:** Start IT وFlat6Labs **يشترطان التفرغ الكامل**. وأنت موظف. إما شريك مؤسس يتفرغ، أو تترك الوظيفة قبل التقديم، أو تبقى في المرحلتين 0 و1 بالتمويل الذاتي ([Zawya](https://www.zawya.com/en/press-release/companies-news/itida-launches-47th-round-of-start-it-incubation-program-with-new-incentives-to-boost-startup-readiness-oxbcjsmh)).

### ماذا يبني Claude وماذا تقدّم أنت

| المجال | Claude يبني أو يقدّم | أنت تقدّم | لماذا لا يمكن تبديل الأدوار |
|---|---|---|---|
| **استخراج البيانات** | قوالب Excel للإدخال بأعمدة ووحدات محددة، وسكربتات استيراد CSV من BMS/EMS، وVEE، وتقرير «العدادات الناقصة» | التصدير الفعلي من BMS/EMS وOracle وOEE، والفواتير، وملفات SEU، والـ nameplates | Claude لا يصل إلى أنظمة الموقع، ولا يجب أن يصل |
| **المحرك** | كود Pyomo/HiGHS للـ MILP، وbaseline وفق ISO 50006، وM&V، وقواعد المرافق مع مصادرها، والـ replay وloss bridge | منحنيات المعدات الحقيقية، وقائمة الحالات المُصدَّقة للـ HVAC، والتعريفة الفعلية للموقع | الأرقام «المثلى» صحيحة فقط بقدر صحة القيود التي تعطيها |
| **التحقق الهندسي** | اختبارات regression، ومقارنة النموذج بالفعلي (CV(RMSE))، وتفسير القيود الفعّالة | **الحكم الهندسي:** هل التوصية ممكنة؟ هل تخالف GMP؟ هل المعايرة منطقية؟ | Claude لا يتحمل مسؤولية قرار تشغيلي في موقع GMP |
| **الموصِّلات** | كود قراءة فقط (BACnet وModbus وOPC UA) مختبر على simulators، بلا مسار كتابة في الكود | الوصول للموقع، وموافقة IT/OT، وقواعد الـ firewall | الموافقة قرار الموقع |
| **التغليف والنشر** | HTML مستقل بمثال عمل مدمج يعمل offline، وحزمة Docker، وتوثيق التثبيت | جهاز للاختبار، وحساب GitHub، وشهادة توقيع الكود (المفتاح على token يبقى معك) | المفاتيح والهوية القانونية لك |
| **GxP والجودة** | مسودات: impact assessment، وURS وFS، وتصنيف GAMP 5 مقترح | **موافقة QA كتابياً** على تصنيف non-GxP | القرار لمالك النظام، لا للمورّد ([GAMP 5](https://www.vaisala.com/en/blog/2024-08/selecting-right-gampr-5-software-category-your-environmental-monitoring-system)) |
| **التجاري** | نموذج تسعير قابل للتعديل، وعرض pilot، وملف pitch، وتحليل منافسين | العلاقات مع العملاء، والتفاوض، والتوقيع | — |
| **القانوني** | قائمة أسئلة لمحامٍ، ومعلومات عامة | **مراجعة عقد العمل مع محامٍ مصري، وإذن مكتوب** | Claude لا يقدّم استشارة قانونية |

**حدود Claude بصراحة:** لا يعمل باستمرار في الموقع، ولا يعاير نموذجاً دون بيانات حقيقية، ولا يضمن رقم وفر قبل الـ replay. كل رقم يخرجه المحرك يجب أن يمر على مهندس.

### تحذير الملكية الفكرية والتوظيف (معلومات عامة، ليست استشارة قانونية)

| النص | ما يقوله | الأثر عليك |
|---|---|---|
| **القانون 82/2002، المادة 7** | لصاحب العمل «جميع الحقوق المترتبة على الاختراعات» التي تقع في نطاق عقد العمل، مع ذكر اسم المخترع ومكافأته «في جميع الأحوال». الاختراعات خارج النطاق: لصاحب العمل حق استغلالها أو شرائها بتعويض عادل خلال **3 أشهر** من إخطاره بالبراءة ([WIPO Lex](https://www.wipo.int/wipolex/en/text/190001)) | أداة تحسين طاقة ومرافق يبنيها مهندس صيانة وأتمتة في مصنع أدوية **قريبة جداً من نطاق وظيفته** |
| **المادة 8** | الطلب المقدّم خلال **سنة** من انتهاء الخدمة يُعامل كأنه قُدّم أثناءها. وتمتد إلى **3 سنوات** إن أسّس العامل منشأة منافسة أو التحق بها ([WIPO Lex](https://www.wipo.int/wipolex/en/text/190001)) | ترك الوظيفة لا يُسقط الحق فوراً |
| **بنود التنازل المعتادة في العقود** | تشمل ما يُنجز في وقت العمل، أو بموارد الشركة (أجهزة، شبكات، حسابات سحابية، أسرار تجارية)، أو ما يتعلق بنشاطها ([Promise Legal](https://blog.promise.legal/invention-assignment-clauses-what-they-actually-claim-and-what-they-dont/)) | لا تستخدم لابتوب الشركة ولا بياناتها في المنتج التجاري |

**المسارات الآمنة:**
1. **إذن مكتوب** من جهة العمل، أو مسار intrapreneurship داخلي (مثل Digital Lighthouse) يحدد ملكية الكود.
2. **البناء على أجهزتك وحساباتك الشخصية، وفي وقتك، وعلى بيانات عامة أو اصطناعية.**
3. **أي استخدام لبيانات BMS/EMS الحقيقية لمصنعك** يكون باتفاق مكتوب فقط.

القانون 82/2002 يغطي البراءات. حقوق المؤلف على البرمجيات وبنود عدم المنافسة والسرية في عقدك تحتاج مراجعة محامٍ مصري، ولم نبحثها.

### الخطوات التالية بالترتيب

1. **هذا الأسبوع:** اقرأ عقد عملك مع محامٍ، وحدد المسار: داخلي بإذن، أو مستقل ببيانات مجهّلة.
2. **الأسبوعان التاليان:** يبني Claude قالب Excel للإدخال (الفواتير، وtrends الـ chillers والـ compressors، والـ nameplates، والتعريفة)، وdemo HTML مستقلاً بمثال عمل على بيانات اصطناعية، يعمل على أي لابتوب دون إنترنت.
3. **بعد الإذن:** replay على 12 شهراً لمرفق واحد. المقياس: هل يطابق النموذج الكهرباء الفعلية بخطأ CV(RMSE) ≤15%؟ وهل تظهر فجوة قابلة للتحقيق دون مخالفة أي قيد GMP؟
4. **إذا نجح:** اعرضه داخلياً كإثبات، ثم قرّر التفرغ أو الشريك المؤسس قبل التقديم لـ Start IT أو Flat6Labs.
5. **لا تشترِ أي هاردوير** قبل pilot مدفوع عند عميل.

---

## الخلاصة

السؤال «website أم cloud أم app؟» هو السؤال الخطأ في هذا السوق. الكبار يبيعون **نفس المحرك على عدة أهداف نشر**، ويحسم العميل المنظَّم الاختيار لصالح on-prem بقراءة فقط. السؤال الصحيح: **أين تكمن التكلفة الحقيقية؟** والجواب من بيانات LBNL واضح: ثلثا تكلفة برامج الطاقة وقت بشري، والعدادات 9% فقط، والتأخير سببه نقل البيانات لا البرمجيات. إذن ميزتك التنافسية كمهندس صيانة ومرافق ليست الـ solver، فهو مجاني (HiGHS). ميزتك هي **تقليل الوقت البشري عند العميل**: قوالب جاهزة، وتدقيق فجوة العدادات، وقواعد دوائية بمصادرها، وبوابات GMP.

الاستنتاج الثاني يخص سلم الاستثمار: **الوفر المثبت مستقلاً يتوقف عند نحو 9%**، وكل ما فوقه ادعاءات بائعين أو حالات مفردة بهاردوير. هذا يعني أن عرض البيع الصادق والقوي هو «replay يقيس خسارتك بالجنيه من ملفاتك الحالية دون لمس أي نظام مُصدَّق»، لا «AI يوفر 30%». ومسار Exergenics يُظهر أن هذا يكفي لبناء شركة تُباع بنحو 17 ضعف مبيعاتها بعشرة أشخاص. لكن القيد الذي يسبق كل ذلك ليس تقنياً ولا مالياً: إنه الإذن المكتوب من جهة عملك، وقرار التفرغ الذي تشترطه برامج التمويل المصرية.
