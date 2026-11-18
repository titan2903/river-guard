# Prior art and comparable systems: IoT + Edge AI mine-water monitoring with automated discharge control (RIVER-GUARD novelty check)

## Q1. Systems that automatically divert, hold or stop discharge when effluent goes out of limits (incl. commercial vendors)

### Takeaway
Automatically closing a valve or stopping a pump on out-of-limit turbidity or pH is established, commercially sold practice, including at quarry/mine discharge points. RIVER-GUARD's basic "gate closes when limits are exceeded" function is not new. What it can claim is how it combines the layers.

### Cited Findings
- Atlantic Pumps / EnviroHub / Senteos (UK) describe quarry dewatering systems that log turbidity, pH and flow in real time, alert on soft limits, and "automatically stop pumps or close valves when limits are at risk of being exceeded". They use shut-off valves and pumps that default to off. — [Atlantic Pumps blog](https://atlanticpumps.co.uk/blogs/managing-turbidity-in-quarry-dewatering/)
- Cemex quarry case study: a floating monitoring unit measures turbidity at the lagoon discharge point and feeds a solar-powered control module (CM02) that operates the discharge valve. Telemetry goes to the Senteos platform. Soft limits trigger alerts before the hard limit closes the valve, and flow stops within seconds of a turbidity trigger. — [Atlantic Pumps case study](https://atlanticpumps.co.uk/case-study/automated-dewatering-turbidity/)
- Puget Sound Refinery effluent plant manual has a divert table: pH < 6.0 or > 10.0 means full divert to surge tanks; TSS > 50 mg/L means partial divert; COD > 400 mg/L means full divert. — [WA Ecology document](https://apps.ecology.wa.gov/paris/DownloadDocument.aspx?id=224785)
- Municipal reclaimed-water plant (WA, 2023): pump P-10 automatically sends effluent to an off-spec pond on low chlorine residual or high turbidity. — [WA Ecology cross-connection report](https://apps.ecology.wa.gov/paris/DownloadDocument.aspx?id=478066)
- Park USA / NW Pipe sell three-way diverter and spill-diversion systems. Their control panels take pH, level, temperature and leak inputs and actuate a diverter valve to a containment tank. — [Park USA](https://jobs.parkusa.com/index.php/products/stormwater/sw-drainage/diversionsvalves); [NWPX Park](https://www.nwpxpark.com/products/diverter-systems/)
- GreenSmart automatic diverter valves (2"–12") integrate with PLC/SCADA/BMS. — [GreenSmart](https://greensmartsc.com/greensmart-solutions/6-to-12-inch-diverter-valves/)
- Sediment pond pH control at power plants (NRG): outfall limits 6.0/9.0, controller aims for soft limits 6.5/8.0. This mirrors RIVER-GUARD's internal margin of 6.3–8.7. — [POWER magazine](https://www.powermag.com/sediment-pond-effluent-ph-control/)
- Mine AMD high-density-sludge plants: clarifier overflow turbidity/pH outside limits shuts down plant feed. At Leadville (USBR), the automatic mode shuts down safely and in order when readings are out of range. — [ASRS / Murdock](https://www.asrs.us/wp-content/uploads/2021/09/0241-Murdock.pdf)
- Mt Todd mine (Australia) water management plan: an automated pH-driven lime dosing system on the site telemetry network, with real-time pH/EC used to manage offsite discharges. — [Mt Todd MMP 2016](https://www.mttodd.com.au/uploads/4/7/0/5/47056705/2016_mt_todd_mmp_-_water_management_section.pdf)

### Inferences
- The project should cite at least one real automatic-shutoff precedent, for example EnviroHub/Cemex, so it does not appear to claim the gate concept itself.
- The soft-limit/hard-limit pattern (alert first, then close) is industry practice. RIVER-GUARD's 3 s confirmation and 60 s normal-before-reopen hysteresis fit this pattern and could add an explicit "soft limit alert" tier.

### Gaps
- No vendor documentation found for an automated discharge gate on an Indonesian coal-mine compliance pond (KPL). Indonesian sites appear to monitor only (SPARING) rather than actuate (see Q2).
- Did not find the Endress+Hauser, Hach or Xylem product pages for a "divert on alarm" controller. These vendors sell analyzers and controllers with relay outputs, but this was not verified here.

## Q2. IoT mine-water / AMD monitoring papers 2018–2026 (Indonesia and global), any with automated actuation; verification of Bo et al. (2022)

### Takeaway
Bo et al. (2022) exists and matches the citation. It covers wireless multi-sensor mine-water quality and quantity monitoring with Isolation Forest anomaly detection, but has no discharge actuation. In Indonesia, coal-mine wastewater monitoring is mandated (SPARING: pH, TSS, flow) and many vendors sell it, but it is monitoring and reporting only. The academic IoT papers found are monitoring prototypes (ESP32 + pH/TDS) with no actuation.

### Cited Findings
- **Verified:** Lei Bo, Yang Liu, Zihang Zhang, Dongxu Zhu, Yiying Wang, "Research on an Online Monitoring System for Efficient and Accurate Monitoring of Mine Water", *IEEE Access* 10, 18743–18756, 2022, DOI 10.1109/ACCESS.2022.3151244, CC BY 4.0. — [Crossref record](https://api.crossref.org/works/10.1109/ACCESS.2022.3151244)
- Abstract (summarized): a wireless IoT system built on multi-sensor network theory that monitors mine water quality and quantity with simple wiring and strong expandability. It proposes Isolation-Forest-based detection of abnormal data from faulty sensors, and reports stable, fast transmission. No automatic gate or valve control is mentioned. — [Semantic Scholar](https://api.semanticscholar.org/graph/v1/paper/DOI:10.1109/ACCESS.2022.3151244?fields=title,abstract,authors,year)
- A review of underground-mine IoT describes Bo et al.'s platform as using pH, level, suspended solids and conductivity sensors. — [ResearchGate review](https://www.researchgate.net/publication/370113529_Recent_Advancements_in_IoT_Implementation_for_Environmental_Safety_and_Production_Monitoring_in_Underground_Mines)
- Indonesian SPARING (Permen LHK P.93/2018 and P.80/2019): continuous, online, automatic wastewater monitoring with hourly reporting per parameter. The coal-mining parameters are pH, TSS and flow. — [Permen LHK PDF](https://ppkl.menlhk.go.id/website/filebox/885/200306144608Permen%20LHK%20tentang%20SPARING.pdf); [Wimatic](https://wimatic.com/services/sparing-klhk/); [SUCOFINDO](https://www.sucofindo.co.id/layanan-jasa/sistem-pemantauan-kualitas-air-limbah-secara-terus-menerus-dan-dalam-jaringan-sparing/)
- SPARING providers: SUCOFINDO, tekMIRA (ESDM, with a dashboard for pH, TSS and water level), Mertani, Wimatic, Lautan Air Indonesia (PureNet, which lists coal mining), Fortuna Argatech (Geovos), Bizmark. — [tekMIRA leaflet](https://nas.tekmira.esdm.go.id/share.cgi/Leaflet%20Sparing%202021.pdf?ep=&fid=c8fe8e323fe74cc5928a2a3240bf4b30&open=normal&ssid=c8fe8e323fe74cc5928a2a3240bf4b30); [Mertani](https://www.mertani.co.id/sparing); [Lautan Air](https://www.lautanairindonesia.com/technology/sparing-purenet/); [sparing.co.id](https://sparing.co.id/services/)
- Indonesian paper (JOECY): an ESP32 IoT system monitoring pH (E-201C) and TDS in ex-mine water and settling ponds, motivated by AMD. Monitoring and dashboard only. — [JOECY](https://joecy.org/index.php/joecy/article/download/9415/7509)
- GEOMINING-ALERT: a colorimetric strip plus mobile app with AI color analysis for pH/Fe in coal-mining AMD, used for participatory mapping. No sensors or actuation. — [ResearchGate](https://www.researchgate.net/publication/400267113_GEOMINING-ALERT_Smart_monitoring_of_acid_mine_drainage_based_on_colorimetric_strip_integrated_mobile-app_for_participatory_mapping_towards_SDGs_2030)
- India (Amrita): IoT pollution monitoring for coal mining/quarrying with a pH sensor. — [Amrita](https://www.amrita.edu/publication/detection-analysis-and-real-time-monitoring-of-pollution-levels-in-coal-mining-and-quarrying-industry/)

### Inferences
- The proposal can position RIVER-GUARD as "SPARING monitors and reports; RIVER-GUARD acts at the outlet." That framing is supported by the sources above.
- Bo et al. is a fair citation for "online mine water monitoring + anomaly detection." The project should not imply that Bo et al. includes actuation.
- SPARING's mandated set (pH, TSS, flow) matches RIVER-GUARD's core sensors, which is a good compliance alignment point.

### Gaps
- Did not confirm the Kepmen LH 113/2003 coal-mine effluent limits (pH 6–9, TSS 400 mg/L) or the origin of the 227 NTU threshold. These were not searched here.
- No Indonesian peer-reviewed paper with automated actuation on a coal-mine KPL outlet was found. The Garuda/SINTA search was not exhaustive.

## Q3. Verification of Toh-arlim et al. (2026), JITEKI

### Takeaway
The paper exists and describes an ESP32 jar-test rig with MQTT and Three.js 3D web visualization. **Citation details need correcting:** the article page gives DOI 10.26555/jiteki.v12i1.32077 and pages 46–61, not the 32245 / pp. 31–45 that one search summary gave.

### Cited Findings
- Muhaimin Toh Arlim, Sritrusta Sukaridhoto, M. Udin Harun Al Rasyid, Evianita Dewi Fajrianti, Faris Saifullah, Wahyu Nur Hidayat (PENS), "Development of an Automated Jar Testing System Based on the Internet of Things (IoT) with 3D Web Visualization", *JITEKI* 12(1), March 2026. The page lists "46–6`1" (a typo for 46–61), DOI 10.26555/jiteki.v12i1.32077, and a publication date of 2026-07-01. — [JITEKI article page](https://journal.uad.ac.id/index.php/JITEKI/article/view/32077); [Issue page](https://journal.uad.ac.id/index.php/JITEKI/issue/view/1290)
- Content: ESP32 with closed-loop DC stirring motor control (encoder, 0–100 RPM), SEN0189 turbidity, TDS and pH-4502C sensors. MQTT publishes to the cloud and Three.js renders the 3D view with sub-1.5 s sync. Reported MAE: 0.15 NTU, 5.33 ppm TDS, 0.04 pH. Best alum dose was 70 mg/L, giving 90.15% turbidity removal. No Edge AI, and the coagulant dosing is not automated. — [JITEKI article page](https://journal.uad.ac.id/index.php/JITEKI/article/view/32077)
- Conflict: a search-engine summary reported DOI 10.26555/jiteki.v12i1.32245, pp. 31–45. This was not confirmed by the journal page, and doi.org returned 404 for 32245. — [doi.org/…32245 (404)](https://doi.org/10.26555/jiteki.v12i1.32245)

### Inferences
- It is a good precedent for "MQTT + Three.js 3D web dashboard for water treatment in Indonesia" and supports RIVER-GUARD's claim that this visualization piece already exists separately.
- The proposal's reference list should use DOI 10.26555/jiteki.v12i1.32077 and pp. 46–61, after checking against the PDF.

### Gaps
- Did not open the PDF to confirm the final page range. The landing page has a typo.

## Q4. Edge AI / anomaly detection for water-quality sensors (drift, fouling, redundant pH, ONNX/TinyML)

### Takeaway
ML sensor-fault detection (bias, drift, stuck, spike) for pH and other WWTP sensors is well studied, as is drift detection in redundant pH pairs. TinyML water-quality classifiers on ESP32 also exist. RIVER-GUARD's L2 (multivariate anomaly + pH sensor health) builds on established methods. No ONNX-specific mine-water deployment was found.

### Cited Findings
- Fouling mostly causes drift and bias faults in DO, pH and MLSS sensors. A deep-dropout NN (MC-DDNN) detects incipient faults on the BSM2 benchmark. — [Springer SN Appl. Sci. 2020](https://link.springer.com/article/10.1007/s42452-020-03910-9)
- RF/ANN/LSTM/KNN/SVM compared on bias, drift, precision degradation, spike and stuck faults. RF reached 96.5% accuracy for pH sensors. The excerpt mentions hydroponics despite the wastewater title (flag). — [ScienceDirect ESWA 2024](https://www.sciencedirect.com/science/article/abs/pii/S0957417424026721)
- Redundant-sensor drift detection and remaining-time prediction using a pH dataset (Ohmura et al.). Limitation: it cannot detect drift when both sensors drift identically (common-cause). — [MDPI Sensors 22(12):4649, 2022](https://www.mdpi.com/1424-8220/22/12/4649)
- Isolation Forest, LOF, OCSVM and autoencoders compared for DO sensor anomaly detection in WWTPs. — [Sensors (PMC10575448)](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10575448/)
- Yokogawa: glass-membrane fouling reduces sensitivity, and diaphragm deposits cause drift. — [Yokogawa pH/ORP handbook](https://web-material3.yokogawa.com/TI12B00A20-01E_3.pdf)
- A self-cleaning (photocatalytic) HORIBA pH electrode at a WWTP gave over 41,000 readings with deviation below about 0.08 pH. — [ACTA IMEKO 2026](https://acta.imeko.org/index.php/acta-imeko/article/download/2299/3216)
- Review: classical ML anomaly methods in wastewater often have false-alarm rates above 2.5%. — [UWL review](https://repository.uwl.ac.uk/id/eprint/14041/1/Application%20of%20AI-based%20techniques%20for%20anomaly%20management%20in%20wastewater_BehzadianK_accessible.pdf)
- An ESP32 water-quality system with on-device TinyML (TFLite Micro) classifies impurity events without the cloud, reporting 99.28% accuracy. — [Scientific Reports 2026](https://www.nature.com/articles/s41598-026-37287-3)
- TinyML Isolation Forest on ESP32: trains in 1.2–6.4 s and detects in under 16 ms with 80 KB RAM (industrial pumps). — [Sensors 23(4):2344 (PMC9962960)](https://pmc.ncbi.nlm.nih.gov/articles/PMC9962960/)

### Inferences
- Best practice to adopt: label the fault types explicitly (bias, drift, stuck, spike, precision degradation) in the pH sensor-health model and in the virtual sensor fault injectors.
- Redundant pH electrodes would help L2, but the common-cause drift limitation should be acknowledged. Pair redundancy with periodic buffer/grab-sample checks.
- A false-alarm rate above 2.5% matters for a close-only AI: false alarms cost availability (unnecessary closures), not safety. The proposal should report the false-close rate.

### Gaps
- No paper found that deploys ONNX Runtime specifically for mine-water anomaly detection. Not searched exhaustively.

## Q5. Camera/computer vision for water color, turbidity, iron precipitate, and staff-gauge level

### Takeaway
Camera water-level reading (staff-gauge detection or segmentation) is mature, with millimetre-to-centimetre accuracy reported. Smartphone/camera turbidity estimation exists but degrades at high turbidity. No study was found that estimates AMD iron-precipitate "orange index" directly from images of the water, so this piece is the least backed by literature.

### Cited Findings
- Staff-gauge reading: YOLOv5s gauge detection plus waterline projection plus scale-character detection. — [Sensors (PMC9147151)](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9147151/)
- SSD-based gauge detection with photogrammetry. — [Measurement (ScienceDirect)](https://www.sciencedirect.com/science/article/abs/pii/S0263224121009726)
- Computer vision staff-gauge system on a V-IoT device, tested on over a year of images. — [Inventions 6(4):79, 2021](https://doi.org/10.3390/inventions6040079)
- EdgeSAM prompt segmentation for staff gauges. — [J. Hydrology 2025](https://www.sciencedirect.com/science/article/abs/pii/S0022169425020645)
- SegNet with a virtual gauge: RMSE 0.013–0.066 m, r = 0.998 against the gauge station. — [Heliyon 2024 (PMC10881344)](https://pmc.ncbi.nlm.nih.gov/articles/PMC10881344/)
- Smartphone turbidity: one model kept comparable error across phones below 10 NTU but increasingly underestimated above that. — [arXiv 2610.03412](https://arxiv.org/html/2610.03412v1)
- Smartphone drinking-water turbidity calibrated on formazine and kaolin. — [IWA AQUA 2024](https://iwaponline.com/aqua/article/73/6/1277/101194/Estimating-drinking-water-turbidity-using-images)
- The G/R color ratio from smartphone photos tracks turbidity, transparency and phosphorus in reservoirs. — [MDPI Appl. Sci. 2025](https://www.mdpi.com/2076-3417/15/23/12370)
- Review: colorimetry/ML suit low turbidity, while light scattering is needed at high turbidity. — [T&F review 2025](https://www.tandfonline.com/doi/full/10.1080/21622515.2025.2593442)
- AMD water turns reddish from iron hydroxide precipitation (GEOMINING-ALERT context). — [ResearchGate](https://www.researchgate.net/publication/400267113_GEOMINING-ALERT_Smart_monitoring_of_acid_mine_drainage_based_on_colorimetric_strip_integrated_mobile-app_for_participatory_mapping_towards_SDGs_2030)

### Inferences
- The camera turbidity estimate is weakest near RIVER-GUARD's threshold (227 NTU, far above 10 NTU). The camera should stay a supplementary close-only signal, never a replacement for the turbidity sensor, which matches the current design.
- The "orange index" should be presented as a heuristic indicator (for example an R/G or hue ratio) with no claim of quantitative Fe accuracy.

### Gaps
- No peer-reviewed image-based Fe(III)/ochre estimation in AMD found. Suggested follow-up searches: "ochre RGB", "yellow boy image", UAV AMD remote sensing.

## Q6. Safety design: is "AI may only add reasons to close, never open" consistent with IEC 61508/61511?

### Takeaway
Yes, broadly. IEC 61511 requires independence between the SIS and the BPCS, and current guidance treats AI/ML as advisory, outside the safety function's authority unless it has been fully lifecycle-assessed. A one-way, close-only AI input on top of an independent rule interlock and fail-safe is consistent with that spirit. But a real SIF would need L0/L1 implemented independently of the AI host (separate logic solver/hardwired), and a student prototype cannot claim a SIL.

### Cited Findings
- IEC 61511 requires the SIS to be independent of the BPCS so that BPCS faults do not compromise SIS integrity and common-cause failures are avoided. Physical separation is one means of achieving this, not the only one. — [IEC 61511 (Wikipedia)](https://en.wikipedia.org/wiki/IEC_61511); [Tagsight BPCS/SIS](https://tagsight.io/learn/what-is-bpcs)
- Vendor explainer: separation from the BPCS, hardwired trips where possible, and read-only SIS status to the BPCS/historian with no BPCS write path. Clause numbers come from a secondary source and should be verified. — [Tagsight IEC 61511 for I&C](https://tagsight.io/blog/iec-61511-for-ic-engineers)
- 61508 Association guidance on demonstrating independence in integrated BPCS/SIS architectures. — [61508.org 2023](https://61508.org/wp-content/uploads/2023/11/Intro-Combined-BPCS-SIS-V2_.pdf)
- Practitioner view: analytics that writes into the safety path must be assessed against independence. An adaptive component cannot claim "proven in use". — [yuji.co.in](https://yuji.co.in/ai-in-safety-instrumented-systems/)
- 2026 papers propose AI as an advisory/diagnostic layer, with the certified SIS keeping authority and read-only access enforced. These are ResearchGate preprints of modest authority. — [ResearchGate 416249504](https://www.researchgate.net/publication/416249504_Artificial_Intelligence-Driven_Predictive_Maintenance_for_Legacy_Safety_Instrumented_Systems_A_Reliability-Centered_Framework_for_IEC_61511_Compliance)

### Inferences
- The "OR-to-close, never-AND-to-open" voting means AI failure modes can only cause spurious trips. This is the right asymmetry for a de-energize-to-safe design.
- Best practices to adopt in the write-up: (1) state that L0/L1 must run on hardware or a logic solver independent of the AI host in a real deployment; (2) define the safe state (gate closed) and how it behaves on loss of power (for example a spring-return or fail-close actuator); (3) report the spurious-trip rate; (4) avoid SIL claims.
- One nuance: closing the outlet raises pond level, so overtopping becomes the competing hazard. The level-based override or emergency spillway logic should be stated. This was not verified against the project code.

### Gaps
- The standard's text was not accessed, and no IEC clause specific to AI/ML was found. The "advisory only" stance is an interpretation of the general independence requirements.

## Q7. Digital twin / 3D visualization of water treatment plants

### Takeaway
Browser-based Three.js digital twins of water and wastewater plants with live MQTT/SCADA data already exist as open-source, commercial and academic work. RIVER-GUARD's 3D scene is a known component, consistent with its own integration-only claim.

### Cited Findings
- InHaus Team: an open-source (MIT) Three.js/WebGL WWTP digital twin with real-time SCADA telemetry. — [GitHub](https://github.com/Inhaus-Developer-Team/water-treatment-plant-simulation)
- j03rul4nd/digital-twin-water: a browser Three.js starter kit with MQTT ingestion, rule checks and anomaly detection that highlights 3D meshes on violations. This is very close architecturally to RIVER-GUARD's dashboard. — [DeepWiki](https://deepwiki.com/j03rul4nd/digital-twin-water)
- Commercial: IoTServa (a Three.js live tank/plant twin), DeuSens for Acciona (a modified Three.js engine for web 3D plants with live IoT), and SUEZ digital twin (SCADA/IoT integration). — [IoTServa](https://iotserva.com/digital-twin.php); [DeuSens](https://deusens.com/en/portfolio/acciona-3D-web-plants); [SUEZ](https://www.suez.com/en/water/water-conservation/water-plants/digital-twin)
- Academic: a microservices digital twin for WTPs with BIM, and an MDPI review of water-sector digital twins (Strongford WWTP integrating over 60,000 metrics). — [ResearchGate](https://www.researchgate.net/publication/378627457_Digital_Twin_Platform_for_Water_Treatment_Plants_Using_Microservices_Architecture); [MDPI Water 17(20):2957, 2025](https://www.mdpi.com/2073-4441/17/20/2957)

### Inferences
- The proposal should avoid calling the 3D scene a "digital twin" unless it is driven by a process model. "3D synoptic / visualization" is more defensible.

### Gaps
- None critical.

## Overall judgement on the integration-novelty claim

### Takeaway
The claim "each component exists separately; not claimed as first system" is accurate and well supported. Every layer has precedent: automatic shutoff (EnviroHub/Cemex), mandated monitoring (SPARING), anomaly detection (Bo et al., WWTP fault-detection literature), camera level reading, and Three.js/MQTT dashboards (Toh Arlim et al., open-source twins). No single source found combines a fail-safe watchdog, a rule interlock and a close-only Edge AI layer (sensor health + camera) at a coal-mine compliance pond outlet. That combination is a defensible, modest integration contribution.

### Cited Findings
- See the sources in Q1–Q7.

### Inferences
- Recommended additions to the proposal: cite EnviroHub/Cemex as the commercial automatic-shutoff precedent; cite SPARING as the monitoring-only baseline; correct the Toh Arlim DOI and pages; add the soft-limit alert tier; report false-close and spurious-trip rates; state L0/L1 independence from the AI host and the fail-close actuator assumption; and treat the orange index as a qualitative heuristic.

### Gaps
- A "none found" result is not proof of absence. Patent databases (for example Google Patents for "discharge gate" with "anomaly detection" and "mine water") were not searched.
