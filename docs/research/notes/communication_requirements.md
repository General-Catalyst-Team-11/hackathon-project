# Communication Requirements in the Hospital-to-SNF Transition (Federal + New York)

Scope: who owes what to whom, by when, at the hospital-to-SNF transition. Three parties: Discharging Facility (hospital, "DF"), Receiving Facility (SNF, "RF"), Patient/Caregiver ("PC"). Built for turning into machine-checkable "communication gap" flags. Anything not confirmed from a fetched source is marked [uncertain]. Research date: 2026-12-04.

Method note: eCFR (ecfr.gov) blocked automated fetches (redirect to unblock.federalregister.gov), so federal regulatory text was read from Cornell LII mirrors of the CFR. The CMS SOM Appendix PP F580 PDF could not be text-extracted, so the SOM interpretation of "immediately" is unverified.

## Q1. Discharging facility to receiving facility: required handoff elements (42 CFR 482.43; IMPACT Act TOH measures)

### Takeaway
The hospital CoP requires that "all necessary medical information" about the current illness/treatment, post-discharge goals of care, and treatment preferences go to the SNF at discharge, but it does not enumerate fields (no explicit medication-list, held-med, anticoagulant, code-status, or caregiver-contact fields) and sets no clock beyond "at the time of discharge." The IMPACT Act Transfer of Health Information (TOH) measures in the SNF QRP apply to the SNF's own discharges (SNF to next provider / SNF to patient), not to hospital-to-SNF handoffs; they are useful as a model for a "reconciled medication list sent" flag, not as a hospital obligation.

