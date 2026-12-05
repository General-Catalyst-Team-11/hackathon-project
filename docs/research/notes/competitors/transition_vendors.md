# Vendors selling software for hospital-to-post-acute transitions of care (US, as of December 2026)

Research date: 2026-12-05. Method note for the report writer: most claims below come from web search result summaries of the linked pages; only four pages were read in full (marked "(fetched)"). Two Business Wire pages (Olio, Real Time) and the JMIR review returned 403 or empty content, so those items rest on search snippets. Most product claims are vendor-reported marketing, not independent evidence. "Does NOT do" lines are absence-of-evidence statements from public materials, not confirmed product limits, and are listed under Inferences unless a source says so directly. Anything tagged [uncertain] could not be confirmed.

## Vendor landscape: what each vendor does, who buys, data source, AI, scale

### Takeaway
The market is crowded on referral routing, ADT-based visibility, SNF risk scoring, payer utilization control, and (since 2025) AI referral-packet summarization and voice outreach. Nearly all 2025 to 2026 AI launches summarize documents for one side of the handoff (hospital case manager, SNF admissions, or health plan); none found publicly describes a cross-document medication discrepancy check with source quotes or a family-notification audit.

### Cited Findings

#### Referral and placement

**CarePort (WellSky)**
- Hospital-side referral management plus post-acute intake. In Sept 2025 WellSky launched CarePort Referral Intake (merging the CarePort and Curaspan products) with "WellSky Summarise" AI that scans referral packets and generates summaries in seconds — [HIT Consultant, 2025-09-24](https://hitconsultant.net/2025/09/24/wellsky-launches-ai-powered-referral-intake-solution/)
- March 2, 2026: embedded AI extracts patient, admission and insurance information from eFax, Direct secure messaging and other channels; "over 500 WellSky clients" use CarePort Referral Intake — [Business Wire, 2026-03-02](https://www.businesswire.com/news/home/20260302799514/en/WellSky-Centralizes-Post-Acute-Referral-Intake-With-Intelligent-AI-Integration)
- Jan 2026: SkySense AI workflows in WellSky Enterprise Referral Manager for home health and hospice intake — [Business Wire, 2026-01-27](https://www.businesswire.com/news/home/20260127232204/en/WellSky-Launches-New-AI-Capabilities-to-Automate-and-Scale-Referral-Intake)
- Dec 2025: CarePort Community Referral Network joined the Epic Toolbox; Epic users can send referrals to 130,000+ post-acute and community providers from inside Epic; vendor-cited average provider response time of 24 minutes — [Business Wire, 2025-12-10](https://www.businesswire.com/news/home/20251210760242/en/WellSky-Joins-Epic-Toolbox-to-Improve-Patient-Care-Transitions-and-Coordination-Through-the-Community-Resource-Network); [HIT Consultant, 2025-12-10](https://hitconsultant.net/2025/12/10/streamlining-discharge-wellsky-integrates-130000-providers-directly-into-epic-case-management)
- Aug 20, 2026 (fetched): CareBrief (AI summary that "synthesizes clinical data, prior health encounters, and social determinants from across the broader provider network" for discharge planning and level-of-care placement) and Patient Visibility Pro (post-discharge longitudinal timeline, worklists, task prioritization for high-risk patients). Stated scale: 2,000+ acute hospitals and 120,000 post-acute and community organizations. The article does not mention medications, family or caregiver involvement, or facility quality matching — [HIT Consultant, 2026-08-20](https://hitconsultant.net/2026/08/20/wellsky-launches-carebrief-patient-visibility-pro-careport-care-transitions/)
- Buyer: hospitals and health systems pay for referral management; post-acute providers subscribe to intake. CarePort's own page notes that non-subscribers rely on telephone communication with case managers, "resulting in delayed response times" — [CarePort Referral Management](https://careporthealth.com/?p=6315)

**CarePort Guide (WellSky)**
- Patient-choice tool used by care managers, patients and families to pick post-acute providers; available through Epic's app marketplace — [CarePort Guide](https://careporthealth.com/products/guide/)
- Uses a proprietary CarePort Quality Score for SNFs: five tiers, 10 measures relevant to short-stay populations, calculated with real-time ADT data; WellSky itself argues CMS Five-Star is limited for identifying high-quality short-stay providers — [WellSky Composite Index Calculation Specification](https://info.wellsky.com/rs/596-FKF-634/images/Composite%20Index%20Calculation%20Specification.pdf); [CarePort whitepaper](https://info.wellsky.com/rs/596-FKF-634/images/CarePort_Whitepaper_Towards_Value-Based_Discharge_Planning.pdf)
- Independent critique (Health Affairs Forefront, 2017): choice tools "are often complicated, incomplete, and potentially misleading", and staff are reluctant to share quality rankings for fear of violating patient-choice rules — [Health Affairs Forefront](https://www.healthaffairs.org/content/forefront/helping-patients-make-more-informed-postacute-care-choices)

**Aidin (acquired by LeanTaaS)**
- Hospital-side referral marketplace. LeanTaaS acquired Aidin and is integrating it into iQueue for Inpatient Flow; LeanTaaS states 200+ hospitals across about 20 health systems, 2M+ referrals a year, 21,000+ post-acute providers — [LeanTaaS](https://leantaas.com/aidin/); [Becker's](https://beckershospitalreview.com/healthcare-information-technology/leantaas-acquires-aidin-to-extend-patient-flow-optimization-beyond-the-walls-of-the-hospital); [MobiHealthNews](https://www.mobihealthnews.com/news/leantaas-acquires-aidin-ease-hospital-discharges)
- Emory Healthcare rolled out Aidin across 10 hospitals in June 2025, matching on location, availability and insurance coverage — [HIT Consultant, 2025-06-27](https://hitconsultant.net/2025/06/27/emory-healthcare-deploys-aidin-to-optimize-patient-discharge-outcomes/)
- "Timed auction" model: hospitals post patient needs, matching providers get a response window (typically a few hours), and higher-quality, more responsive providers are surfaced first; Aidin claims 82% of patients choose top-quality providers (up from 30%), with no published method — [Aidin, patient choice](https://www.myaidin.com/patient-choice-in-post-acute-care/); [Aidin, post-acute providers](https://myaidin.com/?p=37)
- Free for post-acute providers to join; the hospital pays [uncertain: stated in a search summary of profile coverage, exact source page not confirmed] — [MobiHealthNews seed-round profile](https://www.mobihealthnews.com/news/discharge-decision-making-software-maker-raises-175m-seed-round)

**Repisodic (acquired by Trella Health, Aug 2025)**
- Hospital discharge automation: EHR-integrated product that automatically matches and presents post-acute options to patients at discharge — [Repisodic Discharge](https://repisodic.com/platform/repisodic-discharge); [Repisodic hospitals](https://repisodic.com/solutions/hospitals-and-health-systems)
- Acquired by Trella Health (post-acute market intelligence and CRM) in Aug 2025; combined company supports 50+ health systems and 1,000+ post-acute organizations; Repisodic said its health system footprint grew almost 200% in 18 months — [HIT Consultant, 2025-08-07](https://hitconsultant.net/2025/08/07/trella-health-acquires-repisodic)
- Repisodic's own critique of legacy tools: case managers "send out referrals to all the post-acute care providers in that area and wait", causing communication gaps with patients, families and providers (competitor's view) — [Repisodic blog](https://www.repisodic.com/blog/patient-care-transitions-and-the-issues-with-legacy-referral-management-systems/)

**Ensocare (now part of ABOUT Healthcare, formerly Central Logic)**
- Central Logic acquired Ensocare in Oct/Nov 2020; products Transition (care placement and referral automation, EHR-integrated), Choice and Respond; curated network of 50,000+ post-acute providers at the time — [Healthcare IT Today, 2020-11-17](https://www.healthcareittoday.com/2020/11/17/central-logic-acquires-ensocare-to-ease-transitions-from-hospital-to-post-acute-care/); [HIT Consultant, 2020-11-17](https://hitconsultant.net/2020/11/17/ma-central-logic-acquires-ensocare)

**Epic (post-acute, Care Everywhere, Payer Platform)**
- Epic markets its own post-acute EHR modules for long-term care, SNF and rehab and positions them around acute-to-post-acute transitions — [Epic post-acute](https://www.epic.com/software/post-acute/)
- Payer Platform is a provider-payer data exchange; Epic cites Mayo Clinic and a statewide plan cutting ADR denials by up to 75% — [Epic payers](https://www.epic.com/software/payers/)
- Epic cognitive computing includes a likelihood-of-discharge model used to prioritize patients likely to need post-acute placement (customer document, May 2026) — [CHS Buffalo, New Epic Tools May 2026](https://medstaff.chsbuffalo.org/wp-content/uploads/2026/04/New-Epic-Tools-May-2026.pdf)
- Epic roadmap items reported by Becker's include "Post-Discharge Call with Agent Factory" and referral scheduling automation; no dates confirmed — [Becker's, 34 new Epic features](https://www.beckershospitalreview.com/healthcare-information-technology/innovation/34-new-epic-features-coming-and-when/)
- For external post-acute referrals, Epic relies on third parties in its Toolbox (WellSky CarePort, Dec 2025) — [Business Wire, 2025-12-10](https://www.businesswire.com/news/home/20251210760242/en/WellSky-Joins-Epic-Toolbox-to-Improve-Patient-Care-Transitions-and-Coordination-Through-the-Community-Resource-Network)
- Older KLAS finding (2017): respondents struggled with Epic's discharge functionality; dated — [HIT Consultant summary](https://hitconsultant.net/?p=39312) [uncertain: URL-to-claim mapping from search summary]

**findhelp**: not researched; social-needs referral, judged out of scope.

#### Post-acute networks and SNF-side systems

**PointClickCare (with Collective Medical and Audacious Inquiry)**
- Dominant SNF EHR plus an acute/payer network. Acquired Collective Medical (Dec 2020) and Audacious Inquiry (intent announced Feb 2022, completed March 2022) — [Business Wire, 2022-02-01](https://www.businesswire.com/news/home/20220201005311/en/PointClickCare-Technologies-Announces-Intent-to-Acquire-Audacious-Inquiry); [Business Wire, 2022-03-15](https://www.businesswire.com/news/home/20220315006305/en/PointClickCare-Technologies-Completes-Acquisition-of-Audacious-Inquiry); a PointClickCare page gives March 2021 for Audacious Inquiry, which conflicts — [PointClickCare](https://pointclickcare.com/resource/innovation/infographics/combined-capabilities-pointclickcare-collective-medical-audacious-inquiry/)
- Scale claims vary by release: 25,000+ LTPAC providers and 1,600+ hospitals in one; "over 30,000 provider organizations" and "every major U.S. health plan" in the March 2026 release — [PointClickCare Discharge Intel release](https://pointclickcare.com/press-releases/pointclickcare-launches-discharge-intel-himss26/)
- March 4, 2026 (fetched): Discharge Intel, an AI product giving health plans clinical intelligence within 24 hours of hospital discharge. Buyer named: health plans. The release does not specify data inputs and does not mention medication reconciliation. Cites a UMMS case study with a 32% reduction in SNF-related readmissions over two years — [PointClickCare, 2026-03-04](https://pointclickcare.com/press-releases/pointclickcare-launches-discharge-intel-himss26/)
- June 2026 (fetched; page dated June 8, 2026, while a Healthcare Dive press-release URL is stamped 2026-07-28): enhancements to PAC Management IQ. "Shared SNF Discharge Assessments" let ACO, hospital and health plan care managers view the same structured discharge assessments SNFs use; "SNF Discharge Planning Insight" uses AI to organize discharge details from SNF notes (follow-up appointments, home health referrals, DME, disposition). Quote: "Today, discharge planning is a black box." This covers the SNF-to-home leg, not the hospital-to-SNF handoff — [PointClickCare](https://pointclickcare.com/press-releases/pointclickcare-introduces-ai-informed-snf-discharge-planning-intelligence); [Healthcare Dive PR](https://www.healthcaredive.com/press-release/20260728-pointclickcare-introduces-ai-informed-snf-discharge-planning-intelligence-1/)
- Partnered with AIDA Healthcare on AI referral management for SNF admissions — [PointClickCare](https://pointclickcare.com/press-releases/pointclickcare-and-aida-healthcare-partner-to-revolutionize-referral-management/)
- A 2026 KLAS Points of Light case study describes organizations replacing manual processes with PAC Management and an AI-driven discharge tool with automated alerts and daily risk scoring across acute, SNF and ambulatory teams — [KLAS, Points of Light 2026](https://klasresearch.com/report/optimizing-care-transitions-with-cross-setting-alignment-and-real-time-data-sharing-points-of-light-2026-case-study-1/4019)

**MatrixCare (ResMed)**
- SNF/LTPAC EHR. Hospital-to-facility exchange through MatrixCare Connect, Exchange Data Manager ("hospital records flow directly into your EHR"), CareCommunity, and a QHIN connection; ReferralConnect for intake — [MatrixCare interoperability](https://matrixcare.com/interoperability/); [MatrixCare referral management](https://matrixcare.com/referral-management); [CareCommunity](https://matrixcare.com/carecommunity)
- AI mostly via partners: ExaCare AI (summarizes referral packets, pushes documents into MatrixCare) and Gabby AI (rehospitalization risk, AI-supported admission recommendations); MatrixCare + Mosai blog on extracting structured data from referral packets — [ExaCare listing](https://www.matrixcare.com/partner-marketplace/exacare-ai/); [Gabby AI listing](https://www.matrixcare.com/partner-marketplace/gabby-ai/); [MatrixCare blog](https://www.matrixcare.com/blog/matrixcare-mosai-operationalize-intelligence-without-disrupting-workflow/)
- Sept 2026: new CEO Jonathan Lujan prioritizing interoperability and AI to cut administrative work — [Home Health Care News, 2026-09](https://homehealthcarenews.com/2026/09/matrixcare-speeds-up-post-acute-strategy-under-new-ceo-jonathan-lujan/)

**Olio**
- Software for value-based care organizations (health systems, ACOs, payers) to co-manage patients with post-acute teams; raised $13M — [Becker's](https://www.beckershospitalreview.com/digital-health/post-acute-care-platform-olio-health-raises-13m/)
- 2026 "next generation" platform: AI-Powered Admissions, Census Management, Discharge Coordination, Olio Insights — [Webull/Business Wire](https://www.webull.com/news/14161508808803328)
- June 2026: SNF operator American Senior Communities standardized all transitions on Olio; April 2026 partnership with AION Biosystems on post-discharge monitoring; census management capability with Ignite Medical Resorts. This shows Olio now also sells to SNF operators — [Business Wire, 2026-06-09](https://www.businesswire.com/news/home/20260609674853/en/American-Senior-Communities-Rejects-Patchwork-of-Tools-and-Instead-Standardizes-All-Transitions-of-Care-with-Olio); [Business Wire, 2026-04-21](https://www.businesswire.com/news/home/20260421663246/en/Olio-and-AION-Biosystems-Partner-to-Close-the-Post-Discharge-Blind-Spot); [Olio](https://www.olio.health/resources/olio-and-ignite-medical-resorts-expand-partnership-with-first-of-a-kind-census-management-capability-for-skilled-nursing-operators)

**Dina (formerly Prepared Health)**
- Chicago, founded 2015, rebranded Feb 2020. SaaS network management and coordination for home-based care, LTSS and supplemental benefits; charges health plans, not home-care providers. Reviews hospital data to recommend post-acute settings — [Chief Healthcare Executive](https://www.chiefhealthcareexecutive.com/view/dina-aims-to-help-hospitals-health-plans-extend-their-reach-into-the-home-)
- Customers and investors: Holy Redeemer Health System, Jefferson Health (COVID-era capacity finder), Bayada; SCAN Group strategic investment Nov 2023; $7M Series A led by Osage — [Dina](https://www.dinacare.com/holy-redeemer-dina-partner-to-connect-health-system-align-post-acute-network); [Healthcare IT Today, 2023-11-14](https://www.healthcareittoday.com/2023/11/14/scan-group-makes-strategic-investment-in-dina/); [MobiHealthNews](https://www.mobihealthnews.com/news/care-coordination-platform-dina-scores-7m-series-funding)

**Real Time Medical Systems**
- "Interventional Analytics" that sits on SNF EHR data to flag clinical change and readmission risk; describes itself as KLAS Rated and HITRUST r2 certified. April 28, 2026: Allina Health deployed Real Time's AI-driven platform in several partner SNFs to coordinate hospital and SNF care — [Allina Health, 2026](https://www.allinahealth.org/about-us/news-releases/2026/real-time-medical-and-allina-health-collaborate); [Business Wire, 2026-04-28](https://www.businesswire.com/news/home/20260428075859/en/Real-Time-Medical-Systems-Allina-Health-Collaborate-to-Better-Coordinate-Hospitals-with-Skilled-Nursing-Facility-Care)

**SAIVA AI**
- Machine-learning platform for SNF/LTC that detects early clinical decline and rehospitalization risk from facility data; sold to long-term and post-acute operators — [MedicalStartups profile](https://www.medicalstartups.org/startup/saiva/); [Skilled Nursing News sponsored piece, 2025-09](https://skillednursingnews.com/2025/09/snn-rethink-from-ai-to-action-how-do-you-improve-patient-care/)
- Funding data is thin and likely stale (CB Insights lists $500K seed) — [CB Insights](https://www.cbinsights.com/company/saiva-ai)

**Bamboo Health (Pings)**
- National ADT event-notification network (Pings). Discharge Summaries add-on launched Nov 2023: gives care coordinators real-time access to summaries including medication lists and follow-up appointments, from in-network or out-of-network facilities via CommonWell/Carequality; explicitly pitched at acute-to-SNF handoffs where manual reports get lost — [Bamboo Health press release, 2023-11-13](https://bamboohealth.com/press-release/bamboo-health-launches-discharge-summaries-to-help-ensure-patients-receive-timely-appropriate-care-after-leaving-the-hospital/); [Bamboo Discharge Summaries](https://bamboohealth.com/solutions/discharge-summaries)
- 2026 sell sheet for "Automated Transitions", which triggers post-discharge workflows from the ADT network — [Bamboo Health sell sheet, 2026-04](https://bamboohealth.com/wp-content/uploads/2026/04/AutomatedTransitions_SellSheet_FINAL.pdf)
- SNF pitch rests on the CMS ADT notification Condition of Participation — [Bamboo white paper](https://bamboohealth.com/white-paper/succeeding-in-a-rapidly-evolving-snf-landscape-with-real-time-notifications)

**Adjacent SNF-admissions AI startups surfaced during research (not on the assigned list)**
- ExaCare AI raised a $30M Series A (Oct 2025), reports 1,500+ facilities, and sells referral-packet review and a documentation agent to SNF operators — [Skilled Nursing News, 2025-10](https://skillednursingnews.com/2025/10/exacare-secures-30m-in-series-a-funding-for-ai-tools-streamlining-nursing-home-admissions/)
- Clinware launched an AI admissions platform with $4.25M (Oct 2025) — [Skilled Nursing News, 2025-10](https://skillednursingnews.com/2025/10/clinware-launches-ai-platform-to-transform-skilled-nursing-and-post-acute-admissions-secures-4-25m-to-speed-placements-and-improve-patient-care/)
- Mosai Forcura won Best in KLAS 2026 for Patient Referral Management & Analytics [uncertain: from a search summary of HIT Consultant's awards roundup] — [HIT Consultant](https://hitconsultant.net/?p=94404)

#### Payer-side post-acute management

**naviHealth (rebranded Optum Home & Community Care in 2024)**
- Manages post-acute utilization for Medicare Advantage plans using the nH Predict algorithm. Estate of Gene B. Lokken v. UnitedHealth Group, No. 0:23-cv-03514 (D. Minn.), filed 2023, alleges nH Predict overrode physician decisions on post-acute coverage — [Healthcare Finance News](https://www.healthcarefinancenews.com/news/class-action-lawsuit-against-unitedhealths-ai-claim-denials-advances?leadId=14947940)
- Feb 2025: most claims dismissed on Medicare Advantage preemption; breach of contract and implied covenant of good faith claims survive — [Becker's Payer](https://www.beckerspayer.com/payer/judge-allows-lawsuit-over-unitedhealth-medicare-advantage-ai-denials-to-move-forward/)
- March 2026: magistrate ordered broad discovery, including pre-2019 records, but denied access to nH Predict source code; cited a 2024 Senate investigation. Optum's position: "Medical necessity determinations are made by qualified physicians following CMS guidance — not AI." — [Becker's](https://www.beckershospitalreview.com/legal/judge-orders-unitedhealth-to-hand-over-broad-discovery-in-ai-coverage-denial-case/); [ArentFox Schiff alert](https://www.afslaw.com/perspectives/alerts/federal-court-orders-broad-discovery-against-uhc-ai-coverage-denial-lawsuit)
- Status at research date: no class certification ruling and no settlement found. A Sept 18, 2026 scheduling order reset expert and briefing deadlines; the May 2026 order pointed to a trial-ready date around Dec 2027 [uncertain on exact deadlines, read from partial text] — [Georgetown litigation tracker, 2026-09-18 order](https://litigationtracker.law.georgetown.edu/wp-content/uploads/2023/11/Estate-of-Gene-B.-Lokken-The-et-al-v.-UnitedHealth-Group-Inc.-et-al_2026.09.18_SCHEDULING-ORDER.pdf); [2026-05-21 order](https://litigationtracker.law.georgetown.edu/wp-content/uploads/2023/11/Estate-of-Gene-B.-Lokken_2026.05.21_SCHEDULING-ORDER.pdf)

**CareCentrix**
- Home-centered and post-acute benefit management for health plans; "over 16 million members", 6,000+ provider locations. Became a private standalone company in Aug 2025 after Sycamore Partners closed its Walgreens Boots Alliance acquisition — [Business Wire, 2025-08-27](https://www.businesswire.com/news/home/20250827874467/en/CareCentrix-to-Operate-As-A-Private-Standalone-Company-Following-Acquisition-By-Sycamore-Partners)

**myNEXUS (now Carelon Medical Benefits Management, Elevance)**
- Acquired by Elevance in 2021; home health and post-acute authorization automation for Medicare Advantage; operates as Carelon Medical Benefits Management since April 1, 2024, product "Post-Acute Complete"; expanded to 15 states — [Becker's Payer](https://www.beckerspayer.com/payer/elevance-health-expands-mynexus-post-acute-care-program-to-15-states/); [Carelon Post-Acute Complete](https://www.carelon.com/capabilities/medical-benefits-management/post-acute-complete)
- Jan 2026: Blue Cross NC reported a Carelon portal system error affecting identification of members requiring prior authorization, and waived the requirement for Medicare members — [Blue Cross NC provider news, 2026](https://www.bcbsnc.com/providers/provider-news/2026/temporary-carelon-portal-issue-for-medicare-members)

#### Medication reconciliation and safety

**DrFirst (MedHx)**
- Medication history aggregation for hospitals with "patented AI" that normalizes sigs and fills gaps; vendor claims up to 80% less data collection time; a Canadian (Southlake) pilot reported 64% time reduction; Hackensack Meridian cited as a customer — [DrFirst MedHx for hospitals](https://www.drfirst.com/products/medhx/medhx-hospitals/); [Healthcare IT News](https://www.healthcareitnews.com/news/hackensack-meridian-scores-big-gains-ai-med-management-tools)

**Surescripts (Medication History for Reconciliation)**
- Delivers deduplicated medication history from PBMs and pharmacies into the EHR workflow; vendor says it improves history completeness by about 30% on average; Sig IQ structures sigs — [Surescripts](https://surescripts.com/node/968); [Surescripts Sig IQ](https://surescripts.com/sig-iq)

**Cureatr (Meds 360)**
- Mobile medication-history tool built on Surescripts feeds showing prescribed and filled medications over 12 months; most recent Cureatr-specific source found is from 2018 — [BioSpace](https://www.biospace.com/cureatr-introduces-meds-360-revolutionary-app-that-helps-solve-healthcare-s-528b-medication-management-problem)

**MedAware**
- ML outlier detection for prescribing errors, embedded in EHRs; hospital-side (Ballad Health 2024; tested at Brigham and Women's and Mass General; validated at Sheba) — [MobiHealthNews](https://www.mobihealthnews.com/news/medaware-ballad-health-partner-personalized-risk-monitoring-acute-care-patients); [Becker's](https://www.beckershospitalreview.com/healthcare-information-technology/digital-health/brigham-and-women-s-mass-general-test-ai-driven-patient-safety-platform/); [Healthcare IT News](https://www.healthcareitnews.com/news/sheba-medical-center-validates-machine-learning-based-meds-decision-support-tech)

**FDB (First Databank)**
- March 31, 2026: general availability of FDB MedProof MCP, a Model Context Protocol server grounding AI agents in FDB drug knowledge; reconciliation ("assembling an accurate list of a patient's current medications") listed as a use case. FDB also demonstrated an EHR-integrated "FDB Medication Reconciliation" solution at HIMSS26 and previewed VerifyAssist for pharmacist order verification. This is infrastructure for other builders, sold to EHR and health IT developers — [HIT Consultant, 2026-04-03](https://hitconsultant.net/2026/04/03/fdb-medproof-mcp-launch-model-context-protocol-ai-medication/); [HLTH, 2026-04-07](https://hlth.com/insights/news/fdb-launches-medproof-mcp-to-ground-ai-agents-in-clinical-drug-knowledge-2026-04-07)

**LLM-based medication reconciliation**
- FeelBetter (ML, not described as LLM) expanded polypharmacy risk management into long-term care with Americare (120+ communities); health-system customers include Atlantic Health and Mass General Brigham — [Fierce Healthcare](https://www.fiercehealthcare.com/health-tech/americare-taps-feelbetter-tackle-polypharmacy-risks-patients-long-term-care)
- AMREC: research prototype using fine-tuned Llama-3.1-8B for voice-based reconciliation; preprint June 2025, not a product — [Sciety](https://sciety.org/articles/activity/10.1101/2025.06.16.25329719)
- A 2026 JMIR scoping review covers AI-based automation for medication reconciliation (content not retrievable) — [JMIR 2026](https://www.jmir.org/2026/1/e86760/PDF)

#### AI care-transition startups and voice agents

**Laguna Health**
- Conversational AI for care managers on hospital-to-home transitions; $15M Series A May 2023, about $21.6M total; customers are health plans, TPAs, care-management BPOs and some IDNs — [Axios, 2023-05-16](https://www.axios.com/pro/health-tech-deals/2023/05/16/laguna-health-raises-15-m-series-a-acute-care-transitions); [Crunchbase](https://crunchbase.com/organization/laguna-health)
- Acquired by Elligint Health (care and utilization management technology) [uncertain: date not confirmed; from search summary] — [HIT Consultant](https://hitconsultant.net/?p=98639)

**Memora Health (Commure)**
- Acquired by Commure on Dec 20, 2024 (all-stock per Axios). AI text-based patient outreach, reminders and triage of patient-reported concerns to care teams; 50+ organizations including Mayo Clinic, Penn Medicine, Intermountain at the time; Fierce later noted Edward-Elmhurst is no longer a customer and CEO Manav Sevak left — [Commure](https://www.commure.com/press-releases/commure-acquires-memora-health-to-improve-intelligent-care-navigation); [Fierce Healthcare](https://www.fiercehealthcare.com/finance/commure-acquires-patient-navigation-platform-memora-health)

**Cadence**
- Remote monitoring and chronic care with AI agents, delivered with health systems; $100M Series C June 23, 2026 led by Spark Capital; 20+ health systems, 100,000+ patients. STAT reports its RPM billing model has drawn scrutiny from the HHS watchdog and insurers including UnitedHealthcare — [Business Wire, 2026-06-23](https://www.businesswire.com/news/home/20260623072271/en/Cadence-Raises-100M-Series-C); [STAT, 2026-06-23](https://www.statnews.com/2026/06/23/cadence-100-million-raise-automate-chronic-care-ai/)

**Infinitus**
- Voice AI for calls to payers and PBMs (benefit verification, prior auth); $51.5M Series C (a16z), $102.9M total, round dated Oct 2024 — [MobiHealthNews](https://www.mobihealthnews.com/news/infinitus-systems-secures-515m-automating-healthcare-calls)

**Assort Health**
- Voice AI agents for patient phone calls (scheduling, intake, triage, follow-up) for specialty practices; $120M Series C led by Menlo at $1.2B valuation, June 2026 — [Fierce Healthcare](https://www.fiercehealthcare.com/ai-and-machine-learning/assort-health-scores-120m-series-c-scale-voice-ai-agent-platform-healthcare); [HIT Consultant, 2026-06-24](https://hitconsultant.net/2026/06/24/assort-health-raises-120-million-series-c-menlo/)

**Hello Patient**
- Voice and text AI agents for practice patient communication; Series A reported as $22.5M (Fierce) or $20M at $100M valuation (TechCrunch); 100,000+ calls and 300,000 conversations in under a year — [Fierce Healthcare](https://www.fiercehealthcare.com/health-tech/hello-patient-secures-225m-investors-bet-ai-voice-agent-growth)

**Ellipsis Health (Sage)**
- "AI Care Manager" doing phone and text outreach: medication adherence, assessments, enrollment, post-discharge follow-up. $45M Series A (Salesforce, Khosla, CVS Health Ventures). April 14, 2026 HealthEdge partnership automates post-discharge check-ins for payers; acquired Kouper Health (care navigation for health systems); available on Salesforce AppExchange for transition-of-care assessments — [Fierce Healthcare](https://www.fiercehealthcare.com/ai-and-machine-learning/ellipsis-health-banks-45m-ai-care-manager-backed-salesforce-khosla-ventures); [HealthEdge](https://healthedge.com/resources/press-releases/healthedge-partners-with-ellipsis-health-to-scale-care-management-through-ai-powered-virtual-nursing); [MobiHealthNews](https://www.mobihealthnews.com/news/ellipsis-health-acquires-kouper-health)

**Qventus**
- Hospital-side inpatient solution embedded in the EHR; ML predicts discharge date and disposition and automates discharge-planning steps. OhioHealth reported $1.7M savings — [Qventus](https://www.qventus.com/company/newsroom/qventus-launches-its-3rd-generation-inpatient-solution-to-optimize-hospital-discharge-planning-and-automate-care-planning-fully-embedded-into-ehr-workflows/); [HIT Consultant, 2024-07-25](https://hitconsultant.net/2024/07/25/ohiohealth-invests-in-ai-to-automate-discharge-planning-reduce-excess-patient-stays-external)

**Xsolis (Dragonfly)**
- Dragonfly Navigate launched Aug 5, 2025: predicts discharge date and disposition early in the encounter and creates automated tasks for predicted conflicts; first pilot at West Tennessee Healthcare. Xsolis's base is utilization management and payer-provider medical necessity scoring — [HIT Consultant, 2025-08-05](https://hitconsultant.net/2025/08/05/xsolis-launches-dragonfly-navigate-ai-solution-to-optimize-hospital-length-of-stay); [Xsolis Navigate](https://xsolis.com/solutions/navigate/)

**Ambience Healthcare**
- May 29, 2026: chart-aware inpatient suite with a one-click Discharge Summary built from the whole stay (optionally enriched with a recorded discharge conversation) and a Hospital Stay Summary for handoffs; summaries "linked to source documentation". Vendor claims its discharge summaries resolved 91% of information gaps missed by standard documentation across four health systems (unverified) — [Business Wire, 2026-05-29](https://www.businesswire.com/news/home/20260529276104/en/); [Ambience blog](https://www.ambiencehealthcare.com/blog/ambience-healthcare-expands-chart-aware-intelligence-to-full-inpatient-workflow)
- June 23, 2026: Nursing Suite with shift handoff report and barriers to discharge; Nov 17, 2026: Rounding Assistant and Discharge Readiness — [Business Wire, 2026-06-23](https://businesswire.com/news/home/20260623636774/en/Ambience-Healthcare-Introduces-Nursing-Suite-to-Extend-System-of-Intelligence-Across-Inpatient-Nursing); [Ambience inpatient](https://ambiencehealthcare.com/inpatient)

**Abridge**
- June 2026 platform: inpatient pre-round notes drawing on ED documentation, nursing assessments, labs and imaging; nursing documentation from bedside conversation; scored 94.3 in KLAS's first nursing AI report (per Abridge). No dedicated discharge-summary product found — [Abridge](https://www.abridge.com/press-release/patient-centered-clinician-intelligence-platform-keynote); [Abridge on KLAS nursing AI report, 2026-10-10](https://www.abridge.com/reports/klas-highlights-abridge-in-first-nursing-ai-report)

### Inferences
- "Does NOT do" by vendor, based on absence in public materials: CarePort/Aidin/Repisodic/Ensocare route referrals and track responses but do not appear to check the clinical content of the handoff after placement. PointClickCare's 2026 AI summarizes for health plans (Discharge Intel) and for the SNF-to-home leg (PAC Management IQ), not hospital-to-SNF medication checking. Bamboo ships the discharge summary and medication list but does not describe comparing it to SNF orders. Real Time and SAIVA score risk from SNF data after admission. naviHealth, CareCentrix and Carelon control authorization and length of stay for payers; they are not care-quality or family-communication tools. DrFirst, Surescripts and Cureatr build a pre-admission medication history from fill data; they do not describe three-way comparison of hospital list, discharge summary and SNF orders. MedAware and FDB check orders against drug knowledge or statistical norms, not against the prior setting's intent. Voice-agent startups (Assort, Hello Patient, Infinitus, Ellipsis, Memora) target patients at home, practices or payers, not SNF-bound patients or their families during transfer. Qventus and Xsolis stop at the hospital door. Ambience and Abridge improve the discharge document but do not follow it to the receiving facility.
- Consolidation is strong: Aidin into LeanTaaS, Repisodic into Trella, Ensocare into ABOUT, Collective and Audacious Inquiry into PointClickCare, Memora into Commure, Laguna into Elligint, Kouper into Ellipsis. Standalone transition startups tend to be absorbed by flow, CRM or payer platforms.
- The 2025 to 2026 AI wave is concentrated on the SNF admissions desk (packet summarization: WellSky, ExaCare, Clinware, AIDA, Mosai) because that is where revenue (census) is at stake.

### Gaps
- Dina: no 2025 or 2026 news found; current status unknown.
- SAIVA AI: no current funding, customer names or scale found.
- Cureatr: no source newer than 2018 found; current product status unknown [uncertain].
- Qventus: no 2026-specific announcements found. Olio and Real Time press releases could not be fetched in full (403), so details on data sources and pricing are missing.
- Infinitus and Hello Patient: no evidence found of a post-discharge product.
- Epic: no UGM 2026 announcement specific to post-acute or SNF found; whether Epic has a native post-acute referral network is unconfirmed.
- Pricing for almost all vendors is not public.

## Which vendors compare medication lists across the hospital, discharge summary and SNF orders and flag discrepancies with source quotes?

### Takeaway
None found. Several vendors hold one or two of the three documents, and Ambience links summary statements back to source documentation, but no vendor's public material describes a three-way reconciliation across hospital medication list, discharge summary and SNF admission orders with quoted evidence.

### Cited Findings
- Bamboo Health Discharge Summaries deliver the summary, including medication lists, to the receiving coordinator; no comparison step is described — [Bamboo Health](https://bamboohealth.com/press-release/bamboo-health-launches-discharge-summaries-to-help-ensure-patients-receive-timely-appropriate-care-after-leaving-the-hospital/)
- PointClickCare Discharge Intel release (fetched) does not mention medication reconciliation or specify data inputs; a search summary described it as focused on "medication changes after hospital discharge", which the release text did not confirm [uncertain] — [PointClickCare](https://pointclickcare.com/press-releases/pointclickcare-launches-discharge-intel-himss26/)
- DrFirst and Surescripts reconcile against pharmacy and PBM fill history inside the EHR, a hospital-admission and ambulatory workflow — [DrFirst](https://drfirst.com/medication-history-reconciliation); [Surescripts](https://surescripts.com/node/968)
- FDB MedProof MCP gives AI agents drug knowledge for reconciliation use cases across Epic, athenahealth, eClinicalWorks, MEDITECH and Oracle Health; SNF EHRs are not named — [HIT Consultant, 2026-04-03](https://hitconsultant.net/2026/04/03/fdb-medproof-mcp-launch-model-context-protocol-ai-medication/)
- Ambience says its inpatient summaries are linked to source documentation — [Ambience inpatient](https://ambiencehealthcare.com/inpatient)
- FeelBetter addresses polypharmacy risk in long-term care (ML risk stratification) — [Fierce Healthcare](https://www.fiercehealthcare.com/health-tech/americare-taps-feelbetter-tackle-polypharmacy-risks-patients-long-term-care)
- The closest LLM reconciliation work found is a research prototype (AMREC), not a product — [Sciety](https://sciety.org/articles/activity/10.1101/2025.06.16.25329719)
- Problem size signal: a Duke transition-of-care program summary reports 80% of patients lacked medication review at discharge and 34% had discrepancies (secondary summary, check the original) — [Duke Institute for Health Innovation](https://dihi.org/?p=8442)

### Inferences
- Cross-setting medication discrepancy detection with source quotes looks like open space. The barrier is data access (SNF orders live in PointClickCare or MatrixCare), so PointClickCare is the incumbent best positioned to build it, and a startup would need document upload or an EHR partner path.
- FDB MedProof MCP could be a building block for drug normalization and interaction grounding, not a competitor.

### Gaps
- Could not read the JMIR 2026 scoping review, so the count of deployed LLM reconciliation systems is unknown.
- Did not check consultant-pharmacist vendors (for example Omnicare or PharMerica admission reviews) or SNF pharmacy software, which perform admission medication regimen review as a service.

## Which vendors monitor communication to the family or caregiver, or enforce notification duties?

### Takeaway
No vendor found monitors or audits family and caregiver notification around a hospital-to-SNF transfer. Existing notification products are ADT alerts to providers and payers, and patient-facing outreach to patients at home.

### Cited Findings
- The CARE Act (in 40+ states and territories) requires hospitals to record a family caregiver, notify them before discharge, and instruct them; New York's version includes attempting to notify the caregiver of transfer to another facility — [AARP](https://www.aarp.org/pri/initiatives/healthcare-professionals/care-act/); [NYS CARE Act Hospital Toolkit](https://nextstepincare.org/Provider_Home/NYS_CARE_Act_Hospital_Toolkit)
- A 2017 Pennsylvania hospital survey found caregiver designation available in 63.6% of hospitals and discharge notification in 45.5%; authors called implementation "a work in progress" — [PMC7844420](https://pmc.ncbi.nlm.nih.gov/articles/PMC7844420)
- Tooling precedent is thin and old: AARP and GetWellNetwork (2019) added caregiver designation features; CipherHealth published CARE Act guidance — [Healthcare Dive PR, 2019](https://www.healthcaredive.com/press-release/20190213-aarp-and-getwellnetwork-team-up-to-help-hospitals-better-prepare-caregivers); [Becker's](https://www.beckershospitalreview.com/patient-experience/cipherhealth-outlines-what-the-care-act-means-for-hospitals/)
- Bamboo Pings and PointClickCare notify providers and plans of ADT events, not families — [Bamboo Health](https://bamboohealth.com/what-we-do/); [PointClickCare](https://pointclickcare.com/press-releases/pointclickcare-launches-discharge-intel-himss26/)
- WellSky's Aug 2026 CareBrief and Patient Visibility Pro coverage does not mention family or caregiver involvement (fetched) — [HIT Consultant](https://hitconsultant.net/2026/08/20/wellsky-launches-carebrief-patient-visibility-pro-careport-care-transitions/)
- Ellipsis Sage and Memora contact patients after discharge by phone or text — [Fierce Healthcare](https://www.fiercehealthcare.com/ai-and-machine-learning/ellipsis-health-banks-45m-ai-care-manager-backed-salesforce-khosla-ventures); [Commure](https://www.commure.com/press-releases/commure-acquires-memora-health-to-improve-intelligent-care-navigation)
- Repisodic notes legacy referral workflows create communication gaps "between the hospital, patients, families, and post-acute care providers" — [Repisodic blog](https://www.repisodic.com/blog/patient-care-transitions-and-the-issues-with-legacy-referral-management-systems/)

### Inferences
- Family-notification monitoring and proof of compliance with CARE Act style duties appears unserved; no buyer currently has a budget line named for it, which is both the opportunity and the sales risk.

### Gaps
- Did not verify SNF-side family engagement apps or patient-experience vendors (for example GetWell, CipherHealth current features); they may log family contact after admission.
- Did not confirm federal SNF notification rules or current state CARE Act counts as of 2026.

## Which vendors assess facility fit beyond star ratings (RN staffing, discharge to community, capabilities, language)?

### Takeaway
CarePort Guide and Aidin both rank facilities on outcomes and responsiveness beyond CMS stars, and Repisodic and Trella match on capabilities, but none publicly shows patient-specific fit using RN staffing, discharge-to-community rate and language together, and the methods are proprietary.

### Cited Findings
- CarePort Quality Score: five tiers, 10 short-stay measures, real-time ADT data; WellSky argues providers should be chosen on readmission rates, ED use, functional gain and discharge-to-community rates — [WellSky Composite Index spec](https://info.wellsky.com/rs/596-FKF-634/images/Composite%20Index%20Calculation%20Specification.pdf); [CarePort whitepaper](https://info.wellsky.com/rs/596-FKF-634/images/CarePort_Whitepaper_Towards_Value-Based_Discharge_Planning.pdf)
- Aidin ranks on outcomes and referral responsiveness and reports response-time and acceptance-rate metrics to health systems; measure list unpublished — [Aidin](https://www.myaidin.com/patient-choice-in-post-acute-care/); [Aidin ProHealth Care story](https://www.myaidin.com/success-stories/prohealth-care/)
- Aidin and Emory match on location, availability and insurance — [HIT Consultant](https://hitconsultant.net/2025/06/27/emory-healthcare-deploys-aidin-to-optimize-patient-discharge-outcomes/)
- Trella plus Repisodic aim to give visibility into "referrals, patient acuity, and provider capabilities" — [HIT Consultant](https://hitconsultant.net/2025/08/07/trella-health-acquires-repisodic)
- Dina recommends the appropriate post-acute setting from hospital data for plans — [Chief Healthcare Executive](https://www.chiefhealthcareexecutive.com/view/dina-aims-to-help-hospitals-health-plans-extend-their-reach-into-the-home-)
- CMS publishes SNF QRP measures including Discharge to Community, usable as public inputs — [CMS SNF QRP public reporting](https://www.cms.gov/medicare/quality/snf-quality-reporting-program/public-reporting)
- Health Affairs: choice tools are "complicated, incomplete, and potentially misleading" and staff hesitate to share rankings because of patient-choice regulations — [Health Affairs Forefront](https://www.healthaffairs.org/content/forefront/helping-patients-make-more-informed-postacute-care-choices)

### Inferences
- A transparent, patient-specific fit explanation using public CMS data (RN hours, discharge to community, capabilities, language) is a differentiable feature, but it competes directly with features embedded in the incumbents' referral workflow, and patient-choice rules constrain how strongly a hospital can steer.

### Gaps
- No evidence found on whether any vendor uses PBJ RN staffing data or language capability in matching.
- CarePort Guide sources are mostly 2013 to 2018; current feature set unverified.

## Which vendors provide a shared view across discharging and receiving facilities, and who pays for it?

### Takeaway
Shared views exist, paid for mainly by the hospital/health system, ACO or health plan, with the SNF usually joining free or paying for intake tools: PointClickCare PAC Management (hospitals, ACOs, plans), Olio (value-based organizations, now also SNF operators), Real Time (health systems and SNFs), Dina (plans), Bamboo (providers and plans), and WellSky CarePort (hospitals, plus post-acute subscribers).

### Cited Findings
- PointClickCare "Shared SNF Discharge Assessments" let ACO, hospital and plan care managers see the SNF's own structured assessments; target buyers are care management teams at ACOs, hospitals and health plans (fetched) — [PointClickCare](https://pointclickcare.com/press-releases/pointclickcare-introduces-ai-informed-snf-discharge-planning-intelligence)
- PointClickCare says its network connects hospitals to post-acute, acute and ED encounters "regardless of EHR"; UMMS reported a 32% reduction in SNF-related readmissions over two years — [PointClickCare](https://pointclickcare.com/press-releases/pointclickcare-launches-discharge-intel-himss26/)
- Olio enables value-based care organizations to co-manage patients with post-acute teams; SNF operator American Senior Communities standardized on it in June 2026 — [Becker's](https://www.beckershospitalreview.com/digital-health/post-acute-care-platform-olio-health-raises-13m/); [Business Wire](https://www.businesswire.com/news/home/20260609674853/en/American-Senior-Communities-Rejects-Patchwork-of-Tools-and-Instead-Standardizes-All-Transitions-of-Care-with-Olio)
- Real Time and Allina Health (April 2026): health system deploys the platform inside partner SNFs — [Allina Health](https://www.allinahealth.org/about-us/news-releases/2026/real-time-medical-and-allina-health-collaborate)
- Dina charges health plans, not home-based providers — [Chief Healthcare Executive](https://www.chiefhealthcareexecutive.com/view/dina-aims-to-help-hospitals-health-plans-extend-their-reach-into-the-home-)
- WellSky Patient Visibility Pro extends hospital case-management visibility past discharge across 2,000+ hospitals and 120,000 post-acute organizations — [HIT Consultant](https://hitconsultant.net/2026/08/20/wellsky-launches-carebrief-patient-visibility-pro-careport-care-transitions/)
- MatrixCare offers hospital record exchange into the SNF EHR via Connect, Exchange Data Manager and a QHIN — [MatrixCare](https://matrixcare.com/interoperability/)
- KLAS Points of Light 2026 documents PAC Management plus an AI discharge tool improving coordination across acute, SNF and ambulatory teams — [KLAS](https://klasresearch.com/report/optimizing-care-transitions-with-cross-setting-alignment-and-real-time-data-sharing-points-of-light-2026-case-study-1/4019)

### Inferences
- The paying party is whoever bears readmission or total-cost risk (ACO, MA plan, health system under value-based contracts). SNFs pay when the tool fills beds (intake AI). A product whose benefit is safety at the handoff must be sold to a risk-bearing buyer or framed as readmission and liability reduction.
- Existing shared views are census, risk and status views. None found shows the handoff's content integrity (what was sent, what was received, what changed).

### Gaps
- Pricing models (per bed, per discharge, PMPM) not public.
- Whether families can see any of these shared views: no evidence found.

## Where do published reviews, KLAS reports or user complaints say these tools fall short?

### Takeaway
Independent critique is sparse and mostly dated; the firmest documented problems are payer algorithm denials (nH Predict litigation), persistent discharge delays driven by authorization and SNF response time, misleading or underused quality-choice tools, and RPM billing scrutiny. No independent 2026 KLAS text on referral tools was accessible.

### Cited Findings
- nH Predict: surviving contract claims, broad discovery ordered March 2026, 2024 Senate investigation cited by the court; no certification ruling or settlement found as of the Sept 2026 scheduling order — [Becker's](https://www.beckershospitalreview.com/legal/judge-orders-unitedhealth-to-hand-over-broad-discovery-in-ai-coverage-denial-case/); [Georgetown litigation tracker](https://litigationtracker.law.georgetown.edu/wp-content/uploads/2023/11/Estate-of-Gene-B.-Lokken-The-et-al-v.-UnitedHealth-Group-Inc.-et-al_2026.09.18_SCHEDULING-ORDER.pdf)
- HFMA: discharges to post-acute facilities continue to be hampered by delays — [HFMA](https://www.hfma.org/operations-management/new-data-suggest-hospital-operational-logjams-havent-ceased/)
- Common delay causes include insurance authorization, SNF approval response time and engaging providers — [HIT Consultant, 2024-09-09](https://hitconsultant.net/2024/09/09/3-ways-post-acute-placement-solutions-improve-transitions-of-care/)
- Referral "blasting" to every nearby provider and waiting, with resulting communication gaps (competitor's characterization of legacy tools) — [Repisodic blog](https://www.repisodic.com/blog/patient-care-transitions-and-the-issues-with-legacy-referral-management-systems/)
- CarePort admits non-subscribing post-acute providers fall back to phone, delaying responses — [CarePort](https://careporthealth.com/?p=6315)
- Health Affairs: quality-choice tools are complicated, incomplete, potentially misleading; staff avoid sharing rankings — [Health Affairs Forefront](https://www.healthaffairs.org/content/forefront/helping-patients-make-more-informed-postacute-care-choices)
- KLAS 2017: users struggled with Epic's discharge functionality (dated) [uncertain on URL mapping] — [HIT Consultant](https://hitconsultant.net/?p=39312)
- Carelon (myNEXUS) portal error in Jan 2026 misidentified members needing prior authorization — [Blue Cross NC](https://www.bcbsnc.com/providers/provider-news/2026/temporary-carelon-portal-issue-for-medicare-members)
- Cadence's RPM billing model under scrutiny from the HHS watchdog and insurers — [STAT, 2026-06-23](https://www.statnews.com/2026/06/23/cadence-100-million-raise-automate-chronic-care-ai/)
- Memora lost at least one named customer and its CEO after acquisition — [Fierce Healthcare](https://www.fiercehealthcare.com/finance/commure-acquires-patient-navigation-platform-memora-health)
- PointClickCare's own framing of the unmet need: "Today, discharge planning is a black box." — [PointClickCare](https://pointclickcare.com/press-releases/pointclickcare-introduces-ai-informed-snf-discharge-planning-intelligence)
- KLAS has a "Transition of Care 2022" report and a Post-Acute Care Patient Analytics comparison category (paywalled, contents not read) — [KLAS Transition of Care 2022](https://klasresearch.com/report/transition-of-care-2022/1898); [KLAS category](https://klasresearch.com/compare/post-acute-care-patient-analytics/477)

### Inferences
- Shortfalls cluster in three places: speed (authorization and SNF response), trust (payer algorithms, opaque quality rankings), and content (nobody checks that what arrives matches what was sent). The first two have many vendors; the third has none found.
- Vendor outcome numbers (24-minute response time, 50% staff time reduction, 82% choosing top-quality providers, 91% of information gaps resolved) are self-reported and should not be repeated as independent evidence.

### Gaps
- No independent, peer-reviewed or survey evidence found on case manager or SNF user dissatisfaction with CarePort, Aidin or PointClickCare; KLAS premium report text was not accessible.
- No G2, Reddit or forum complaint mining was done.
- STAT's original nH Predict investigation articles were not retrieved directly; coverage here relies on Becker's, Healthcare Finance News, a law-firm alert and docket PDFs.
