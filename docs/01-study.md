# مكوك للمرافق: محرك قرارات الطاقة والمياه والكربون في المصانع

**الخلاصة أولاً (BLUF):** مكوك شركة حقيقية، اسمها **Makkook AI**، ومنصتها **DIOS**. وهي ليست Generative AI، بل منصة Operations Research حتمية. تحوّل الشركة إلى نموذج رياضي واحد بخمس خطوات: entities، ثم constraints، ثم solve بـ MILP/CP-SAT، ثم scenarios، ثم write-back. التنفيذ يتم في أربعة محركات: Scenario، وMulti-Horizon Planning، وChangeover-Aware Sequencing، وExecution-Aware Replanning ([Glass case](https://makkook.ai/cases/multi-horizon-production-planning-for-high-complexity-glass-manufacturing)).

مكوك تطبّق هذا النموذج على الإنتاج وسلاسل الإمداد. أما الطاقة والكربون فيظهران عندها كبندين في كتيّب المنتج فقط ([Manufacturing suite](https://makkook.ai/suites/manufacturing)): لا دراسة حالة، ولا BMS/EMS، ولا فيزياء مرافق. ماكنزي تكمّل الصورة من الجهة الأخرى. في المصنع تقيس الخسارة مقابل **الحد النظري** (loss bridge)، وعلى مستوى الشركة ترتّب الروافع بمنحنى **MACC** ([McKinsey 2021](https://www.mckinsey.com/capabilities/operations/our-insights/industrial-resource-productivity-and-the-road-to-sustainability)). وهي لا تبيع محسِّناً تشغيلياً للمرافق.

السوق منقسم إلى أربع جزر:
- محسِّنات فيزيائية للمصافي (Visual MESA، Aspen).
- أجنحة مراقبة وامتثال (Siemens، Schneider).
- دفاتر كربون سحابية.
- أدوات ML للمباني التجارية.

لم نجد في أيٍّ منها محرك قرار حتمياً يعمل offline لمرافق مصنع منظَّم ويحترم قيود GMP.

**التوصية الواحدة:** ابنِ **«مكوك للمرافق»**، أي محرك Decision Intelligence بنفس نمط المحركات الأربعة، لكن الكيانات فيه هي الـ chillers والـ boilers والـ compressors والـ AHUs والـ RO والـ gensets والـ PV والتعريفة ومعامل الكربون. له طبقتان:

| الطبقة | ما تحلّه | الأداة | المخرجات |
|---|---|---|---|
| تشغيلية | قرارات اليوم التالي واللحظة | MILP بأفق متدحرج (rolling horizon) | تشغيل وإيقاف المعدات وsetpoints، وsetback للـ HVAC داخل الحالات المُصدَّقة، وإزاحة الأحمال الثقيلة عن الذروة، وdispatch للديزل والـ PV، وإعادة استخدام المياه |
| استراتيجية | ماذا نستثمر ومتى | MACC مع MILP لاختيار المحفظة | مسار Net-Zero |

يغذّي الطبقتين معاً baseline وفق ISO 50006، ومنحنيات معدات معايرة، ومكتبة قواعد دوائية لكل قاعدة فيها مصدر وبوابة GMP. نقطة الدخول الأذكى هي **replay** على 12 شهراً من البيانات التاريخية. الفرق بين التكلفة الفعلية والتكلفة المثلى هو loss bridge تشغيلي بالجنيه وبالـ tCO2e، أي أنه يدمج فكرة ماكنزي في محرك مكوك.

أكبر المخاطر:
- دقة الوسم الآلي للنقاط ضعيفة، بين **28% و36%** فقط ([PNNL](https://www.pnnl.gov/publications/automated-tagging-and-semantic-mapping-bacnet-metadata-brick-schema-building)).
- الكتابة إلى BMS في بيئة GMP تحوّل النظام إلى GxP.
- معامل شبكة مصر المجاني المتاح يعود إلى **2019**.
- تعريفة الكهرباء تغيّرت ثلاث مرات في 2026.
- بند الملكية الفكرية في عقد العمل.

---

## الملاحظة (Observe): الحقائق كما هي

### مكوك تبيع MILP/CP-SAT للتخطيط، والطاقة عندها سطر في كتيّب

**الهوية والصفقة**

مكاتب Makkook AI في القاهرة (زهراء المعادي) والمنامة ([makkook.ai/about-us](https://makkook.ai/about-us)). الفريق المؤسس:

| الشخص | الدور |
|---|---|
| م. محمود حجاب | الشريك المؤسس والرئيس التنفيذي |
| د. أيمن الكيلاني | Chief AI Officer (جامعة القاهرة) |
| أ.د. علي خاطر | Chief Optimization Officer (جامعة القاهرة) |

في شارك تانك مصر طلبت الشركة 35 مليون جنيه مقابل 5%، أي تقييم 700 مليون ([اليوم السابع، 18 نوفمبر 2026](https://www.youm7.com/story/2026/11/18/%D8%B4%D8%B1%D9%83%D8%A9-%C2%AB%D9%85%D9%83%D9%88%D9%83%C2%BB-%D8%AA%D8%B4%D8%B9%D9%84-%D9%85%D9%86%D8%A7%D8%B8%D8%B1%D8%A9-%D8%B3%D8%A7%D8%AE%D9%86%D8%A9-%D9%81%D9%8A-%C2%AB%D8%B4%D8%A7%D8%B1%D9%83-%D8%AA%D8%A7%D9%86%D9%83%C2%BB-%D8%AD%D9%88%D9%84-%D8%A7%D9%84%D8%B0%D9%83%D8%A7%D8%A1/7624110)). الصفقة النهائية: **35 مليوناً من أحمد طارق خليل وأيمن عباس مقابل 7% من الأسهم و13% advisory shares**. تنخفض الـ advisory shares إلى 8% عند تقييم 20 مليون دولار ([Scoop Empire](https://scoopempire.com/makkook-ai-lands-egp-35-million-investment-from-two-shark-tank-egypt-investors/)).

حسابنا للتقييم الضمني:
- على الأسهم وحدها (7%): نحو 500 مليون جنيه post-money.
- على الحصة الكاملة (20%): نحو 175 مليون جنيه فعلياً.

اسم «نايوس» الذي ورد في الصحافة هو على الأرجح نطق خاطئ لـ DIOS. هذا استنتاج غير مؤكد.

**جوهر الجدل على الهواء**

قال أحد المستثمرين إن الـ GenAI ينتج رسومات هندسية وقوائم قطع، وإن Copilot وClaude سيلحقان قريباً. ردّ المؤسس بأن نماذج اللغة احتمالية، وأن القرار التشغيلي يحتاج مخرجات حتمية تقدّمها بحوث العمليات بوصفها «الحل الأمثل» ([الدولة نيوز](https://www.aldawlanews.com/1390751)).

**الطريقة بعد إعادة الهندسة العكسية**

| الخطوة | ما تفعله DIOS | الدليل |
|---|---|---|
| 1. تصنيف القطاع | make-to-order أو make-to-stock، ثم مصادر البيانات، ثم العلاقات الرياضية، ثم التشغيل وقياس ROI | ([الدولة نيوز](https://www.aldawlanews.com/1390751)) |
| 2. Encode the enterprise | كتل جاهزة: items، resources، workers، locations، time، demand، cost. تُبنى منها «live structured model» | ([makkook.ai/dios](https://makkook.ai/dios)) |
| 3. Define decisions | «decision libraries» قابلة للتهيئة، ومنطق صناعي مُرمَّز مسبقاً | ([dios](https://makkook.ai/dios)) |
| 4. Solve | «Constraint optimization (MILP/CP-SAT), multi-horizon planning, execution-aware replanning». أربعة محركات: Demand & Capacity Scenario، وMulti-Horizon Planning، وChangeover-Aware Sequencing، وExecution-Aware Replanning | ([Glass case](https://makkook.ai/cases/multi-horizon-production-planning-for-high-complexity-glass-manufacturing)) |
| 5. Explain | Gantt، وconstraint explanations، وexception alerts، وplan versioning، وscenario comparison، وfrozen windows، وaudit logs | (المصدر نفسه) |
| 6. Execute & re-optimize | تنفيذ مباشر في ERP/MES/WMS/SCADA، ومراقبة، ثم إعادة تحسين | ([dios](https://makkook.ai/dios)) |
| النشر والتسعير | API أو standalone أو integrated، وon-prem، و«Live in 3 months». ترخيص سنوي لكل engine مع رسوم تنفيذ لمرة واحدة. لا أسعار منشورة | ([dios](https://makkook.ai/dios)) |

**نقاط الضعف الظاهرة في الأدلة**

- النتيجة الكمية الوحيدة المنشورة من تجربة تجزئة لمدة 4 أشهر، بادعاء أثر قدره 7.7 مليون دولار، والأرقام مُبلَّغ عنها من العميل دون تدقيق مستقل ([Hypermarket case](https://makkook.ai/cases/inventory-optimization-for-high-scale-hypermarket-retail)).
- حالة التصنيع (مصنع زجاج) بلا أرقام.
- عدّادات الصفحة الرئيسية تعرض «0+» ([makkook.ai](https://makkook.ai/)).
- وحدة Energy Optimization تقتصر على «جدولة العمليات كثيفة الطاقة حول تعريفة time-of-use».
- وحدة Sustainability تقتصر على «carbon targets and scope tracking» ([Manufacturing suite](https://makkook.ai/suites/manufacturing)).

استنتاجنا: CP-SAT اسم solver مفتوح المصدر من Google OR-Tools. الـ solver إذن سلعة متاحة للجميع، والقيمة الحقيقية في **قوالب الكيانات والقيود القطاعية** وفي الموصِّلات. هذا بالضبط ما يجب بناؤه لقطاع المرافق.

### ماكنزي تقيس الخسارة مقابل الحد النظري، ثم ترتّب الروافع بمنحنى MACC

**الطبقة الأولى: Resource-Productive Operations (RPO) داخل المصنع**

منهجية استشارية تقوم على خمسة مبادئ: Think lean، وThink limits، وThink profit per hour، وThink holistic، وThink circular ([McKinsey 2021](https://www.mckinsey.com/capabilities/operations/our-insights/industrial-resource-productivity-and-the-road-to-sustainability)).
- **الحد النظري**: مستوى كفاءة الموارد في ظروف مثالية. الفجوة بينه وبين الاستهلاك الفعلي «خسارة» تُرسم كـ loss bridge وSankey، تجنباً لـ «benchmarking trap» ([McKinsey 2015](https://mckinsey.com/capabilities/operations/our-insights/more-from-less-making-resources-more-productive)).
- **النتائج المنشورة**: من 10 إلى 30 مبادرة لكل موقع، وخفض الطاقة بين 7% و13% في الكيماويات. الإجراءات الميدانية تقطع نحو ثلث الطريق إلى net zero: 10% منها بلا تكلفة، والباقي باسترداد أقل من سنتين.
- **مثال أفران الزجاج**: فجوة بين 20% و40% عن الحد النظري، ومسبّبات الخسارة مصنّفة إلى load وoperation وcondition وdesign.

**إعادة بناء الـ loss bridge هندسياً**

ماكنزي لا تنشر المعادلات، وهذه ترجمتنا الهندسية:

| المستوى | التعريف | مثال في مرافق OSD |
|---|---|---|
| Theoretical | الحد الفيزيائي الأدنى | ACH = حد الـ grade مع setback. هواء مضغوط بأدنى ضغط لازم. Carnot lift |
| Technical (BAT) | أفضل تقنية متاحة | Plant ≤0.6 kW/TR، وBoiler مع economiser وO2 trim |
| **Optimal operation** | **ناتج المحسِّن على المعدات الحالية** | **مخرج محركنا التشغيلي** (إضافتنا) |
| Operational best | أفضل أداء أثبته الموقع نفسه | من الـ residuals |
| Actual | الاستهلاك الفعلي | من العدادات |

**الطبقة الثانية: Catalyst Zero على مستوى الشركة (2022)**

يعمل بأربع خطوات: Baseline ثم Value ثم Plan ثم Act. يستخدم «semantic language model» لربط الأنشطة بالـ emission factors، ومكتبة تضم «أكثر من 1,250 business case في أكثر من 750 value chain»، ويولّد MACC آلياً ([Catalyst Zero](https://www.mckinsey.com/capabilities/sustainability/how-we-help-clients/catalyst-zero/automating-macc-generation)).

**معادلة MACC ونقدها**

- **تكلفة الخفض** = (التكلفة الكاملة للبديل − التكلفة الكاملة للحل المرجعي) ÷ فرق الانبعاثات.
- خصم مجتمعي **4%** حقيقي، دون ضرائب أو دعم.
- الترتيب من الأرخص إلى الأغلى، والتنفيذ بهذا الترتيب «highly optimistic» باعتراف ماكنزي نفسها ([Pathways v2, 2009](https://mckinsey.com/~/media/mckinsey/dotcom/client_service/sustainability/cost%20curve%20pdfs/pathways_lowcarbon_economy_version2.ashx)).
- **نقد Kesicki وEkins (2012)**: تجاهل التداخلات بين الروافع، وعدم اتساق الـ baseline، والعدّ المزدوج، وإهمال التكاليف غير المالية وعدم اليقين ([Climate Policy](https://ideas.repec.org/a/taf/tcpoxx/v12y2012i2p219-236.html)).
- **إصلاح Glenk et al. (2025)**: تقييم التوليفات معاً، والإبقاء على غير المهيمَن عليها، واشتقاق MAC من حزم كفؤة متتالية. في حالة الأسمنت كانت هناك 18 توليفة كفؤة، 9 فقط منها مثلى عبر كل مستويات سعر الكربون ([Glenk 2025](https://www.uni-mannheim.de/media/Einrichtungen/mises/Dokumente/Glenk_et_al.__2025__Constructing_Carbon_Abatement_Cost_Curves.pdf)).

| عيب MACC الكلاسيكي | الإصلاح في محركنا |
|---|---|
| الروافع تُعامل كمستقلة | يُقاس وفر كل إجراء **بإعادة تشغيل المحسِّن التشغيلي** على أيام نموذجية بوجود الإجراء وبدونه، فتدخل التداخلات تلقائياً |
| خصم مجتمعي 4% | WACC للشركة، مع الضرائب والتعريفة |
| لا قيود ميزانية أو validation | MILP بقيود capex سنوية، ومهلة change control، وروافع متنافية |
| معامل شبكة ثابت | معاملات بإصدارات وسيناريوهات |
| غياب عدم اليقين | low/typ/high، وPareto بطريقة ε-constraint |

### السوق منقسم إلى أربع جزر، ولا أحد يغطي مرافق الأدوية حتمياً

| المنتج | الفئة | المنهج | النشر | ملاءمته لمرافق الأدوية |
|---|---|---|---|---|
| **Makkook DIOS** | OR للتخطيط | MILP/CP-SAT | On-prem/API | ضعيفة: الطاقة عنده TOU فقط ([dios](https://makkook.ai/dios)) |
| **McKinsey Catalyst Zero** | كربون مؤسسي وMACC | EF مع ML mapping | سحابي | لا يعمل على مستوى المعدات |
| **BCG CO2 AI** | كربون Scope 1-3 | EF | مستقل منذ 2023 ([BCG](https://www.bcg.com/press/13september2023-co2-ai-now-standalone-software-company)) | ضعيفة |
| **KBC/Yokogawa Visual MESA** | محسِّن مرافق | First-principles twin مع mixed-integer | On-prem/Docker/سحابي | للمصافي. وحدة GEM معتمدة لـ ISO 14068، ويدّعي وفراً من 2% إلى 15% ([KBC](https://www.kbc.global/resources/downloads/visual-mesa-energy-management-system-data-sheet.pdf)) |
| **Aspen Utilities Planner** | محسِّن مرافق | مكتبة نماذج معدات وOnline Optimizer يراعي العقود | On-prem | بترول وكيماويات ([AspenTech](https://www.aspentech.com/ja/products/pages/aspen-utilities-planner)) |
| **Siemens SIMATIC Energy Manager** | مراقبة وISO 50001 | KPIs وISO 50006 وPCF | On-prem/Edge/سحابي | مراقبة فقط بلا محسِّن ([Siemens](https://www.siemens.com/en-us/products/simatic-energy-management/energy-manager/)) |
| **Siemens Exergenics** | Chiller plant | «no black box»، ويدّعي وفراً من 5% إلى 35% | فوق BMS | نظام فرعي واحد ([Siemens](https://www.siemens.com/en-us/products/exergenics-ai-chilled-water-plant-optimization/)) |
| **Schneider Resource Advisor+** | كربون مؤسسي (Verdantix Leader 2026) | AI data quality | سحابي | تقارير فقط، لكن لها قناة Energize ([Schneider](https://blog.se.com/sustainability/2026/03/19/se-advisory-services-resource-advisor-named-a-leader-in-verdantix-2026-green-quadrant-for-enterprise-carbon-management-software/)) |
| **Honeywell Forge Sustainability+** | كربون صناعي | غير منشور | سحابي | نفط وغاز ([Honeywell](https://www.honeywell.com/us/en/press/2023/08/honeywell-expands-capability-to-enable-industrial-customers-to-measure-and-manage-indirect-greenhouse-gas-emissions)) |
| **Atlas Copco Optimizer 4.0** | Compressed air | Sequencing حتى 60 آلة | محلي | نظام فرعي، ومتوفر في مصر ([Leaflet](https://atlascopco.com/content/dam/atlas-copco/local-countries/egypt/documents/Optimizer%204.0%20Leaflet.pdf)) |
| **Watershed / Persefoni / Greenly** | دفاتر كربون | EF | سحابي | Watershed من منتصف خانة عشرات الآلاف إلى أكثر من 100 ألف دولار سنوياً ([ESG News](https://esgnews.com/persefoni-vs-watershed/)) |
| **Microsoft Sustainability Manager** | دفتر كربون | EF | سحابي | من 4,000 دولار شهرياً لكل tenant ([TrustRadius](https://www.trustradius.com/products/microsoft-cloud-for-sustainability)) |
| **BrainBox AI (Trane)** | تحكم HVAC ذاتي | Deep learning | سحابي | مبانٍ تجارية، ويتعارض مع validated state ([Trane](https://investors.tranetechnologies.com/news-and-events/news-releases/news-release-details/2025/Trane-Technologies-Completes-Acquisition-of-BrainBox-AI/default.aspx)) |
| **SkySpark / Clockworks** | FDD للمباني | قواعد يكتبها المستخدم | متنوع | لا يوجد rule pack دوائي ([Oxmaint](https://oxmaint.com/industries/facility-management/building-analytics-platform-6-vendors)) |

**ما يحدد التموضع:**

1. **السوق يتجمّع.** Trane استحوذت على BrainBox AI، وSiemens تبيع Exergenics. التحليلات العامة لن تكون ميزة دفاعية.
2. **الطلب الدوائي موجود.** برنامج **Energize** له 20 راعياً من كبرى شركات الدواء، ويضغط على **أكثر من 500 مورّد** ([Schneider](https://perspectives.se.com/latest/energize-announces-program-milestones)).
3. **أكبر روافع الأدوية موثّقة لكنها غير مُنتَجة كبرنامج.** خفض ACH في Roche/Genentech أعطى **14% من طاقة الموقع، وأكثر من 678 ألف دولار سنوياً**، بعمل validation يدوي كامل ([ISPE 2023](https://ispe.org/pharmaceutical-engineering/july-august-2023/air-change-rate-reduction-during-operation-success)).
4. **المحسِّنات الحتمية الكاملة موجودة لكن للمصافي.** Visual MESA وAspen يحلّان MILP للمرافق، ولا يعرفان ACH ولا ΔP cascade ولا PW.

لم نبحث في ABB وRockwell وEmerson وAVEVA وJCI OpenBlue وOptimum Energy.

### المعايير تفرض أرقاماً مزدوجة ومؤرّخة ويمكن تتبّعها

| الإطار | الحالة في ديسمبر 2026 | ما يجب أن يُخرجه المحرك | تحفّظ |
|---|---|---|---|
| **SBTi CNZS V2.0** | صدر في 11 يونيو 2026، وينفذ من **31 يناير 2027**. يمكن استخدام V1.3.1 حتى 31 يناير 2028 | أهداف **منفصلة** لـ Scope 1 وScope 2، وطموح Scope 2 على أساس **location-based**، ومسار خطي إلى «residual levels» بحلول 2050. hourly matching: 50% حتى 2030، و75% حتى 2035، و90% بعدها ([Criteria](https://files.sciencebasedtargets.org/production/files/Corporate-Net-Zero-Standard-V2-Criteria.pdf)) | Servier على الأرجح من Category A. نسبتا «90%» و«4.2%/سنة» لم نتحقق منهما في V2 |
| **GHG Protocol** | معيار 2004 وإرشادات Scope 2 لعام 2015 ساريان. مراجعة Scope 2 لم تُحسم بعد: استشارة في Q2 2027، ومعيار مشترك مع ISO في Q4 2028 ([GHGP](https://ghgprotocol.org/sites/default/files/2026-10/S2-Market-Based-Method-Update-20261006.pdf)) | تقرير مزدوج (location وmarket)، وتخزين البيانات بدقة ≤1 ساعة | الطرق والمعاملات بإصدارات |
| **ISO 14068:2026** | سُحب 14068-1:2023، والمحتوى نفسه أُعيد إصداره ([ISO](https://www.iso.org/standard/94470.html)) | وحدة منفصلة لادعاءات carbon neutrality | لا يغطي net zero |
| **CSRD/ESRS E1/E3** | بعد Omnibus I: يشمل من لديه أكثر من 1,000 موظف و450 مليون يورو. اعتُمدت ESRS المعدّلة في 3 يوليو 2026، وهي إلزامية من FY2027 ([EY](https://www.ey.com/en_gl/technical/csrd-technical-resources/eu-adopts-revised-esrs-for-sustainability-reporting)) | الموقع المصري يغذّي تقرير الأم: الطاقة، وScope 1/2 بالطريقتين، والمياه، بدرجة تتحمل limited assurance | الـ datapoints التفصيلية لم تُستخرج |
| **ISO 50001:2018 + Amd 1:2024** | سارٍ مع إضافة climate action ([ISO](https://www.iso.org/standard/88430.html)) | SEUs وEnPIs وEnBs | |
| **ISO 50006:2023 / ISO 50015 / IPMVP** | 50006:2023 هو الإصدار الحالي ([ANSI](https://webstore.ansi.org/preview-pages/ISO/preview_ISO+50006-2023.pdf)) | Regression baselines وM&V بالخيارات A إلى D | إصدار 50015 وIPMVP غير مُتحقق |
| **ISO 14001:2026** | Harmonized Structure، وتركيز على المناخ، وانتقال حتى 3 سنوات ([LRQA](https://www.lrqa.com/en-in/latest-news/iso-14001-update-now-published/)) | | تاريخ النشر النهائي غير مؤكد |
| **EED 2023/1791** | أكثر من 85 TJ سنوياً: EnMS بحلول أكتوبر 2027. أكثر من 10 TJ: EnMS أو audit ([DNV](https://www.dnv.com/assurance/Management-Systems/eu-directive-2023-1791-energy-efficiency-iso-50001/)) | عتبات مرجعية للمجموعة (10 TJ ≈ 2.78 GWh) | لا يُلزم موقعاً في مصر |
| **CBAM / F-gas** | CBAM لا يشمل الأدوية ([CMS](https://cms.law/en/che/legal-updates/cbam-implementation-package-published-and-proposals-for-future-expansion)). HFCs تنتهي في الاتحاد الأوروبي بحلول 2050 ([EC](https://climate.ec.europa.eu/eu-action/fluorinated-greenhouse-gases/f-gas-legislation_en)) | سجل المبرّدات مع GWP | |
| **أهداف Servier** | **−43%** مطلق في Scope 1+2 بحلول 2030 مقابل 2021/22 (مُعتمد من SBTi). كهرباء متجددة 54% في 2024/25. المياه −15% بحلول 2030/31 (تحقق −16%). Scope 3 −66.3% كثافة بحلول 2035 ([Servier](https://servier.com/en/sustainability/planet/)) | شجرة KPIs مطابقة لأهداف المجموعة | لم نجد سنة net-zero معلنة. نحو 4.2%/سنة خطياً (حسابنا) |
| **GWP AR6** | HFC-134a = 1,530، وHFC-32 = 771، وCH4 fossil = 29.8، وN2O = 273 ([GHGP](https://ghgprotocol.org/sites/default/files/2024-08/Global-Warming-Potential-Values%20%28August%202024%29.pdf)) | `GWP_blend = Σ w_i·GWP_i` | |
| **معامل شبكة مصر** | **0.411** tCO2/MWh لمشاريع الكفاءة و**0.483** للطاقة الشمسية والرياح، IFI **يوليو 2019** ([UNFCCC](https://unfccc.int/sites/default/files/resource/Harmonized_Grid_Emission_factor_data_set.pdf)). IEA 2026 حتى 2024 لكنه مدفوع ([IEA](https://www.iea.org/files/058ea33e-be8e-4ba8-8984-596440792e64/IEA_Methodology_Emission_Factors_2026.pdf)). الكهرباء في مصر 87% أحفورية ([Ember](https://ember-energy.org/countries-and-regions/egypt/)) | جدول بإصدارات | **[مؤرَّخ]** |
| **تعريفة مصر 2026** | ارتفاع تجاري بنحو 20% في أبريل. فئات الجهد المتوسط من 194 إلى 255 قرشاً/kWh في مايو ([Decypha](https://decypha.com/ar/news/details/%D8%AA%D8%B5%D9%84-%D9%84%D9%8031----%D8%B1%D9%81%D8%B9-%D8%A3%D8%B3%D8%B9%D8%A7%D8%B1-%D8%A7%D9%84%D9%83%D9%87%D8%B1%D8%A8%D8%A7%D8%A1-%D9%84%D8%B4%D8%B1%D9%83%D8%A9-%D9%85%D9%8A%D8%A7%D9%87-%D8%A7%D9%84%D8%B4%D8%B1%D8%A8-%D9%88%D8%A7%D9%84%D8%B1%D9%8A-%D9%88%D9%85%D8%B4%D8%AA%D8%B1%D9%83%D9%8A-%D8%A7%D9%84%D8%AC%D9%87%D8%AF-%D8%A7%D9%84%D9%85%D8%AA%D9%88%D8%B3%D8%B7-%D8%A8%D9%85%D8%B5%D8%B1o/21550780?L=AR)). تسوية الذروة من 220 إلى 264 قرشاً/kWh في يونيو ([البيان](https://www.albayan.ae/economy/business/1452799)) | `π_t` مرتبطة بتاريخ السريان ومستوى الجهد وفترة الذروة | **[غير مُتحقق]**: جدول EgyptERA الرسمي ونافذة الذروة |
| **سوق الكربون المصري** | EGCX، والرصيد بين 1,000 و1,300 جنيه. القرار 36/2026 يُلزم بتعويض 20% لمن يزيد رأسماله على 100 مليون جنيه ([EnterpriseAM](https://enterpriseam.com/egypt/going-green/egcx-has-cleared-six-trades-since-its-2024-launch-and-mandatory-demand-is-coming/)) | `p_CO2` ظلّي في دالة الهدف | **[غير مُتحقق]**: هل ينطبق على الشركات الصناعية؟ |

**عن «الزيرو» الذي ورد في الطلب:** المقصود غالباً **Net Zero** بتعريف SBTi، أي الخفض إلى مستوى residual ثم التحييد بالإزالة. أما **Carbon Neutrality** في ISO 14068 فتسمح بالتعويض (offsetting). ومن المفاهيم القريبة أيضاً التخلص من F-gas وZero Liquid Discharge.

### الواقع البياني: اكتشاف النقاط سهل، وفهم معناها صعب

**الاكتشاف حسب البروتوكول**

| البروتوكول | ما يتيحه |
|---|---|
| **BACnet** | اكتشاف حقيقي عبر Who-Is/I-Am ثم object-list |
| **OPC UA** | اكتشاف حقيقي عبر Browse، مع EngineeringUnits |
| **Modbus** | لا شيء غير عناوين registers |

**أدلة الوسم الآلي (auto-tagging)**

- **PNNL، على أكثر من 7,429 نقطة حقيقية**: الـ classifiers وصلت إلى **28.3%**، وLlama3 وحده **26.6%**، وLlama3 مع retrieval **35.6%** ([PNNL](https://www.pnnl.gov/publications/automated-tagging-and-semantic-mapping-bacnet-metadata-brick-schema-building)).
- **Plaster**: الـ active learning يصل إلى نحو **85%** بسرعة، ويقترب من 100% بعد 75 إلى 125 مثالاً موسوماً. نقل الوسوم من مبنى لآخر ينفع فقط مع نفس اصطلاح التسمية لنفس البائع، ويرفع الدقة من 58% إلى 71%. أما بيانات السلاسل الزمنية وحدها فإشارة ضعيفة ([Plaster](https://par.nsf.gov/servlets/purl/10106908)).

**ما نعرفه عن موقع القاهرة**

- ISO 50001 قائم والتجديد جارٍ.
- ملفات SEU لـ Acacia وPalmier.
- Oracle ERP وOracle CMMS.
- OEE لحظي على Power BI.
- تطبيق KPIs على Fabric.
- Sphera MyHSE.
- محطة PW جديدة من Stilmas.

حالات OEE وأوامر ERP هي بالضبط ما يحتاجه المحسِّن كـ «demand» وكنوافذ تشغيل.

**نقص مهم:** لا توجد benchmarks عامة لمصانع OSD ([LBNL-57260](https://www.osti.gov/servlets/purl/929403)).

---

## التوجّه (Orient): تحليل صريح

### ماذا ننسخ من مكوك وماكنزي، وماذا نترك

| العنصر | ننسخه؟ | التعليل |
|---|---|---|
| نمط مكوك الكامل: entities ثم constraints ثم MILP/CP-SAT ثم scenarios ثم explanations ثم re-optimize | **نعم بالكامل** | هذا هو المنتج. ننقله من الإنتاج إلى المرافق |
| المحركات الأربعة | **نعم، واحد مقابل واحد** | انظر جدول المقابلة في قسم القرار |
| التسعير: ترخيص سنوي لكل engine مع رسوم تنفيذ | **نعم** | يناسب الشركات متعددة الجنسيات |
| Write-back مباشر | **نعم، لكن على مراحل** | (1) advisory، ثم (2) كتابة supervisory لـ setpoints مرافق غير GMP بعد change control، ثم (3) مناطق GMP فقط بالتبديل بين حالات مُصدَّقة مسبقاً. الكتابة الحرة في BMS لغرف نظيفة تحوّل النظام إلى GxP |
| تخطيط الإنتاج | **جزئياً** | نأخذ خطة الإنتاج كمدخل، ونحرّك فقط الأحمال والدُفعات كثيفة الطاقة داخل هامش يسمح به المخطِّط |
| خطاب «AI» | **لا** | خطابنا: «Engineering + Optimization، كل رقم بمعادلة ومصدر» |
| Theoretical limit وloss bridge من ماكنزي | **نعم، كحساب replay شهري** | الفرق بين الفعلي والأمثل خسارة تشغيلية تُقاس بالجنيه |
| مكتبة روافع مع business case | **نعم، دوائية** | الميزة الدفاعية |
| ML لربط الـ emission factors | **لا** | جدول tag-to-meter صريح، ومعاملات منسّقة |

### المساحة البيضاء بالتحديد

لم نجد أحداً يجمع العناصر الستة التالية معاً:

1. قراءة BMS/EMS/meters.
2. نماذج معدات معايرة: منحنيات chiller، وspecific power للكومبريسور، وكفاءة boiler مع الحمل الجزئي.
3. **MILP تشغيلي بأفق متدحرج**، مع قيود GMP صريحة: ACH الأدنى، وΔP cascade، وحالات مُصدَّقة، وredundancy.
4. تعريفة مصرية مرتبطة بتاريخ السريان، مع ذروة وdemand charge.
5. طبقة استراتيجية (MACC وnet-zero) تستخدم المحسِّن نفسه لقياس الوفر.
6. حزمة أدلة لـ change control.

Visual MESA وAspen يملكان (2) و(3) بدون GMP، وللمصافي فقط. ومكوك تملك النمط، بدون فيزياء وبدون مرافق.

### اعتراض «لماذا لا نستخدم LLM فقط؟»

**أقوى صياغة للاعتراض:** نموذج LLM مع code interpreter يستطيع كتابة أي معادلة أو نموذج.

**الرد الصادق:** الحساب نفسه ليس الميزة الدفاعية. الميزة الدفاعية هي:
- نموذج قيود مُعايَر لموقع حقيقي، يُحَل نفس الحل في كل مرة. هذا ما تحتاجه ALCOA+ والـ limited assurance.
- Solver يعطي status وMIP gap، وتفسير القيود الفعّالة (binding constraints) وأسعارها الظلية.
- بوابات إحصائية للـ baseline يقبلها مدقق ISO 50001.
- بيانات موسومة ومؤكَّدة من مهندس.

أما LLM في الوسم فيحقق بين **26.6% و35.6%** فقط ([PNNL](https://www.pnnl.gov/publications/automated-tagging-and-semantic-mapping-bacnet-metadata-brick-schema-building)). ومسودة **Annex 22** تخص AI في بيئة GMP ([ECA](https://www.gmp-compliance.org/gmp-news/annex-11-draft-first-analysis)).

**الإنصاف تجاه مكوك أيضاً:** «optimal» صحيحة داخل النموذج فقط. لو كانت منحنيات المعدات غير معايرة، يصبح الحل الأمثل رياضياً خاطئاً هندسياً. لذلك نعاير المنحنيات، ونعرض الـ gap ونطاق عدم اليقين دائماً.

مكان الـ LLM: اختياري ولاحق، لشرح نتيجة محسوبة فقط، **وخارج مسار الحساب**.

### المخاطر

| الخطر | الأثر | التخفيف |
|---|---|---|
| **دقة الوسم** | أرقام خاطئة تُعرض بثقة | vendor naming packs، وunit hints، وتأكيد المهندس قبل أي استخدام في الحساب |
| **الكتابة في بيئة GMP** | النظام يصبح GxP ويحتاج CSV كاملاً | الكتابة على مراحل. مناطق GMP بالتبديل بين حالات مُصدَّقة فقط. قرار QA عبر impact assessment ([GAMP 5](https://www.vaisala.com/en/blog/2024-08/selecting-right-gampr-5-software-category-your-environmental-monitoring-system)) |
| **دقة نماذج المعدات** | حل «أمثل» لكنه خاطئ | معايرة شهرية على بيانات الموقع، وحدود خطأ، وتنبيه عند انحراف الـ residuals |
| **زمن الحل** | HiGHS أبطأ كثيراً من Gurobi في unit-commitment الصعب: أكثر من 5,643 ثانية مقابل 80 ثانية في حالة منشورة ([Julia Discourse](https://discourse.julialang.org/t/142786)) | صياغة مُحكمة، وحد زمني مع آخر حل ممكن، وتقسيم المسألة (decomposition)، وsolver تجاري اختياري |
| **جودة البيانات** | HVAC يمثل 45% إلى 70% من الطاقة وكثيراً بلا عدادات ([ISPE 2020](https://ispe.org/pharmaceutical-engineering/march-april-2020/two-real-world-experiences-global-sustainability)) | VEE، وتوازن هرم العدادات، وتقرير «العدادات الناقصة» |
| **تقادم المعاملات والتعريفات** | وفر محسوب بأسعار قديمة | جداول بتاريخ سريان، وإعادة حساب تلقائية |
| **المنافسة** | Siemens وSchneider قد يضيفون محسِّنات، ومكوك قد تبني وحدة طاقة | الميزة الدفاعية: قوالب مرافق الأدوية مع قيود GMP والمعايرة |
| **IP وتضارب المصالح** | **حرج** | مراجعة عقد العمل أولاً، وبيانات مُجهّلة، أو مبادرة داخلية بإذن مكتوب |

---

## القرار (Decide): توصية واحدة

**القرار:** نبني **Utilities Decision Intelligence Engine**، وهو «مكوك للمرافق»:
- محرك OR حتمي يأخذ بيانات المصنع ومتطلبات الإنتاج، ويُخرج **القرار التشغيلي الأمثل** للكهرباء والمياه والغاز والديزل والـ CO2.
- يعيد التحسين كلما تغيّرت الظروف.
- فوقه طبقة استراتيجية لاختيار الاستثمارات ومسار net-zero.

**التموضع:** «كل kWh وm³ وtCO2e له meter ومعادلة ومصدر». المحرك يغذّي Sphera وESRS وEnergy Review، ولا يحل محلها.

**المعمارية:** offline-first وon-prem في OT DMZ، ونواة Python من Pyomo أو linopy مع HiGHS. الكتابة إلى الأنظمة على مراحل.

### المقابلة واحد لواحد مع محركات مكوك الأربعة

| محرك مكوك | المكافئ في المرافق | ما يحسبه | الأفق والتكرار |
|---|---|---|---|
| Demand & Capacity Scenario Engine | **Utility Demand & Capacity Forecaster** | أحمال التبريد والحرارة والهواء والمياه والكهرباء لكل فترة، من baseline وفق ISO 50006 وخطة الإنتاج وملف EPW للطقس. السعة المتاحة لكل وحدة بعد derating (مثلاً برج التبريد مع WB) والصيانة المخططة من CMMS | من 24 ساعة إلى 12 شهراً، بسيناريوهات |
| Multi-Horizon Production Planning Optimizer | **Multi-Horizon Utilities & Decarbonization Planner** | استراتيجي: محفظة الإجراءات بـ MILP ومسار net-zero متعدد السنوات. تكتيكي: نوافذ الصيانة، وعقد الـ demand، وحجم PV/TES | من سنوات إلى أسابيع |
| Changeover-Aware Sequencing Engine | **Equipment Staging & Load-Shifting Engine** | Unit commitment لليوم التالي: أي chiller أو boiler أو compressor أو genset يعمل، ومتى، وبأي setpoint، مع تكلفة الإقلاع والحد الأدنى للتشغيل والإيقاف. إزاحة الدُفعات كثيفة الطاقة عن الذروة. جدولة setback للـ AHUs بين الحالات المُصدَّقة | 24 إلى 48 ساعة، بدقة 15 دقيقة أو ساعة |
| Execution-Aware Replanning Engine | **Rolling-Horizon Re-optimizer** | يعيد الحل بنمط MPC عند انحراف الطلب، أو عطل، أو تغيّر الخطة، أو حدث تعريفة. فيه frozen windows وfallback | كل 15 دقيقة، أو عند حدث |

**مكتبة الكيانات (مكافئ blocks مكوك):**

| فئة الكيانات | أمثلة |
|---|---|
| Carriers | electricity، gas، diesel، water، CHW، LTHW، steam، compressed air |
| Conversion units | chillers، boilers، compressors، gensets، RO، heat pumps، HR chillers، كل منها بمنحنى أداء |
| Storage | TES، battery، خزانات PW والمياه |
| Zones | AHU وroom/grade، مع ACH وΔP وT/RH وحالات مُصدَّقة |
| Consumers/Jobs | دُفعات وخطوط من ERP وOEE |
| Time | periods، وtariff periods، وfrozen windows |
| Prices & factors | تعريفة، وdemand charge، وسعر وقود، وEF، وp_CO2 |

### الصياغة الرياضية الأساسية: MILP تشغيلي للمرافق

```
SETS
 T  فترات (15 min أو 1 h)، أفق H = 24–48 h
 C  chillers ; B boilers ; K compressors ; G gensets ; S storage (TES/battery)
 Z  zones/AHUs ; J دُفعات/أحمال قابلة للإزاحة ; L مستويات setpoint منفصلة ; σ نقاط piecewise

PARAMETERS
 π_t        تعريفة الكهرباء للفترة t (حسب جدول الذروة/خارجها والجهد وتاريخ السريان)
 π_dem      demand charge ; c_gas, c_dsl ; c_su,u  تكلفة إقلاع ; p_CO2 سعر كربون ظلي
 EF_grid,t , EF_gas , EF_dsl ; Δt طول الفترة
 L_base,t   الحمل الكهربائي غير القابل للتحكم (من Forecaster)
 Qcool_t(·) , Heat_t , Air_t , Wdem_t  الطلب (من Forecaster)
 ACHmin_z,m الحد الأدنى للـ ACH في الحالة m ∈ {operation, at-rest} (مُصدَّق)
 Vol_z ; off_z  إزاحة supply−exhaust التي تحقق ΔP المطلوب ; PVf_t توقع PV

DECISION VARIABLES
 z_u,t ∈{0,1}   تشغيل الوحدة u ; su_u,t, sd_u,t ∈{0,1} إقلاع/إيقاف
 Q_u,t ≥ 0      خرج الوحدة (kW_th, m³/min, kW_e) ; λ_u,t,σ ≥ 0 أوزان piecewise (SOS2)
 y_u,t,ℓ ∈{0,1} اختيار مستوى setpoint ℓ (CHW supply، ضغط الهواء)
 q_z,t ≥ 0      تدفق هواء AHU ; m_z,t ∈{0,1} حالة الـ zone (1 = operation)
 x_j,t ∈{0,1}   بدء الدُفعة j في t
 imp_t, exp_t ≥ 0 ; Peak ≥ 0 ; soc_s,t ; ch_s,t, dis_s,t ≥ 0 ; pv_t ≥ 0
 F_b,t وقود الغلاية ; D_g,t ديزل المولد ; Wfresh_t, Wreuse_t ≥ 0

OBJECTIVE (cost; أو CO2 عبر ε-constraint)
 min Σ_t [ π_t·imp_t·Δt + c_gas·ΣF_b,t + c_dsl·ΣD_g,t + Σ_u c_su,u·su_u,t
          + c_w·Wfresh_t + p_CO2·(EF_grid,t·imp_t·Δt + EF_gas·ΣF + EF_dsl·ΣD) ]
     + π_dem·Peak
 (Pareto: min Cost  s.t.  Σ_t CO2_t ≤ ε_k  لكل ε_k)

CONSTRAINTS
 (1) Electric balance:
     imp_t + pv_t + Σ_g P_g,t + Σ_s(dis−ch)_s,t − exp_t
       = L_base,t + Σ_C Pel_c,t + Σ_K Pel_k,t + Σ_Z Pfan_z,t + Σ_j Σ_τ e_j,τ·x_j,t−τ
 (2) Cooling:  Σ_C Q_c,t + dis_TES,t − ch_TES,t ≥ Σ_z (a_z,t·q_z,t + b_z,t)
     (a,b مُحتسَبة مسبقاً لكل ساعة من psychrometrics وملف الطقس)
 (3) Heat/steam: Σ_B η_b·F_b,t + HR_t ≥ Heat_t
 (4) Air:  Σ_K Q_k,t ≥ Air_t + Leak(p_t)      ; Leak ∝ ضغط مطلق
 (5) Water: Wfresh_t + Wreuse_t = Wdem_t ; Wreuse_t ≤ RejectAvail_t (مستخدمون غير ملامسين للمنتج فقط)
 (6) Capacity: Qmin_u·z_u,t ≤ Q_u,t ≤ Qmax_u,t·z_u,t   (Qmax_u,t بعد derating حسب WB/الصيانة)
 (7) Part-load (piecewise): Q_u,t = Σ_σ λ·Qσ ; Pel_u,t = Σ_σ λ·Pσ ; Σ_σ λ = z_u,t ; SOS2
 (8) Setpoint levels: Σ_ℓ y_u,t,ℓ = z_u,t ; Pel_k,t ≥ Pk(Q)·(1 + 0.07·Σ_ℓ y·Δbar_ℓ) − M(1 − z)
     CHW level ℓ مسموح فقط إن حقق off-coil ≤ اللازم لنقطة الندى
 (9) Start/stop: su_u,t − sd_u,t = z_u,t − z_u,t−1
     min up:   Σ_{τ=t−UT+1..t} su_u,τ ≤ z_u,t ; min down: Σ_{τ=t−DT+1..t} sd_u,τ ≤ 1 − z_u,t
 (10) Redundancy (GMP-critical): Σ_u Qmax_u·z_u,t ≥ Demand_t + max_u Qmax_u   (N+1)
 (11) GMP airflow:  q_z,t ≥ (ACHmin_z,op·m_z,t + ACHmin_z,rest·(1 − m_z,t))·Vol_z/3600
      m_z,t = 1  حيثما كانت الخطة تقتضي إنتاجاً أو تواجد أفراد في الـ zone
      الانتقال إلى operation يبدأ قبل الإنتاج بزمن الـ recovery المُصدَّق:
      m_z,t ≥ m_z,t+r  for r = 1..R_z
 (12) Pressure cascade (linearized): qsup_z,t − qexh_z,t ≥ off_z ; ΔP بين z و z' يُحفظ بإزاحة ≥ δ
      (لا انعكاس تدفق في أي حالة؛ القيد صلب وليس جزءاً من دالة الهدف)
 (13) Batch shifting: Σ_{t∈[r_j, d_j−dur_j]} x_j,t = 1 ; سعة الخط ; الأسبقية
 (14) Peak: Peak ≥ imp_t ∀t ; imp_t ≤ ContractMax
 (15) Storage: soc_s,t = soc_s,t−1·(1−loss) + η_c·ch − dis/η_d ; حدود SOC
 (16) Genset: D_g,t = α_g·P_g,t + β_g·z_g,t ; مسموح فقط في نافذة العقد/الانقطاع
 (17) PV: pv_t + curtail_t + exp_t = PVf_t ; exp_t ≤ ExportCap (قد تكون 0 حسب net-metering)
```

**كيف تتحول قيود GMP إلى رياضيات:** القيود (10) و(11) و(12) **صلبة**، ولا تُستبدل أبداً مقابل تكلفة. الحالات المسموحة للـ zone محدودة بقائمة الحالات المُصدَّقة (validated states)، ولا يوجد setpoint حر مستمر في غرفة نظيفة. السعر الظلي (dual) للقيد (11) بعد تثبيت المتغيرات الثنائية يعطي «تكلفة قيد الـ ACH بالجنيه في الساعة». هذا هو مكافئ «constraint explanations» عند مكوك، وهو رقم ذهبي لمناقشة QA حول خفض ACH عبر QRM.

**إعادة التحسين بأفق متدحرج (Execution-Aware Replanning):**

1. **الدورة:** كل 15 دقيقة، أو عند حدث: تغيّر الخطة في ERP، أو انحراف الطلب أكثر من x%، أو alarm من FDD، أو تعطّل وحدة، أو بداية فترة تعريفة.
2. **المدخلات:** الحالة الحالية (z، SOC، ساعات التشغيل منذ الإقلاع) تدخل كشروط ابتدائية.
3. **frozen windows:** لا يُغيَّر الالتزام في الساعة الأولى، ولا الدُفعات الثابتة داخل 4 ساعات، ولا انتقالات الـ zones داخل R_z.
4. **الحل:** warm start من الحل السابق، وحد زمني (مثلاً 60 ثانية) وهدف gap 1%.
5. **Fallback حتمي:** إذا لم يجد الـ solver حلاً ممكناً ضمن الحد الزمني، يُعتمد آخر حل ممكن، وإلا قواعد sequencing ثابتة.
6. **التنفيذ** حسب مرحلة النضج: advisory، ثم supervisory، ثم حالات مُصدَّقة.
7. **السجل:** المدخلات والإصدار والـ status والـ gap والقيود الفعّالة، لإعادة إنتاج أي قرار.

**الطبقة الاستراتيجية فوق المحرك التشغيلي:**

1. وفر كل إجراء ΔCost وΔCO2 = تشغيل المحسِّن التشغيلي على 12 يوماً نموذجياً (typical days) بوجود الإجراء وبدونه، ثم التوسيع إلى سنة. هذا يحل مشكلة التداخلات من أساسها.
2. MILP لاختيار المحفظة:
   ```
   max Σ NPV_i·x_i − Σ Δij·y_ij
   s.t. Σ capex_i·x_i,t ≤ B_t
        x_VSD + x_EC ≤ 1          (تنافي)
        x_meter ≥ x_FDD           (أسبقية)
        y_ij ≥ x_i + x_j − 1      (تداخل)
   ```
3. MACC للعرض فقط:
   ```
   MAC_i = (CRF·Capex_i + ΔOpex_i − ΔEnergyCost_i) / ΔCO2_i
   CRF   = r(1+r)^n / ((1+r)^n − 1)
   ```
4. مسار Net-Zero بـ MILP متعدد السنوات:
   ```
   S1_t    ≤ S1_base·(1 − g1·(t − t0))
   S2_LB,t ≤ S2_base·(1 − g2·(t − t0))
   ```
   بخطين منفصلين وفق SBTi V2، وسيناريوهات لمعامل الشبكة وp_CO2 ([Criteria](https://files.sciencebasedtargets.org/production/files/Corporate-Net-Zero-Standard-V2-Criteria.pdf)).

### طبقة الفيزياء التي تغذي المحسِّن

العلامة **[قياسي]** تعني صيغة من المراجع الهندسية المعتادة، يجب توثيقها من مصدر أولي قبل الإصدار.

| # | الوحدة | المعادلة | المصدر |
|---|---|---|---|
| P1 | **VEE وتوازن هرم العدادات** | duplicates، وspike، وflat-line، وقيم negative أو zero مع مراعاة حالة التشغيل، وrollover، وCT/PT. التقدير: interpolation، أو proxy day، أو scalar re-scale. `Residual = Parent − ΣChildren` | ([Oracle MDM](https://docs.oracle.com/en/industries/energy-water/meter-data-management/254/mdm-user-guides/Topics/D1_AG_Configuring_VEE_Rules.html)) |
| P2 | **Baseline (ISO 50006)** | `E = b0 + Σbi·xi` و`β = (XᵀX)⁻¹Xᵀy`. معايير 50001 Ready: F p<0.10، وكل متغير p<0.20، وواحد على الأقل p<0.10، وR²≥0.50، و12 شهراً على الأقل. معايير LBNL: R²>0.7، وCV(RMSE)<25%، و\|NMBE\|<0.5%، ونطاق التطبيق بين 90% و110%. `EnPI ratio = Actual/Adjusted` | ([50001 Ready](https://bptraining.ornl.gov/wp-content/uploads/2021/02/2017_04_19-50001-Ready-MV-Protocol.pdf))، ([LBNL](https://bies.lbl.gov/sites/default/files/LBNL%20Guidance%20on%20M&V%202.0%20savings%20claims%202019-06-30.pdf)). ASHRAE G14 **[غير مُتحقق]** |
| P3 | **M&V وCUSUM** | `Savings = Adjusted − Actual`. FSU ≤25% جيد. `C⁺ᵢ = max[0, xᵢ − (T+K) + C⁺ᵢ₋₁]` | ([BEDES](https://bedes.lbl.gov/node/13184))، ([CUSUM](https://en.wikipedia.org/wiki/CUSUM)) |
| P4 | **Chillers** | `CAPFT = a + b·Tchw + c·Tchw² + d·Tcond + e·Tcond² + f·Tchw·Tcond`، وEIRFT بنفس الصيغة، و`EIRFPLR = a + b·PLR + c·PLR²`، و`P = (Qavail/COPref)·EIRFT·EIRFPLR`. تُقرَّب خطياً بشكل piecewise للقيد (7) | ([EnergyPlus](https://bigladdersoftware.com/epx/docs/9-6/engineering-reference/chillerheaterperformance-electric-eir.html)) |
| P5 | **Fans وpumps** | `P2/P1 = (N2/N1)³`، ومع static head: `H = Hs + kQ²` | ([Affinity](https://en.wikipedia.org/wiki/Affinity_laws))، ([ISPE 2021](https://ispe.org/pharmaceutical-engineering/september-october-2021/pharmaceutical-cleanroom-design-iso-14644-16)) |
| P6 | **Compressed air** | `Leak% = T·100/(T+t)`، و`Leak(cfm) = V(P1−P2)/(T·14.7)·1.25`، و≈7% لكل bar | ([CAC FS7](https://www.compressedairchallenge.org/data/sites/1/media/library/factsheets2026/fact-sheet-7-compressed-air-system-leaks_updated2026.pdf))، ([DOE](https://www.energy.gov/sites/prod/files/2016/03/f30/Improving%20Compressed%20Air%20Sourcebook%20version%203.pdf)) |
| P7 | **Boiler** | `η = 100 − ΣLosses`. Siegert: `L = k(Tflue − Tair)/CO2%`. 1% لكل 15% excess air، و1% وقود لكل 45°F | ([LBNL-57260](https://www.osti.gov/servlets/purl/929403)). BS 845 **[قياسي]** |
| P8 | **HVAC غرف نظيفة** | `V̇ = ACH·Vol/3600`، و`Qs ≈ 1.2·V̇·ΔT`، و`Ql = ρV̇·hfg·Δw`، و`Pfan = V̇ΔP/η`، و`Q(l/s) = 840·A·√ΔP` | ([ISPE 2021](https://ispe.org/pharmaceutical-engineering/september-october-2021/pharmaceutical-cleanroom-design-iso-14644-16)). معادلات الحمل **[قياسي]** |
| P9 | **Pinch** | Problem Table: `T* = T ∓ ΔTmin/2`، و`ΔHk = (ΣCPc − ΣCPh)ΔT*`، و`QHmin = −min(0, min Rk)` | ([Pinch](https://en.wikipedia.org/wiki/Pinch_analysis)) **[قياسي]** |
| P10 | **Scope 1/2** | `S1 = Σ fuel·NCV·EF + Σ leak·GWP`، و`S2_LB = ΣkWh·EF_grid`، و`S2_MB = covered·EF_instr + rest·EF_res` | ([Deloitte/GHGP](https://dart.deloitte.com/USDART/home/publications/deloitte/additional-deloitte-guidance/greenhouse-gas-protocol-reporting-considerations/chapter-5-ghg-protocol-scope-2/5-6-process-for-calculating-ghg)). IPCC: 56.1 و74.1 tCO2/TJ **[غير مُتحقق]** |
| P11 | **DEA** | `min θ s.t. Σλx ≤ θx_o ; Σλy ≥ y_o` | ([DEA](https://en.wikipedia.org/wiki/Data_envelopment_analysis)) |
| P12 | **FDD** | قواعد APAR، و`x̄ ± 3σ` على الـ residuals، وEWMA | ([NISTIR 6994](https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir6994.pdf)) |

**مثال توضيحي:** setback بتدفق 50% يخفض قدرة المروحة من 4.3 إلى 1.3 kW على مدى 3,900 ساعة، أي **11,420 kWh في السنة** ([ISPE 2021](https://ispe.org/pharmaceutical-engineering/september-october-2021/pharmaceutical-cleanroom-design-iso-14644-16)). بمعامل 0.411 tCO2/MWh يعادل ذلك نحو **4.7 tCO2e**، وبسعر 2.55 جنيه/kWh نحو **29 ألف جنيه سنوياً** لكل AHU، قبل احتساب الوفر الحراري. هذا الحساب من عندنا، والتعريفة الفعلية للموقع تحل محل الرقم المستخدم.

### مكتبة القواعد الدوائية: مصدر للقيود والفجوات

**وظيفة المكتبة:** تغذي المحسِّن بالحدود (ACH_min وحالات مُصدَّقة وحدود setpoint)، وتُخرج فجوات «best practice» لا تحتاج تحسيناً.

**مخطط القاعدة:**
`rule_id` · `system` (Brick) · `kpi_formula` · `required_points` · `benchmark_bands {value, source, year}` · `trigger` · `saving_formula` · `range {low, typ, high}` · `gmp_gate {G0, G1 change control, G2 QRM + requalification}` · `optimizer_hook` (قيد، أو متغير قرار جديد، أو لا شيء) · `interactions` · `co2_mapping` · `climate_dependency` · `evidence_pack` · `version/approver`

| Rule | Trigger | الوفر والنطاق | Optimizer hook | GMP | المصدر |
|---|---|---|---|---|---|
| HVAC-01 خفض ACH | ACH أعلى من نطاق الـ grade (ISPE: D/CNC من 6 إلى 20، وC من 20 إلى 40) | Genentech: ISO 8 من 25 إلى 12–16، وISO 7 من 48 إلى 28، أي **14% من طاقة الموقع** | يخفض `ACHmin_z` بعد QRM | G2 | ([ISPE 2023](https://ispe.org/pharmaceutical-engineering/july-august-2023/air-change-rate-reduction-during-operation-success)) |
| HVAC-02 Setback | ساعات بلا إنتاج (من OEE) | 50% تدفق، أي نحو 69% من طاقة المراوح، ونحو 30% من تكلفة HVAC. الإيقاف الكامل ممنوع | يضيف حالة at-rest إلى `m_z,t` | G2 | ([ECA](https://www.gmp-compliance.org/gmp-news/can-the-ventilation-of-gmp-clean-rooms-be-switched-off-overnight)) |
| HVAC-03 توسيع RH | setpoint أضيق من حاجة المنتج | 50/40 إلى 60/30 خفضت التكلفة من 1.62 إلى 1.43 يورو لكل (m³/h) سنوياً | يغيّر `a_z,b_z` | G1/G2 | ([ISPE 2021](https://ispe.org/pharmaceutical-engineering/september-october-2021/pharmaceutical-cleanroom-design-iso-14644-16)) |
| HVAC-04 Reheat مع تبريد | الاثنان في نفس الساعة | 3.4 kWh حراري و0.56 kWh كهربائي لكل °C لكل 10,000 m³/h | فجوة | G1 | (المصدر نفسه) |
| HVAC-05 Heat recovery | 100% هواء خارجي بلا استرداد | ε: wheel نحو 75%، وheat pipe من 45% إلى 65%، وrun-around من 55% إلى 65% | إجراء استراتيجي | G1 | ([LBNL-57260](https://www.osti.gov/servlets/purl/929403)) |
| CHW-01 Plant kW/TR | أكبر من 0.8 | ≤0.6 أفضل، 0.6–0.8 جيد، 0.8–1.0 معتاد، أكبر من 1.0 ضعيف | معايرة P4 | G0 | ([LBNL Brief](https://datacenters.lbl.gov/sites/default/files/Design%20Brief_Chiller%20Efficiency.pdf))، ([BEE](https://beeindia.gov.in/sites/default/files/Pharma_Sector_Energy_and_Resource_Mapping.pdf)) |
| CHW-02 CHW reset | Tchw ثابت | نحو 3% لكل °F، مقيّد بـ off-coil بين 10 و12°C | مستويات `y` | G1 | ([LBNL-57260](https://www.osti.gov/servlets/purl/929403)) |
| CHW-03 ECWT | أعلى من الممكن | 1% إلى 2% لكل °F. القاهرة: WB = 24.4°C، فالحد الأدنى صيفاً 27–29°C | قيد derating | G0 | ([NOAA Cairo](https://www.ncei.noaa.gov/pub/data/EngineeringWeatherData_CDROM/engwx/cairo_eg.pdf)) |
| CHW-04 Low ΔT | أقل من التصميم | طاقة الضخ ∝ التدفق³ | فجوة | G0 | ([LBNL Brief](https://datacenters.lbl.gov/sites/default/files/Design%20Brief_Chiller%20Efficiency.pdf)) |
| CA-01 التسريب | أكثر من 10% | الهدف أقل من 10%، أو أقل من 5% مع ultrasonic | `Leak(p)` | G0 | ([CAC FS7](https://www.compressedairchallenge.org/data/sites/1/media/library/factsheets2026/fact-sheet-7-compressed-air-system-leaks_updated2026.pdf)) |
| CA-02 الضغط | فجوة عن الاستخدام النهائي | نحو 7% لكل bar، وAtlas Copco: 1 bar = 7% طاقة و13% تسريب | مستويات `y` | G0 | ([Atlas Copco](https://atlascopco.com/content/dam/atlas-copco/local-countries/egypt/documents/Optimizer%204.0%20Leaflet.pdf)) |
| CA-03 Specific power | أكثر من 7 kW/(m³/min) | ≤5.5 جيد (تحويلنا) | منحنى piecewise | G0 | ([CAC FS8](https://www.compressedairchallenge.org/data/sites/1/media/library/factsheets2026/fact-sheet-8-packaged-compressor-efficiency-ratings_updated2026.pdf)) |
| CA-04 استرداد الحرارة | يوجد مستهلك حراري | `0.8·kW·h` | `HR_t` في القيد (3) | G0/G1 | ([DOE](https://www.energy.gov/sites/prod/files/2016/03/f30/Improving%20Compressed%20Air%20Sourcebook%20version%203.pdf)) |
| BLR-01/02 O2 وEconomiser | O2 أكثر من 3% تقريباً، أو Tstack أعلى من Tfeed بـ 80 K | 1% لكل 15% excess air، و1% لكل 45°F | `η_b` | G0 | ([LBNL-57260](https://www.osti.gov/servlets/purl/929403)) |
| BLR-03/04 المصائد والـ Condensate | فشل، أو return منخفض | Traps نحو 10%. `ṁ(hc − hmu)/η` | `Heat_t` | G0 | (المصدر نفسه) |
| PW-01 حلقة ساخنة | ساخنة باستمرار | حلقة بحرارة المحيط مع ozone أرخص من 5 إلى 7 مرات. VFD يوفر حتى 20% | إجراء استراتيجي | G2 | ([ISPE Cold](https://ispe.org/node/265231)) |
| PW-02 استرداد RO | أقل من 75% | إعادة تدوير المركّز تخفض الصرف حتى 50% | `Wreuse` في القيد (5) | G1 | (المصدر نفسه) |
| PRC-01 Coater/FBD | لا استرداد للعادم | حتى 50% من الطاقة الحرارية، أي نحو 20% من طاقة الـ coater | إجراء | G1/G2 | ([Romaco](https://www.romaco.com/files/website/07_Partner-References-Publications/Publications/2024/Files/EN_ERS-Tecpharm_Express-Pharma_September-2024-1.pdf)) |
| PRC-02 الخمول | kW أعلى من العتبة وOEE = idle | Idle kWh | `e_j,τ` | G0 | استنتاجنا |
| HP-01 HR chiller | تبريد وتسخين متزامنان | `COP_comb ≈ COPc + COPh`، والـ COP عند رفع 70 K نحو 4.5 | وحدة تحويل جديدة | G1 | ([EECA](https://www.eeca.govt.nz/assets/EECA-Resources/Product-regulations/High-temperature-heat-pumps-guidance.pdf)) |
| ELEC-01 الكهربة | `EF_grid/COP < EF_gas/η` | قرار كربوني، مع ملاحظة أن الكهرباء نحو 4 أضعاف سعر الغاز (متوسط دولي) | سيناريو | — | ([ISPE](https://ispe.org/node/265231)) |
| PV-01 PV | المساحة والحمل النهاري والسقف المسموح | `kWp ≤ min(Area/6–7, base, cap)`. عاد الـ net-metering بموجب التعميم 4/2026، بقرار لكل حالة على حدة | القيد (17) | G0 | ([Greenpeace MENA](https://www.greenpeace.org/static/planet4-mena-stateless/2026/11/d42c5d7d-decentralized-renewable-energy-final-oct-26-2026.pdf)) |

**تحذيرات:**
- benchmarks الـ BEE الهندية مأخوذة من مصانع MSME. قيمة AHU 0.00022 kW/CFM منخفضة بالنسبة لـ AHU يغذي HEPA. الأصح تصنيف SFP وفق ISO 14644-16.
- قواعد الطقس تُحسب ساعة بساعة من ملف EPW. ساعات free cooling في القاهرة قليلة: **1,228 ساعة سنوياً تحت 60°F DB** ([NOAA](https://www.ncei.noaa.gov/pub/data/EngineeringWeatherData_CDROM/engwx/cairo_eg.pdf)).

### معمارية تكامل البيانات

| الطبقة | القرار |
|---|---|
| **1. الموصِّلات** | قراءة من التصدير المتاح من خادم BMS/EMS عبر OPC UA server أو BACnet/IP أو CSV/SQL. Modbus عبر device profiles. MQTT/Sparkplug. M-Bus. ملفات: فواتير، وERP orders، وOEE، وCMMS، وSEU. **في المرحلتين 1 و2: قراءة فقط، ولا مسار كتابة في الكود** |
| **2. سجل النقاط الخام** | `{source, device, address, name, description, units, type, sample, rate}` |
| **3. الطبقة الدلالية** | نموذج متوافق مع Brick، ووسوم Haystack، وطوبولوجيا بنمط 223P (feeds/serves) هي نفسها شبكة الـ carriers في الـ MILP. امتدادات محلية لـ PW وclean steam وgrades وDG. Haystack 5 مع Xeto يصدّر RDF ([Haystack](https://www.einpresswire.com/article/811898201/project-haystack-unveils-haystack-5-with-xeto-schema-language-and-rdf-integration-at-haystack-connect-2025)). 223P مبني على RDF وSHACL ([DOE](https://www.energy.gov/cmei/buildings/ashrae-standard-223p))، وحالة نشره النهائي **[غير مؤكدة]** |
| **4. الوسم** | regex وقاموس لكل بائع، ثم unit hints، ثم فحوص سلوك للتحقق، ثم **تأكيد المهندس** مع active learning |
| **5. التخزين** | PostgreSQL مع TimescaleDB: سلسلة خام غير قابلة للتعديل، وسلسلة validated عليها flag ورقم القاعدة. وSQLite أو DuckDB لنسخة الـ desktop |
| **6. ربط الإنتاج (ISA-95)** | الأوامر وحالات OEE تصبح `x_j` و`m_z`. التوزيع على ثلاثة مستويات: عداد مباشر، ثم مرافق مشتركة، ثم HVAC حسب المساحة والـ grade. VDI 5600-6 ([DIN Media](https://www.dinmedia.de/en/technical-rule/vdi-5600-blatt-6/276110839)) |
| **7. مسار الكتابة (المرحلة 3)** | conduit منفصل ومُصدَّق، فيه allow-list لنقاط setpoint ومستويات قيم محددة، وhandshake من المشغّل، وwatchdog يعيد القيم الافتراضية عند فقد الاتصال، وسجل غير قابل للمحو. يُطبَّق على المرافق غير GMP، والـ zones بالتبديل بين حالات مُصدَّقة فقط |
| **8. GAMP 5** | المرحلتان 1 و2: **Non-GxP بالتصميم**، مع بناء **GxP-ready** (audit trail، وأدوار، وUTC، وbackup، وتقارير قابلة لإعادة الإنتاج). المرحلة 3 (الكتابة) تحتاج غالباً تصنيف GxP، ودورة CSV/CSA، ووثائق URS وFS وتجارب. القرار لمالك النظام ([GAMP 5](https://www.vaisala.com/en/blog/2024-08/selecting-right-gampr-5-software-category-your-environmental-monitoring-system)). مسودة Annex 11 تشدد على audit trail والأمن والمراجعة الدورية ([ECA](https://www.gmp-compliance.org/gmp-news/annex-11-draft-first-analysis)) |
| **9. الأمن والنشر** | OT DMZ بالمستوى 3.5 وفق IEC 62443، وdata diode اختياري في مرحلة القراءة. ثلاثة مستويات نشر: خادم offline، أو Docker on-prem، أو desktop. التحديثات حزم موقّعة مع regression report. **[IEC 62443 قياسي، لم يُجلب]** |

---

## الفعل (Act): الخطوات والـ MVP وخارطة الطريق

### خلال أسبوعين

1. **الحسم القانوني:** مراجعة بند الملكية الفكرية وعدم المنافسة، وتحديد المسار: مبادرة داخلية بإذن، أو منتج مستقل ببيانات مُجهّلة.
2. **جرد البيانات:**
   - من 24 إلى 36 شهراً من الفواتير.
   - Trends بدقة 15 دقيقة لمحطة الـ chillers والـ compressors والـ boilers، ولعدد من 5 إلى 10 AHUs.
   - أوامر الإنتاج وحالات OEE.
   - ملفات SEU.
   - Nameplates للمعدات، ومنحنيات الشركات المصنّعة.
3. **طلب رقمين ناقصين:**
   - جدول التعريفة الرسمي ونافذة الذروة لجهد الموقع.
   - معامل شبكة حديث: IEA، أو BTR1.
4. **QA وIT:** تصنيف non-GxP مبدئي، ومسار قراءة فقط.
5. **قائمة الحالات المُصدَّقة الموجودة للـ HVAC:** هل يوجد وضع at-rest مُصدَّق؟ هذه القائمة هي قيود (11).

### نطاق MVP: Replay وAdvisory على ملفات مستوردة

| داخل الـ MVP | مؤجَّل |
|---|---|
| استيراد البيانات وVEE وتوازن هرم العدادات (P1) | موصِّلات حية |
| Forecaster: baseline وفق ISO 50006 مع EPW وخطة الإنتاج (المحرك 1، وP2 وP3) | Rolling horizon حي (المحرك 4) |
| **Staging Engine (المحرك 3)** على محطة الـ chillers والـ compressors والـ boilers، مع التعريفة والـ Peak، وإزاحة الأحمال الثقيلة | الكتابة إلى الأنظمة |
| **Replay لـ 12 شهراً:** الفرق بين التكلفة الفعلية والتكلفة المثلى بالجنيه والـ tCO2e شهرياً، أي loss bridge تشغيلي | Pinch وDEA |
| معايرة منحنيات المعدات (P4 وP6 وP7) | تصدير ESRS |
| نحو 20 قاعدة من المكتبة مع بوابات GMP | قيود zones الكاملة لكل الـ AHUs (تبدأ بعيّنة) |
| Scope 1/2 بالطريقتين، وجداول معاملات وتعريفات بإصدارات (P10) | |
| مخرجات: خطة تشغيل لليوم التالي (advisory)، وتفسير القيود الفعّالة، وPareto بين التكلفة والـ CO2، وEnergy Review جاهز لـ ISO 50001، وتقرير «العدادات الناقصة» | |
| **مثال عمل مدمج** بمجموعة بيانات مُجهّلة، و**HTML demo** | |

**معايير go/no-go:**
- الـ baseline يجتاز بوابات القبول في 80% على الأقل من الـ SEUs.
- يطابق النموذجُ الكهرباءَ الفعلية للمحطة في فترات replay خارج المعايرة بخطأ CV(RMSE) لا يتجاوز 15%. هذا هدف نقترحه نحن.
- الـ replay يُظهر فجوة قابلة للتحقيق دون مخالفة أي قيد GMP.
- يُحل يوم كامل بفترات 15 دقيقة على الحاسوب المستهدف خلال الحد الزمني، بـ gap لا يتجاوز 1%.
- QA توافق كتابياً على تصنيف non-GxP.

### خارطة الطريق

| المرحلة | المدة المقترحة | المخرجات | بوابة الانتقال |
|---|---|---|---|
| **0. الحسم** | أسبوعان | IP، وجرد البيانات، وQA، وقائمة الحالات المُصدَّقة | إذن واضح |
| **1. MVP: replay وadvisory** | 10 إلى 12 أسبوعاً | الجدول أعلاه | معايير go/no-go |
| **2. Advisory حي** | 3 إلى 4 أشهر | OPC UA وBACnet قراءة فقط في OT DMZ، وإعادة تحسين كل 15 دقيقة (المحرك 4)، وFDD وCUSUM، ومقارنة «اتُّبعت التوصية أم لا» مع M&V | تحقق 3 أشهر من الوفر المقاس مقابل المتوقع |
| **3. Supervisory وStrategic** | 4 إلى 6 أشهر | كتابة setpoints للمرافق غير GMP بعد CSV، وتبديل حالات الـ zones المُصدَّقة، والمحرك 2 الاستراتيجي (محفظة وnet-zero بقيود SBTi V2)، وتصدير Sphera وESRS، وحزمة URS/FS | عميل ثانٍ |
| **4. السوق** | مستمرة | ترخيص سنوي لكل engine ولكل موقع، مع رسوم onboarding. الأهداف: موردو Energize، والـ CMOs، والشركات متعددة الجنسيات في MENA | — |

**التسعير:** لا توجد أسعار منشورة للمحسِّنات الصناعية. المرجع الوحيد المتاح دفاتر الكربون: Microsoft من 4,000 دولار شهرياً، وWatershed حتى أكثر من 100 ألف دولار سنوياً. يُحدَّد السعر بعد إثبات الوفر بـ replay.

### مكوّنات مفتوحة المصدر لإعادة الاستخدام

| المكوّن | الوظيفة | الترخيص | التحقق |
|---|---|---|---|
| **HiGHS** | LP وMIP (الافتراضي في SciPy وMATLAB) | MIT | مُتحقق ([Wikipedia](https://en.wikipedia.org/wiki/HiGHS_optimization_solver)) |
| **Pyomo** | لغة نمذجة | BSD | مُتحقق ([GitHub](https://github.com/Pyomo/pyomo)) |
| **OpenDSM** | Baselines وM&V | Apache-2.0 | مُتحقق ([GitHub](https://github.com/opendsm/opendsm)) |
| **OpenEMS** | تحكم Edge في PV والتخزين والتعريفة | EPL-2.0 للـ Edge والـ Backend، و**AGPL-3.0 للـ UI** (تُستبعد) | مُتحقق ([GitHub](https://github.com/OpenEMS/openems)) |
| **LBNL CO2e Flow / LCAC** | Sankey وتكلفة الخفض | مجاني، الترخيص **[غير مُتحقق]** | ([LBNL](https://industrialdecarb.lbl.gov)) |
| OR-Tools CP-SAT، وCBC، وSCIP | Solvers بديلة. CP-SAT هو نفس محرك مكوك على الأرجح | Apache-2.0 / EPL / Apache-2.0 | **[غير مُتحقق]** |
| linopy، وoemof-solph، وPyPSA | توليد نماذج dispatch | — | **[غير مُتحقق]** |
| DOE MEASUR | مرجع خوارزميات المرافق | مفتوح | **[غير مُتحقق]** |
| BACpypes3، وBAC0، وpymodbus، وasyncua، وopen62541 | الموصِّلات | MIT / LGPL / BSD / LGPL / MPL-2.0 | **[غير مُتحقق]** |
| py-brickschema، وBuildingMOTIF، وXeto | الطبقة الدلالية | — | **[غير مُتحقق]** |
| PsychroLib، وCoolProp، وpvlib | الخصائص الفيزيائية | — | **[غير مُتحقق]** |
| PostgreSQL مع TimescaleDB، وDuckDB | التخزين | — | **[غير مُتحقق]** |

**قاعدة الترخيص:** مكتبات LGPL وMPL مقبولة إذا استُخدمت كمكتبات. أما GPL وAGPL فتُستبعد من أي مكوّن يُوزَّع.

---

## الخلاصة

نقل نمط مكوك إلى المرافق أسهل تقنياً من نقله إلى تخطيط الإنتاج، وأصعب من ناحية الحوكمة. هو أسهل لأن فيزياء المرافق معروفة ومنشورة: منحنيات EIR، وقوانين التشابه، وقواعد الهواء المضغوط. لذلك تصبح «قيود» النموذج معادلات قابلة للمعايرة لا افتراضات تجارية. وهو أصعب لأن أثمن متغيرات القرار في مصنع الأدوية، مثل ACH وsetback والـ RH وحلقة PW، تقع خلف بوابة validation. الميزة الحقيقية إذن ليست الـ solver، بل **تحويل قيود GMP إلى رياضيات صريحة**: حالات مُصدَّقة كمتغيرات ثنائية، وACH وΔP كقيود صلبة، وسعر ظلي يحوّل كل قيد إلى رقم بالجنيه يمكن مناقشته مع QA. لا ماكنزي ولا مكوك ولا Visual MESA يقدمون هذا اليوم.

الاستنتاج الثاني: الـ replay هو المنتج الأول، لا الخطوة التمهيدية. هو يقيس الخسارة التشغيلية بالجنيه، كما في loss bridge ماكنزي، باستخدام محرك مكوك، ومن الملفات الموجودة أصلاً، ودون لمس أي نظام مُصدَّق. وتحولات 2026–2027 تجعل هذا الرقم أكثر قيمة. SBTi V2 يقيس Scope 2 على أساس location-based، فيصبح الخفض الفيزيائي أهم من الشهادات. وGHG Protocol يتجه نحو hourly matching، فتصبح بيانات الساعة أصلاً. وCSRD تفرض assurance يكافئ من يعيد إنتاج كل رقم. البوابات الحرجة إذن ليست تقنية، بل الإذن القانوني (IP)، وQA، والرقمان الناقصان: التعريفة الرسمية، ومعامل شبكة حديث.

---

## ملحق: بنود غير مُتحقق منها وأرقام مؤرخة

| البند | الحالة |
|---|---|
| معامل شبكة مصر: 0.411 و0.483 tCO2/MWh | **مؤرَّخ (IFI، يوليو 2019)**. يُستبدل بقيمة IEA 2026 أو BTR1 |
| التعريفة الصناعية الرسمية ونافذة الذروة | غير متاحة. الأرقام من الصحافة (2026) |
| شمول القرار 36/2026 للشركات الصناعية | غير مؤكد |
| نسبتا «90%» و«4.2%/سنة» كمتطلبات في SBTi V2 | غير مُتحقق |
| عتبات ASHRAE G14 | غير مُتحقق |
| Boiler indirect، وNapier، وProblem Table، وDEA، وقيم IPCC، وIEC 62443 | صيغ قياسية غير مُجلبة من مصدر أولي |
| صياغة الـ MILP التشغيلي أعلاه | صياغتنا وفق بنية unit commitment القياسية (AIChE وRardin وWinston)، وتحتاج تحققاً من الأزمنة على بيانات حقيقية |
| زمن حل HiGHS على حجم الموقع | غير مُقاس. الدليل الوحيد شهادة ممارس على Julia Discourse |
| وحدتا Energy وCarbon عند مكوك | مذكورتان في الكتيّب فقط |
| تقييم مكوك الفعلي، وإغلاق الصفقة بعد due diligence | حسابنا، والإغلاق غير مؤكد |
| تراخيص ونشاط مستودعات GitHub (عدا HiGHS وPyomo وOpenDSM وOpenEMS) | غير مُتحقق |
| نشر ASHRAE 223P النهائي، وAnnex 11 النهائي | غير مؤكد |
| Benchmarks مصانع OSD | غير متاحة علناً |
