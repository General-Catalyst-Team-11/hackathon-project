# Clinician review: 4 test patient stays (DRAFTS)

**Everything here is synthetic and was drafted by Claude for your review. Nothing is clinical guidance.** Each patient has `patient_record.json` (the notes and medication lists) and `expected_findings.json` (the answer key). Please check that each story is plausible, that the planted errors are real errors, and that the "must not flag" items really are intended. Edit the files directly or write answers under each question.

**Medication engine on these drafts:** caught 11 of 11 across all 5 patients (demo patient included), 0 false flags. Caveat: Claude wrote both the engine and these cases, so this is a consistency check, not independent proof. Your edits make it real.

## Decisions that affect every patient

1. **Severity scale:** is "high" enough for giving enoxaparin to a patient with heparin-induced thrombocytopenia (SYN-004), or do we add "critical"?
2. **Two different blood thinners at once** (dabigatran plus enoxaparin): label it "interaction" (current) or "duplication"?
3. **Worsening patient:** SYN-002 is getting worse on SNF day 4 (weight up 2.5 kg, oxygen 89% on exertion). Our tiers have no "send back to hospital" outcome. Acceptable for the demo if we name it as a limit?

## Clinician answers, Dec 4, 2026 (reconciled with `docs/clinical_rules.md`)

1. **Severity scale:** no "critical" level. Enoxaparin with documented heparin-induced thrombocytopenia (SYN-004) stays **high**, the top of the 4-level scale.
2. **Two different anticoagulants:** keep **"interaction"**.
3. **Worsening patient:** no "return to hospital" outcome; named as a demo limit. SYN-002 stays Tier 1 on day 4.
4. **Tier answer keys checked against the rules table:**
   - SYN-002: Tier 1 at both stages (lives alone, nephew phone only, so G-1 keeps the Tier 1 setting). Agrees.
   - SYN-003: Tier 1 at both stages. Agrees after adding the respiratory trigger to T1-c (new continuous oxygen, or SpO2 85% or less on exertion).
   - SYN-004: Tier 1 at discharge (T1-a now covers moderate assist of 1). **Day 4 changed to Tier 2** (minimal assist, on an anticoagulant), blocked by the communication gap F5; the son's ability to supervise is named as missing.
   - SYN-005: Tier 1 at both stages (assist of 2, stage III ulcer). Agrees.
5. **Severities:** every medication, communication and facility severity in the 4 answer keys matches the rules table and the engine output.
6. **Still open:** the per-patient plausibility questions below (doses, prophylaxis choices, antibiotic courses) are not yet answered. Answer them before quoting these cases on stage.

## SYN-002: Walter Brandt (synthetic), 68M, Ridgewood, Queens, NY (ZIP 11385)

**Episode:** Acute decompensated heart failure. Planned facility: Queens Boulevard Extended Care Facility (CCN 335791); admitted to: Queens Boulevard Extended Care Facility (CCN 335791).

| Id | Area | Type | Concerns | Severity | What we planted |
| --- | --- | --- | --- | --- | --- |
| F1 | medication | omission | furosemide | high | The hospital replaced hydrochlorothiazide with furosemide 40 mg by mouth daily. |
| F2 | monitoring | tier | tier 1 | info | Tier 1: licensed nurse assessment at least every 12 hours, in a SNF. |
| F3 | monitoring | tier | tier 1 | info | Stays Tier 1 on day 4, with escalation. |
| F4 | monitoring (communication) | communication_gap | CG-1, patient | medium | The 2.5 kg weight gain on day 3 was not reported to the provider and has not been discussed with the patient or his nephew. |

**Must not flag (intended changes):**
- N1, hydrochlorothiazide: Hydrochlorothiazide was held on admission and stopped at discharge, documented as replaced by furosemide.
- N2, furosemide: Furosemide moved from IV in hospital to the same dose by mouth at discharge.

