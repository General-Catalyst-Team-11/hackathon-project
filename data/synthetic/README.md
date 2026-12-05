# Synthetic data

**Everything in this folder is synthetic, for demonstration.** Patients and caregivers are fictional. Facility capability data (languages, specialty services, payers, open beds) is manufactured and must be labeled "Synthetic, for demonstration" on screen. The 3 demo facilities themselves are real, and their CMS fields live in `data/cms/`. Nothing here is clinical guidance; the team's clinician checks plausibility.

| File | What |
| --- | --- |
| `patient_record.json` | Demo patient SYN-001: 74, hip fracture repair, lives in Astoria. 10 source documents, 5 medication lists (home, inpatient, hospital discharge, SNF admission, SNF day 4) with each item citing its document, monitoring factors at discharge and day 4, and family communication events |
| `expected_findings.json` | The answer key: 8 planted findings across medication, monitoring and facility vectors, plus 3 changes that must NOT be flagged (including the intentional lisinopril hold). Also the starter `findings.json` for the app and audio workstreams |
| `facility_profiles_synthetic.json` | The 3 real demo facilities with their role in the demo and their synthetic capability values |
| `snf_capabilities_synthetic.csv` | Synthetic capability data for all 439 NYC metro facilities, joined to CMS data on `ccn`. Made by `scripts/make_synthetic_capabilities.py` (seeded, so it is reproducible) |
| `source_patients/sh_*.json` | 4 patients pulled from the [Synthetic Hospital](https://github.com/sparkcpark/synthetic_hospital) benchmark (MIT, fully synthetic; cite Park, Chen, Dettmers 2026): profile, home medications, allergies and every visit note split into sections. Made by `scripts/pull_synthetic_hospital.py` |
| `hospital_personas.json` | Synthetic hospital personas for the placement marketplace (Northside for SYN-001, Riverside for SYN-002): target discharge, TEAM episode, qualified-SNF rule, max distance from family (5 mi placeholder, team to set), plan changes need approval |
| `test_patient_seeds.json` | Our synthetic overlay for those 4 (SYN-002 to SYN-005): name, NYC neighborhood, language, caregiver, the hospital-to-SNF episode to write, facility needs, planted findings and must-not-flag items |

## Planted findings (demo patient)

| Id | Vector | Finding |
| --- | --- | --- |
| F1 | Medication | Atorvastatin held inpatient, never resumed, no reason documented |
| F2 | Medication | SNF ordered both metoprolol tartrate and succinate |
| F3 | Medication | Enoxaparin 28-day stop date lost at SNF admission |
| F4 | Monitoring | Tier 1 at discharge |
| F5 | Facility | Central Queens Rehab & Nursing Center mismatch for a Tier 1 patient: RN hours, discharge to community (CMS), English-only staff for a Spanish-speaking caregiver (synthetic) |
| F6 | Medication | Day 4 ibuprofen on top of enoxaparin: bleeding risk |
| F7 | Monitoring | Day 4 re-score to Tier 2; caregiver availability missing |
| F8 | Monitoring (communication) | Day 4 changes not shared with patient or daughter; blocks move home |
| F9 | Medication | Oxycodone 5-day limit lost at SNF admission; high because the admission followed a fall (added Dec 4) |

Must not flag: lisinopril hold (becomes an overdue task on day 4), metformin/insulin switch, oxycodone stop.

## Test patients (to build at the event)

| Id | Source | Story | Hardest planted finding |
| --- | --- | --- | --- |
| SYN-002 | sh_2275 | 68M heart failure, Ridgewood, lives alone | Furosemide dropped at SNF admission |
| SYN-003 | sh_2304 | 72M COPD with pneumonia, Greenpoint, Polish-speaking wife | Planned SNF has no respiratory therapy; steroid taper lost |
| SYN-004 | sh_2841 | 72F stroke on dabigatran, Brighton Beach, Russian-speaking | SNF orders enoxaparin despite a documented enoxaparin allergy (heparin-induced thrombocytopenia) |
| SYN-005 | sh_2855 | 75F stage III sacral ulcer, insulin, Jackson Heights, Spanish-speaking | Planned SNF has no wound program; old insulin dose restarted after hypoglycemia |

The clinician writes each hospital-to-SNF episode from the seed (Claude can draft), then adds its answer key in the `expected_findings.json` format. Note: SYN-005's source history includes an adult physical abuse diagnosis; keep it off demo screens.
