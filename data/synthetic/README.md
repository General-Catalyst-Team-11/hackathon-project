# Synthetic data

**The patient and caregiver are fictional and synthetic.** The 3 demo facilities are real (CMS data); their capability fields are left unknown rather than invented. Nothing here is clinical guidance; a clinician mentor should check plausibility before the demo.

| File | What |
| --- | --- |
| `patient_record.json` | Demo patient SYN-001: 74, hip fracture repair. 10 source documents, 5 medication lists (home, inpatient, hospital discharge, SNF admission, SNF day 4) with each item citing its document, monitoring factors at discharge and day 4, and family communication events |
| `expected_findings.json` | The answer key: 8 planted findings across medication, monitoring and facility vectors, plus 3 changes that must NOT be flagged (including the intentional lisinopril hold). Also the starter `findings.json` for the app and audio workstreams |
| `facility_profiles_synthetic.json` | The 3 real demo facilities with their capability fields (language, dialysis, IV therapy, beds) left unknown, because they are not in public data. Never fill them with invented values while real names are shown |

## Planted findings

| Id | Vector | Finding |
| --- | --- | --- |
| F1 | Medication | Atorvastatin held inpatient, never resumed, no reason documented |
| F2 | Medication | SNF ordered both metoprolol tartrate and succinate |
| F3 | Medication | Enoxaparin 28-day stop date lost at SNF admission |
| F4 | Monitoring | Tier 1 at discharge |
| F5 | Facility | Central Queens Rehab & Nursing Center mismatch for a Tier 1 patient |
| F6 | Medication | Day 4 ibuprofen on top of enoxaparin: bleeding risk |
| F7 | Monitoring | Day 4 re-score to Tier 2; caregiver availability missing |
| F8 | Monitoring (communication) | Day 4 changes not shared with patient or daughter; blocks move home |

Must not flag: lisinopril hold (becomes an overdue task on day 4), metformin/insulin switch, oxycodone stop.

## To do at the event

- Done: patient lives in Astoria, Queens. Planned facility CCN 335472, admitted to CCN 335791, other fit CCN 335838; F5 carries their real CMS values.
- Write 6 more test patients in the same format, each with its own answer key.