**Questions for you:**
1. Is furosemide 40 mg by mouth daily a plausible discharge dose after 40 mg IV twice daily (a large effective reduction given oral bioavailability)?
2. With LVEF 50% (HFpEF), would a reviewer expect an SGLT2 inhibitor or spironolactone at discharge, and would their absence read as a second, unplanted omission?
3. Is sequential compression devices alone a plausible VTE prophylaxis choice for this inpatient? Pharmacologic prophylaxis was left out to avoid an aspirin plus heparin interaction flag.
4. Is Tier 1 the right day 4 call, or does a 2.8 kg gain with exertional SpO2 89% warrant return to hospital?
5. Severity: is high right for F1 and medium for F4, given the weight gain went unreported to the provider for a day?

Your answers:


## SYN-003: Frank Kowalski (synthetic), 72M, Greenpoint, Brooklyn, NY (ZIP 11222)

**Episode:** COPD exacerbation with right lower lobe pneumonia and acute on chronic hypercapnic respiratory failure. Planned facility: Bedford Center for Nursing and Rehabilitation (CCN 335626); admitted to: Regal Heights Rehabilitation and Health Care Cente (CCN 335820).

| Id | Area | Type | Concerns | Severity | What we planted |
| --- | --- | --- | --- | --- | --- |
| F1 | medication | duration | prednisone | medium | The hospital set a 5-day prednisone course ending 2026-11-16. |
| F2 | medication | omission | apixaban | high | Apixaban was held for the bronchoscopy biopsy. |
| F3 | facility | fit | Bedford Center for Nursing and Rehabilitation (CCN 335626) | high | The patient leaves the hospital on new continuous oxygen and needs respiratory therapy for airway clearance and inhaler technique. |
| F4 | monitoring | tier | tier 1 | info | Tier 1: licensed nurse assessment at least every 12 hours. |
| F5 | monitoring | tier | tier 1 | info | Still Tier 1 on day 4. |

**Must not flag (intended changes):**
- N1, azithromycin: Azithromycin was stopped after a completed 5-day course, documented in the discharge summary.
- N2, ceftriaxone: Ceftriaxone was stopped after a completed 5-day course, documented.
- N3, methylprednisolone: Methylprednisolone was a single documented ED dose before oral prednisone started.

**Questions for you:**
1. Is prednisone 40 mg daily for 5 days with no taper, after one ED dose of methylprednisolone 125 mg IV, the right regimen for this COPD exacerbation, and is medium the right severity for 2 or more extra days given his restlessness and glucose of 214?
2. Is holding apixaban about 48 hours before and 48 hours after an endobronchial biopsy plausible, and is apixaban 5 mg twice daily (not 2.5 mg) right for a 72-year-old man whose weight and creatinine are not documented?
3. Do you agree with Tier 1 on day 4 rather than Tier 2, given he desaturates to 86% with exertion but is improving?
4. Is Regal Heights a reasonable admitted facility given its discharge-to-community rate is worse than national and it has no memory care unit (synthetic), for a patient with advanced dementia?
5. Does a 5-day ceftriaxone plus azithromycin course for pneumonia with a COPD exacerbation read as complete and intended, so azithromycin should not be flagged?

Your answers:


## SYN-004: Irina Sokolova (synthetic), 72F, Brighton Beach, Brooklyn, NY

**Episode:** New small left internal capsule ischemic stroke with right-sided weakness and mild dysarthria. Planned facility: The Chateau At Brooklyn Rehabilitation and Nursing (CCN 335290); admitted to: The Chateau At Brooklyn Rehabilitation and Nursing (CCN 335290).

| Id | Area | Type | Concerns | Severity | What we planted |
| --- | --- | --- | --- | --- | --- |
| F1 | medication | allergy_conflict | enoxaparin | high | Highest-severity test case. |
| F2 | medication | interaction | dabigatran, enoxaparin | high | Seed type: duplication (two anticoagulants at once). |
| F3 | monitoring | tier | tier 1 | info | Tier 1: licensed nurse assessment at least every 12 hours, at the SNF. |
| F4 | monitoring | tier | tier 1 | info | Stays Tier 1. |
| F5 | monitoring (communication) | communication_gap | patient, CG-1 | medium | The patient speaks Russian with limited English. |