### Cited Findings
- 482.43 (intro): discharge planning must include "the patient and his or her caregivers/support person(s) as active partners" in post-discharge planning. — [42 CFR 482.43, Cornell LII](https://www.law.cornell.edu/cfr/text/42/482.43)
- 482.43(a): hospital must identify "at an early stage of hospitalization" patients likely to suffer adverse consequences without adequate discharge planning, and evaluate them. — [42 CFR 482.43](https://www.law.cornell.edu/cfr/text/42/482.43)
- 482.43(a)(8): hospital must help patients (and representatives) choose a post-acute provider using quality and resource-use data on HHAs, SNFs, IRFs, LTCHs, relevant to the patient's goals of care and treatment preferences. — [42 CFR 482.43](https://www.law.cornell.edu/cfr/text/42/482.43)
- 482.43(b): "The hospital must discharge the patient, and also transfer or refer the patient where applicable, along with all necessary medical information pertaining to the patient's current course of illness and treatment, post-discharge goals of care, and treatment preferences, at the time of discharge," to post-acute providers/suppliers, facilities, agencies, and outpatient practitioners responsible for follow-up. (Elements: current illness and treatment; goals of care; treatment preferences. Recipients: SNF and the follow-up practitioner/PCP.) — [42 CFR 482.43](https://www.law.cornell.edu/cfr/text/42/482.43) [the phrase "at the time of discharge" is from my knowledge of the 2019 final rule text; the Cornell fetch summarized (b) without quoting that phrase — treat as [uncertain] until checked against eCFR]
- 482.43(c): effective July 1, 2025, hospitals must have written policies/procedures for transferring patients to the appropriate level of care, with annual staff training. — [42 CFR 482.43](https://www.law.cornell.edu/cfr/text/42/482.43)
- 482.43(d)(1)-(2): for eligible patients, discharge plan must include a list of available HHAs/SNFs/IRFs/LTCHs; hospital must inform patient of freedom to choose among participating Medicare providers and respect goals/preferences. — [42 CFR 482.43](https://www.law.cornell.edu/cfr/text/42/482.43)
- SNF QRP measure: "Transfer of Health Information to the Provider–Post-Acute Care (PAC)" (CMS ID S043.01; CMIT #00728, not endorsed; newer CMIT #01698 appears in a CMS quick reference guide). — [SNF QRP Measures page](https://www.cms.gov/Medicare/Quality-Initiatives-Patient-Assessment-Instruments/NursingHomeQualityInits/Skilled-Nursing-Facility-Quality-Reporting-Program/SNF-Quality-Reporting-Program-Measures-and-Technical-Information); [SNF QM Users Manual v5.0](https://www.cms.gov/files/document/snf-qm-calculations-and-reporting-users-manual-v50.pdf); [PAC SNF quick reference guide](https://www.cms.gov/files/document/pac-snf-quickreferenceguide-20240425.pdf)
- MDS item A2121 = "Provision of Current Reconciled Medication List to Subsequent Provider at Discharge"; A2122 = route of transmission. Collected on the SNF's discharge assessment (completed only if A0310H = 1 and discharge destination A2105 = 02-12). — [CMS change table, items effective Oct 1 2020](https://cms.gov/Medicare/Quality-Initiatives-Patient-Assessment-Instruments/NursingHomeQualityInits/Downloads/Change-Table-for-Final-SNF-QRP-Items-Effective-October-1-2020.pdf); [A2121 RAI excerpt](https://clearpolappstorage.blob.core.windows.net/media/docs/user_1/document_25151/A2121%20Provision%20of%20Current%20Reconciled%20Medication%20List%20to%20Subsequent%20Provider%20at%20Discharge.pdf)
- Per RAI Manual coding guidance (as summarized in search results): the facility decides list content guided by regulations; a reconciled list often includes identity, diagnoses, medications, and dose/stop date where relevant; transmission can be by any means (EHR, mail, verbal, other) "at the time of transfer or discharge." [secondary summary; verify in MDS 3.0 RAI Manual Ch. 3 A2121-A2124] — [A2121 RAI excerpt](https://clearpolappstorage.blob.core.windows.net/media/docs/user_1/document_126542/A2121%20Provision%20of%20Current%20Reconciled%20Medication%20List%20to.pdf)
- Measure numerator for TOH-Provider = Medicare Part A stays where the reconciled list was provided to the subsequent provider (A2121 = 1). — [Wisconsin DHS RAI/MDS forum slides, Dec 2024](https://dhs.wisconsin.gov/regulations/nh/rai-mds-forum-slides-20241218.pdf)
- CMS FY2029 SNF QRP deadlines list a CY2027 (Jan 1–Dec 31, 2027) data collection window for the TOH-Provider measure, indicating it remains active. — [SNF QRP deadlines FY2029](https://www.cms.gov/files/document/snf-qrp-datacollectionsubmissiondeadlinesforfy2029-pdf.pdf)
- MAP noted the TOH measures do not specify who should create the medication list. — [MAP 2019 PAC/LTC Final Report](https://mmshub.cms.gov/sites/default/files/MAP-2019-PAC-LTC-Final-Report.pdf)
- Evidence-based handoff contents (Project RED, a hospital discharge RCT): discharge summary transmitted to PCP/accepting clinicians (component 8; 91% sent within 24 hours in trial), discharge medication reconciliation (component 5), after-hospital care plan listing appointments, medication schedule, and pending tests. — [Jack et al. 2009, PMC2738592](https://pmc.ncbi.nlm.nih.gov/articles/PMC2738592)

### Inferences
- No federal rule enumerates the handoff fields the demo wants (med list with change reasons, held meds with resume criteria, anticoagulant stop dates, pending tasks, code status, caregiver contact). The defensible mapping is:
  - Goals of care / treatment preferences / code status / advance directive -> 482.43(b) "goals of care, and treatment preferences" (code status is a reasonable reading, not an explicit field).
  - Medication list with changes, reasons, held meds and resume criteria, anticoagulant stop dates -> "all necessary medical information pertaining to ... current course of illness and treatment" + Project RED reconciliation + the A2121 model ("dose or stop date where relevant"). Label as best-practice, not a named regulatory field.
  - Pending tests/tasks -> Project RED after-hospital plan component (pending tests); not a named CoP field.
  - Caregiver contact -> 482.43 "caregivers/support person(s) as active partners" + NY PHL 2994-ll(1)(a) (discharge plan must include caregiver name and contact; see Q4). In NY this is a statutory field.
- Suggested flag timing: DF->RF packet due "at the time of discharge" (T0 = discharge timestamp). Use a stricter evidence-based target of discharge summary to PCP within 24 h (Project RED).
- The SNF TOH measures mirror the obligation in the reverse direction (SNF discharge out). For a hospital->SNF demo, cite them only as "CMS's own definition of a minimal handoff = current reconciled medication list transmitted at transfer."

### Gaps
- Could not quote the CMS SOM Appendix A interpretive guidance for 482.43 (tags A-0800 ff.), which may list expected handoff content more concretely. [uncertain]
- Exact RAI Manual A2121 definition of "current reconciled medication list" not read verbatim; a CMS March 2024 webinar Q&A references a known A2121 issue not reviewed. — [CMS Mar 2024 SNF APU webinar Q&A](https://www.cms.gov/files/document/2024marchsnf-apu-webinarqa.pdf)
- No hospital-side (IPPS/IQR) TOH measure found; IMPACT Act TOH measures apply to PAC settings only. [uncertain whether any hospital measure exists]

## Q2. Receiving facility (SNF) to patient/family: 483.10(g)(14) notification of changes, 483.15, 483.21 baseline care plan, care conference timing

### Takeaway
The SNF must "immediately" inform the resident, consult the physician, and notify the resident representative on four triggers (injury accident, significant change, need to significantly alter treatment, transfer/discharge decision); must produce a baseline care plan within 48 hours of admission and give the resident/representative a summary; must complete the comprehensive care plan within 7 days of the comprehensive assessment with resident/representative participation; and all information/notices must be in a language and format the resident understands.

### Cited Findings
- 483.10(g)(14)(i): facility "must immediately inform the resident; consult with the resident's physician; and notify, consistent with his or her authority, the resident representative(s)" when there is:
  - (A) an accident involving the resident which results in injury and has the potential for requiring physician intervention;
  - (B) a significant change in physical, mental, or psychosocial status, i.e., "a deterioration in health, mental, or psychosocial status in either life-threatening conditions or clinical complications";
  - (C) a need to alter treatment significantly (discontinue/change existing treatment due to adverse consequences, or commence a new form of treatment);
  - (D) a decision to transfer or discharge the resident per 483.15(c)(1)(ii). — [42 CFR 483.10, Cornell LII](https://www.law.cornell.edu/cfr/text/42/483.10)
- 483.10(g)(14)(ii): when notifying, facility must ensure all pertinent info in 483.15(c)(2) is available and provided to the physician on request. — [42 CFR 483.10](https://www.law.cornell.edu/cfr/text/42/483.10)
- 483.10(g)(14)(iii): "promptly" notify resident and representative of room/roommate change and of changes in resident rights. — [42 CFR 483.10](https://www.law.cornell.edu/cfr/text/42/483.10)
- 483.10(g)(14)(iv): facility must record and periodically update the representative's contact info (mailing address, email, phone). — [42 CFR 483.10](https://www.law.cornell.edu/cfr/text/42/483.10)
- 483.10(g)(3)-(4): information must be provided "in a form and manner the resident can access and understand," including in a language the resident understands; notices orally and in writing "in a format and a language he or she understands." — [42 CFR 483.10](https://www.law.cornell.edu/cfr/text/42/483.10)
- 483.10(g)(2): records access within 24 hours (excluding weekends/holidays); copies within 2 working days. — [42 CFR 483.10](https://www.law.cornell.edu/cfr/text/42/483.10)
- 483.21(a)(1)(i): baseline care plan "developed within 48 hours of a resident's admission," including initial goals from admission orders, physician orders, dietary orders, therapy services, social services, PASARR recommendation. — [42 CFR 483.21](https://www.law.cornell.edu/cfr/text/42/483.21)
- 483.21(a)(3): "The facility must provide the resident and their representative with a summary of the baseline care plan" covering initial goals, summary of medications and dietary instructions, services and treatments, and updates. — [42 CFR 483.21](https://www.law.cornell.edu/cfr/text/42/483.21) [regulation sets no explicit deadline for delivering the summary; see Gaps]
- 483.21(b)(2)(i): comprehensive care plan "Developed within 7 days after completion of the comprehensive assessment"; (b)(2)(ii)(E): resident and representative participate "to the extent practicable," with explanation in the record if not practicable. — [42 CFR 483.21](https://www.law.cornell.edu/cfr/text/42/483.21)
- 483.21(c)(2)(iii): SNF discharge summary must include "Reconciliation of all pre-discharge medications with the resident's post-discharge medications (both prescribed and over-the-counter)." — [42 CFR 483.21](https://www.law.cornell.edu/cfr/text/42/483.21)
- 483.15(c)(3)-(5): before a transfer/discharge, written notice to resident and representative of the reasons "in a language and manner they understand," copy to the State LTC Ombudsman; ≥30 days ahead, or "as soon as practicable" when health/safety is endangered, urgent medical needs, health improved, or resident has been there <30 days (the usual short-stay SNF case). Notice must include reason, effective date, destination, appeal rights and contacts, Ombudsman contact, and P&A agency contacts where applicable. — [42 CFR 483.15, Cornell LII](https://www.law.cornell.edu/cfr/text/42/483.15)
- 483.15(d): bed-hold notice in writing before transfer to hospital and again at the time of transfer. — [42 CFR 483.15](https://www.law.cornell.edu/cfr/text/42/483.15)

### Inferences
- Flag rules (federal):
  - BASELINE_CARE_PLAN_LATE: no baseline care plan by admission + 48 h.
  - BASELINE_SUMMARY_NOT_GIVEN: no documented delivery of baseline summary to resident and representative (no regulatory clock; a demo could use "by 48 h" as a policy target, labeled as policy, not rule).
  - CHANGE_NOTIFICATION_LATE: a (g)(14)(i) trigger event (e.g., new anticoagulant hold due to bleeding = "alter treatment significantly"; fall with injury = accident) without documented resident inform + physician consult + representative notify. Federal text says "immediately"; use a configurable threshold.
  - NOTICE_LANGUAGE_MISMATCH: notice/summary delivered in a language other than the resident's (or representative's) documented preferred language, per 483.10(g)(3)-(4) and 483.15(c)(3).
  - REP_CONTACT_MISSING: representative contact info not on file (483.10(g)(14)(iv)).
- Care conference: federal text ties resident/representative participation to the comprehensive care plan (≤7 days after comprehensive assessment). The comprehensive (admission) MDS assessment itself is due by day 14 of admission under 483.20(b)(2)(i) [from my knowledge; not fetched — uncertain], so an implied care-conference window is ~day 14 + 7 = day 21 at the latest.

### Gaps
- CMS SOM Appendix PP F580 interpretive guidance defining "immediately": commonly cited as "as soon as possible, in the absence of a significant change ... but ought not to exceed 24 hours after a change" [uncertain — could not extract text from the F580 PDF; verify at https://www.cms.gov/medicare/provider-enrollment-and-certification/guidanceforlawsandregulations/downloads/appendix-pp-state-operations-manual.pdf]. A search result also failed to confirm the 24-hour language. — [Tag F580 PDF copy](https://clearpolappstorage.blob.core.windows.net/media/docs/user_1/document_523/Tag_F580.pdf)
- No regulatory deadline found for delivering the baseline care plan summary to the resident/representative.
- New York nursing-home-specific rules (10 NYCRR Part 415, e.g., 415.3 resident rights and 415.11 care planning) were not reviewed. [gap]

## Q3. Discharging facility to patient/caregiver: teach-back for high-risk medications (AHRQ, Project RED, Care Transitions Intervention)

### Takeaway
Teach-back is recommended (AHRQ Health Literacy Universal Precautions Toolkit Tool 5) and is embedded in two RCT-supported discharge interventions (Project RED, Care Transitions Intervention) that reduced post-discharge utilization. None of these sources is a regulation, and none specifies teach-back requirements unique to anticoagulants, insulin, or opioids.

### Cited Findings
- AHRQ: teach-back asks the patient/caregiver to restate key information or actions in their own words; described as evidence-based and promoting engagement, safety, adherence; illustrated with a medication-counseling scenario (dose, timing, side-effect response). — [AHRQ TeamSTEPPS Teach-Back tool](https://www.ahrq.gov/teamstepps-program/curriculum/communication/tools/teachback.html)
- AHRQ Health Literacy Universal Precautions Toolkit, 3rd ed. (AHRQ Pub. 23-0075) includes "Tool 5: Use the Teach-Back Method"; Tool 8 (Brown Bag Medication Review) refers to Tool 5; Tool 16 covers helping patients take medicine correctly. — [AHRQ Toolkit 3rd ed. PDF](https://www.ahrq.gov/sites/default/files/publications2/files/health-literacy-universal-precautions-toolkit-3rd-edition.pdf); [AHRQ Tool 8](https://health.gov/hcq/trainings/pathways/assets/pdfs/AHRQ-Tool8.pdf)
- Project RED RCT (Jack BW et al., Ann Intern Med 2009;150(3):178-187; n=738, 370 intervention vs 368 usual care): hospital utilization (ED + readmission) within 30 days 0.314 vs 0.451 visits/person/month; IRR 0.695 (95% CI 0.515-0.937), P=0.009. ED visits IRR 0.674 (P=0.014). Readmissions alone IRR 0.720 (95% CI 0.445-1.164), P=0.090, not significant. — [PMC2738592](https://pmc.ncbi.nlm.nih.gov/articles/PMC2738592)
- Project RED components: 11 total; discharge advocate reviewed the after-hospital care plan using "teach-back methodology" (component 9); medication reconciliation (component 5; 53% reconciled with ambulatory EMR); after-hospital care plan booklet with appointments, medication schedule, pending tests (83% received); discharge summary to PCP within 24 h (91%); clinical pharmacist phone call 2-4 days post-discharge (reached 62%, median day 4, ≥3 attempts). — [PMC2738592](https://pmc.ncbi.nlm.nih.gov/articles/PMC2738592)
- Care Transitions Intervention RCT (Coleman EA et al., Arch Intern Med 2006): transition coach + personal health record, patient/caregiver self-management training. Readmission 8.3% vs 11.9% at 30 days (P=.048); 16.7% vs 22.5% at 90 days (P=.04); same-condition readmission 5.3% vs 9.8% at 90 days and 8.6% vs 13.9% at 180 days; mean 180-day hospital costs $2,058 vs $2,546. — [PubMed 17000937](https://pubmed.ncbi.nlm.nih.gov/17000937/); [Coleman 2006 PDF](https://caretransitions.org/files/wp-content/uploads/2015/06/39_the-care-transitions-intervention-results-of-a-randomized-controlled-trial.pdf)
- Note on population: Coleman's CTI and Project RED studied patients discharged primarily to home/community settings; their effects on hospital-to-SNF transitions are not established by these trials. [inference from trial designs; Project RED enrolled general medical patients discharged from an urban hospital — uncertain whether SNF discharges were excluded]

### Inferences
- Flag rules (evidence-based, label as "best practice," not regulation):
  - TEACHBACK_MISSING_HIGH_RISK_MED: patient on a new/changed anticoagulant, insulin, or opioid at discharge with no documented teach-back by patient or caregiver before discharge.
  - TEACHBACK_LANGUAGE_MISMATCH: teach-back documented in a language other than the patient/caregiver preferred language, or without a qualified interpreter (ties to Q5).
  - POST_DISCHARGE_CALL_MISSING: no follow-up contact by day 2-4 (Project RED). For SNF-discharged patients, this maps more naturally to SNF-to-family contact.
- High-risk med emphasis (anticoagulants, insulin, opioids) is not stated in the fetched sources; it is well established in medication-safety literature (e.g., ADE surveillance), but not verified here. [uncertain]

### Gaps
- No federal or NY regulation was found requiring teach-back per se.
- Medication-class-specific teach-back evidence (anticoagulants, insulin, opioids) not sourced in this pass.

## Q4. Caregiver identification and instruction: New York CARE Act (PHL Art. 29-CCCC, §§ 2994-hh to 2994-ll) and AARP model

### Takeaway
New York hospitals must offer every patient at least one chance to name a caregiver, record the caregiver in the chart, notify that caregiver of discharge or transfer to another facility once the time can be anticipated, and (for discharge) provide a discharge plan and live/recorded demonstration of after-care tasks as soon as possible and no later than 24 hours before discharge, with language access. The 24-hour instruction clock and caregiver-contact field are the strongest NY-specific timed rules for this demo.

### Cited Findings
- PHL § 2994-jj(1): hospital must give the patient (or legal guardian) "at least one opportunity to identify at least one caregiver" after entry and prior to discharge or transfer to another facility, and explain the purpose. If unconscious/incapacitated, offer after capacity regained (1(a)). If declined, promptly document (1(b)). Record caregiver's relationship, name, telephone number, and address in the medical record (1(c)). Record changes (1(d)). Promptly request written consent to release medical information (1(e)(i)); if consent is declined, hospital need not notify (2994-kk) or instruct (2994-ll) the caregiver (1(e)(ii)). Patient not required to name a caregiver; caregiver not required to perform tasks. — [NY PHL § 2994-JJ](https://www.nysenate.gov/legislation/laws/PBH/2994-JJ)
- PHL § 2994-kk: hospital "shall notify the patient's identified caregiver of the patient's discharge or transfer" to another facility "as soon as the date and time of discharge or transfer can be anticipated prior to the patient's actual discharge." — [NY PHL § 2994-KK](https://www.nysenate.gov/legislation/laws/PBH/2994-KK) (page shows revision dated 2016-04-29)
- PHL § 2994-ll(1): "As soon as possible and not later than twenty-four hours prior to a patient's discharge from a hospital," hospital must consult with the caregiver and patient regarding after-care needs and issue a discharge plan including at minimum: (a) caregiver name and contact information; (b) description of all after-care tasks recommended by the discharging physician; (c) contact info for health care, community resources, and long-term services and supports. — [NY PHL § 2994-LL](https://www.nysenate.gov/legislation/laws/PBH/2994-LL)
- PHL § 2994-ll(2)(a): instruction must include (i) live or recorded demonstration of tasks by an authorized hospital employee, "in accordance with the hospital's requirements to provide language access services under state and federal law"; (ii) opportunity for caregiver and patient to ask questions; (iii) answers "provided in a culturally competent manner" and with language access. (2)(b): instructions documented in the medical record. — [NY PHL § 2994-LL](https://www.nysenate.gov/legislation/laws/PBH/2994-LL)
- Effective date: NY CARE Act effective April 2016 [uncertain — NYSenate page shows a 2016-04-29 revision; the statutory effective date was not seen in fetched text].

### Inferences
- NY flag rules (statutory):
  - CAREGIVER_NOT_OFFERED: no documented opportunity to identify a caregiver (or documented decline) before discharge/transfer.
  - CAREGIVER_FIELDS_INCOMPLETE: caregiver identified but missing relationship, name, phone, or address.
  - CAREGIVER_CONSENT_MISSING: caregiver identified, no documented consent request/result; if declined, suppress kk/ll flags.
  - CAREGIVER_NOT_NOTIFIED_OF_TRANSFER: transfer to SNF with no caregiver notification once discharge time was anticipated (trigger: discharge order or anticipated-discharge timestamp exists, notification timestamp absent or after actual discharge).
  - CAREGIVER_INSTRUCTION_LATE: applies to "discharge" (home) under 2994-ll; the text says "discharge from a hospital," and whether it applies to transfer to an SNF depends on the definitions in § 2994-ii (not read). For hospital-to-SNF, treat 2994-ll as [uncertain applicability]; 2994-jj and 2994-kk explicitly cover "transfer to another facility."
  - If applicable: instruction (discharge plan + demonstration) must occur ≥24 h before discharge, with language access.

### Gaps
- § 2994-ii definitions (after-care, caregiver, discharge, hospital) not retrieved; key to whether 2994-ll applies when the patient goes to an SNF rather than home. [gap]
- AARP Public Policy Institute CARE Act model bill text and state tracker not reviewed in this pass (AARP describes ~40+ states enacting similar laws [uncertain count]).

## Q5. Language access: Section 1557 (2024 rule, 45 CFR 92.201), NY 10 NYCRR 405.7, NYC

### Takeaway
Federally, covered entities (hospitals and SNFs receiving federal funds, including Medicare Part A) must take reasonable steps to provide meaningful access to individuals with limited English proficiency, now explicitly including LEP companions such as a caregiver, using qualified interpreters, generally not family/adult companions or minors, with quality standards for remote (audio/video) interpreting. NY hospitals additionally must provide interpreters within 20 minutes (inpatient/outpatient) or 10 minutes (ED) and designate a language assistance coordinator. A Spanish-preferring caregiver and an English-only SNF with a phone interpreter line can be compliant if the line provides a qualified interpreter and is actually used and documented; using an untrained bilingual staff member or a family member is the gap.

### Cited Findings
- Section 1557 final rule published May 6, 2024 (89 FR 37522), effective July 5, 2024. Proposed 92.201(a) was revised to cover "companions with limited English proficiency." 92.201(f)-(g) were modified because audio/video remote interpreting may not be appropriate in certain circumstances. Notice of availability of language assistance is at 92.11 (compliance within one year of effective date). — [89 FR 37522, govinfo HTML](https://www.govinfo.gov/content/pkg/FR-2024-05-06/html/2024-08711.htm)
- 92.201 (as summarized by search results, not read verbatim): may not rely on a minor child to interpret except as a temporary measure in an emergency involving imminent threat to safety/welfare when no qualified interpreter is immediately available; adult accompanying person may interpret only where the individual requests it, the adult agrees, and reliance is appropriate (documentation recommended by secondary sources); VRI must meet technical/quality standards and users must be trained; qualified interpreter must demonstrate proficiency, self-identification alone is insufficient. — [eCFR 45 CFR 92.201](https://www.ecfr.gov/current/title-45/subtitle-A/subchapter-A/part-92/subpart-C/section-92.201) (not fetched; blocked); [HHS OCR LEP fact sheet](https://www.hhs.gov/civil-rights/for-individuals/section-1557/fs-limited-english-proficiency); [HHS OCR Dear Colleague letter on 1557 language access](https://www.hhs.gov/sites/default/files/ocr-dcl-section-1557-language-access.pdf); [DWT summary](https://www.dwt.com/insights/2024/07/healthcare-providers-prepare-for-section-1557-rule)
- SNF side: 483.10(g)(3)-(4) and 483.15(c)(3) require information and notices in a language the resident (and for 483.15, representative) understands. — [42 CFR 483.10](https://www.law.cornell.edu/cfr/text/42/483.10); [42 CFR 483.15](https://www.law.cornell.edu/cfr/text/42/483.15)
- NY 10 NYCRR 405.7 (hospital patients' rights): interpreters available within 20 minutes for inpatients/outpatients and within 10 minutes in the emergency service; hospital must designate a language assistance coordinator; non-hospital personnel (family/friends) generally may not interpret except when the patient agrees after being offered free hospital interpreter services, with attention to age, competency, confidentiality, conflicts. [search-result summary; regulation text partly garbled in retrieval; verify paragraph letters] — [10 NYCRR 405.7, NYS DOH](https://regs.health.ny.gov/node/46866); [NYLPI Language Access Legal Cheat Sheet 2012](https://www.nylpi.org/images/FE/chain234siteType8/site203/client/Language%20Access%20Legal%20Cheat%20Sheet%20Final%20-%20February%202012.pdf)
- NY CARE Act instruction must follow the hospital's state and federal language-access requirements and be culturally competent. — [NY PHL § 2994-LL](https://www.nysenate.gov/legislation/laws/PBH/2994-LL)
- 2025 NY bills (S6288/A387A) propose amendments to hospital language access; treat as pending, not law. — [S6288A](https://legislation.nysenate.gov/pdf/bills/2025/S6288A)

### Inferences
- Scenario (caregiver prefers Spanish; SNF staff English-only; telephone interpreter line):
  - Federal 1557 covers the caregiver as an LEP companion; the SNF (federally funded) must offer a qualified interpreter for communications with that companion; a vendor phone line staffed by qualified interpreters can satisfy this, provided audio quality is adequate and the modality is appropriate to the conversation. Using an untrained bilingual aide or the patient's minor grandchild would be a gap.
  - SNF notices under 483.15(c)(3) and baseline care plan summaries under 483.21(a)(3) should be in a language the representative understands; for written documents, a translated document or at least oral sight-translation through a qualified interpreter is expected. [whether written translation is mandatory depends on 1557 92.201(c)/(d) and size thresholds — uncertain]
  - 10 NYCRR 405.7's 20-minute clock applies to hospitals (Part 405), not nursing homes (Part 415). The SNF-side NY rule is in Part 415 [not reviewed].
- Flag rules: INTERPRETER_NOT_USED (preferred language ≠ English and a communication event lacks interpreter ID/modality); UNQUALIFIED_INTERPRETER (interpreter type = family/minor/untrained staff without documented consent exception); HOSPITAL_INTERPRETER_DELAY (NY hospital: request-to-interpreter > 20 min inpatient / > 10 min ED).

### Gaps
- Verbatim text of 45 CFR 92.201 and 92.4 "qualified interpreter" definition not fetched (eCFR blocked). [uncertain wording]
- NYC-specific requirements: NYC Local Law 30 (2017) applies to city agencies, not private hospitals/SNFs [uncertain]; NYC Health + Hospitals has its own policy. No NYC rule specific to private SNFs found.
- Current status of the 2024 Section 1557 rule under litigation or 2025-2026 HHS revisions not checked; some gender-identity provisions were enjoined, but language-access provisions are generally understood to be in effect [uncertain].

## Q6. Receiving facility back to discharging facility / PCP: closing the loop (INTERACT, SBAR)

### Takeaway
There is no federal rule requiring the SNF to send confirmation back to the discharging hospital. The SNF's regulatory loop is with the attending physician (483.10(g)(14) "consult with the resident's physician" on significant changes) and, on any transfer out (including back to the hospital), the 483.15(c)(2)(iii) information packet. INTERACT supplies standardized SBAR change-in-condition and acute-care transfer tools; evidence is from QI studies with mixed implementation.

### Cited Findings
- 483.10(g)(14)(i)-(ii): SNF must consult the physician immediately on significant change and make 483.15(c)(2) information available. — [42 CFR 483.10](https://www.law.cornell.edu/cfr/text/42/483.10)
- 483.15(c)(2)(iii): on transfer/discharge (e.g., readmission to hospital), SNF must send at minimum: practitioner contact info; resident representative info including contact; advance directive information; all special instructions or precautions for ongoing care; comprehensive care plan goals; all other necessary information including discharge summary. — [42 CFR 483.15](https://www.law.cornell.edu/cfr/text/42/483.15)
- INTERACT SBAR form (FAU, ©2011) documents change in condition and directs sending a copy with a hospital transfer; INTERACT also includes Acute Care Transfer form, Transfer Checklist, and Stop and Watch early warning tool. — [INTERACT SBAR Form](https://secure.in.gov/health/files/INTERACT_SBAR_Form.pdf); [INTERACT QI Tools](https://secure.in.gov/health/files/INTERACT_QI_Tools.pdf)
- INTERACT is a publicly available QI program to improve identification, evaluation, and management of acute changes in condition; effective implementation has been associated with substantial reductions in hospitalization (review). An Indiana implementation found variable participation and no SNF implemented all tools. A 2024 pragmatic randomized trial in VA Community Living Centers tested INTERACT (results not retrieved). — [PMC3921692](https://pmc.ncbi.nlm.nih.gov/articles/PMC3921692); [IU ScholarWorks Indiana study](https://scholarworks.indianapolis.iu.edu/server/api/core/bitstreams/82c9ee16-22f5-4931-98a8-7e9554cdb04f/content); [PubMed 39630636](https://pubmed.ncbi.nlm.nih.gov/39630636/)
- Hospital side: 482.43(b) requires information to go to "outpatient providers or practitioners responsible for follow-up," i.e., PCP is a required recipient alongside the SNF. Project RED achieved PCP transmission within 24 h for 91%. — [42 CFR 482.43](https://www.law.cornell.edu/cfr/text/42/482.43); [PMC2738592](https://pmc.ncbi.nlm.nih.gov/articles/PMC2738592)

### Inferences
- Loop-closing flags are best labeled "best practice":
  - SNF_RECEIPT_NOT_ACKNOWLEDGED: no SNF acknowledgment of handoff packet / med reconciliation within a policy window (e.g., 24 h of arrival) — policy target, no rule.
  - SNF_MED_DISCREPANCY_UNRESOLVED: SNF admission reconciliation finds discrepancy vs hospital list without documented query to discharging clinician.
  - CHANGE_IN_CONDITION_NO_SBAR: (g)(14) trigger with no SBAR-structured physician communication.
  - PCP_NOT_SENT: hospital discharge summary not sent to PCP (482.43(b)); Project RED target 24 h.

### Gaps
- Ouslander et al. 2011 (JAGS) INTERACT II effect sizes not retrieved [uncertain; commonly cited ~17% reduction in all-cause hospitalizations in engaged facilities — not verified].
- No source found on hospital-to-SNF "warm handoff" phone call requirements in NY.