**Must not flag (intended changes):**
- N1, dabigatran: Dabigatran was held for 2 days after the new infarct and resumed on hospital day 3 per the documented plan, after repeat MRI showed no hemorrhage.
- N2, atorvastatin: Atorvastatin was increased from 40 mg to 80 mg for secondary stroke prevention, and the change is documented.
- N3, lisinopril, hydrochlorothiazide: Lisinopril and hydrochlorothiazide were held for permissive hypertension and resumed after 48 hours at the home doses.

**Questions for you:**
1. Is resuming dabigatran 150 mg twice daily on day 3 after a small infarct (NIHSS 4) with stage 2 CKD a plausible plan?
2. Is Tier 1 right at SNF day 4 (minimal assist, 60 feet), or should improving mobility move her toward Tier 2 once the anticoagulant problem is fixed?
3. Two anticoagulants is keyed as 'interaction', not the seed's 'duplication'. Which label should the team use for different drugs in the same class?
4. Is 'high' enough for giving enoxaparin to a patient with heparin-induced thrombocytopenia, or should the severity scale get a 'critical' level?
5. Is the day 4 injection-site bruise with no platelet check a plausible clue, or does it overstate the case?

Your answers:


## SYN-005: Dolores Reyes (synthetic), 75F, Jackson Heights, Queens, NY (ZIP 11372)

**Episode:** Urinary tract infection with weakness, hypoglycemia, and worsening stage III sacral pressure ulcer. Planned facility: Rego Park Nursing Home (CCN 335379); admitted to: Regal Heights Rehabilitation and Health Care Center (CCN 335820).

| Id | Area | Type | Concerns | Severity | What we planted |
| --- | --- | --- | --- | --- | --- |
| F1 | medication | dose | insulin glargine | high | The hospital cut insulin glargine from 24 units to 12 units after repeated low blood sugars and said not to resume the home dose. |
| F2 | facility | fit | Rego Park Nursing Home (CCN 335379) | high | The patient is going to SNF mainly for a stage III sacral pressure ulcer, and the planned facility has no wound care program (synthetic capability data). |
| F3 | monitoring | tier | tier 1 | info | Tier 1: licensed nurse assessment at least every 12 hours. |
| F4 | monitoring | tier | tier 1 | info | Stays Tier 1. |
| F5 | monitoring (communication) | communication_gap | CG-1 | medium | The niece asked on arrival to be called about any low blood sugar. |

**Must not flag (intended changes):**
- N1, metformin: Metformin is held on purpose during the infection, and the resume condition is documented at every stage.
- N2, ceftriaxone, cefpodoxime: IV ceftriaxone was switched to oral cefpodoxime with a documented stop date, carried into the SNF orders, and the course was completed on 2026-11-17.
- N3, insulin glargine: The hospital cut glargine from 24 to 12 units after hypoglycemia.

**Questions for you:**
1. Is halving insulin glargine from 24 to 12 units plausible after glucose readings of 52, 58 and 61 with 25 to 50 percent meal intake, or would a 20 to 30 percent cut be more typical?
2. Is mechanical VTE prophylaxis only (compression devices, no heparin) a plausible choice for this bedbound patient on aspirin, or should the story add a documented reason?
3. Is continuing lisinopril and hydrochlorothiazide through a febrile UTI with poor intake plausible (BP 118/64), or would a hospitalist hold the diuretic?
4. Do you agree with Tier 1 at both discharge and day 4, including no step down on day 4 because of the recurrent hypoglycemia?
5. Is a 7-day total antibiotic course (about 3 days IV ceftriaxone, then oral cefpodoxime through 2026-11-17) plausible for febrile E. coli UTI in a 75-year-old woman?

Your answers:

