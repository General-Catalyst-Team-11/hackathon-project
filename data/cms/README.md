# CMS public nursing home (SNF) and home health data: NYC metro

**Real, public, facility-level CMS data (no PHI).** Facility names are real. The demo shows real names, always citing CMS as the source and the measurement period. `snf_demo_alias.csv` holds neutral ids ("SNF-001", ...) for any screen that should hide names.

Pulled: 2026-12-04 via the CMS Provider Data Catalog datastore API (no login). Re-run: `python3 scripts/pull_cms.py && python3 scripts/build_readme.py` from the project root.

## Sources

| Dataset | ID | CMS data as of | URL |
|---|---|---|---|
| Nursing Home Provider Information | 4pq5-n9py | 2026-11-01 | https://data.cms.gov/provider-data/dataset/4pq5-n9py |
| SNF Quality Reporting Program - Provider Data | fykj-qjee | 2026-11-01 | https://data.cms.gov/provider-data/dataset/fykj-qjee |
| SNF Quality Reporting Program - National Data | 5sqm-2qku | 2026-10-01 | https://data.cms.gov/provider-data/dataset/5sqm-2qku |
| Home Health Care Agencies | 6jpm-sxkc | 2026-09-21 | https://data.cms.gov/provider-data/dataset/6jpm-sxkc |
| Home Health Care - Zip Codes (service areas) | m5eg-upu5 | - | https://data.cms.gov/provider-data/dataset/m5eg-upu5 |
| Census 2020 ZCTA-to-county relationship file | - | 2020 | https://www2.census.gov/geo/docs/maps-data/data/rel2020/zcta520/tab20_zcta520_county20_natl.txt |

Data dictionary: https://data.cms.gov/provider-data/sites/default/files/data_dictionaries/nursing_home/NH_Data_Dictionary.pdf (Nov 2026); home health: https://data.cms.gov/provider-data/sites/default/files/data_dictionaries/home_health/HHS_Data_Dictionary.pdf

API pattern: `https://data.cms.gov/provider-data/api/1/datastore/query/<id>/0?conditions[0][property]=state&conditions[0][value]=NY&limit=1500&offset=N`. Page size 1500 accepted; script paginates until `count` is reached and warns on mismatch.

## Geography

NY: New York, Kings, Queens, Bronx, Richmond, Nassau, Suffolk, Westchester, Rockland. NJ: Bergen, Hudson, Essex, Passaic, Union, Middlesex. `countyparish` values match these names exactly (verified; no "County" suffix).

## Files

| File | Rows | Contents |
|---|---|---|
| snf_nyc_metro.csv | 439 | Slim provider info + pivoted QRP measures, one row per CCN |
| snf_nyc_metro_raw.json | 439 | All 102 provider-info columns, untouched API strings |
| snf_qrp_nyc_metro_long.csv | 25023 | All QRP measure rows for these CCNs (long format, includes codes not pivoted) |
| snf_qrp_national.json | 27 | National benchmark values keyed by measure code |
| snf_demo_alias.csv | 439 | CCN -> "SNF-001"... neutral id (order: state, county, name) |
| home_health_nyc_metro.csv | 80 | NY/NJ home health agencies with office or service area in the metro |
| _pull_meta.json | - | Pull run metadata |

### SNF rows by county

| State | County | Facilities |
|---|---|---|
| NJ | Bergen | 29 |
| NJ | Essex | 32 |
| NJ | Hudson | 15 |
| NJ | Middlesex | 25 |
| NJ | Passaic | 19 |
| NJ | Union | 23 |
| NY | Bronx | 44 |
| NY | Kings | 40 |
| NY | Nassau | 36 |
| NY | New York | 17 |
| NY | Queens | 56 |
| NY | Richmond | 10 |
| NY | Rockland | 10 |
| NY | Suffolk | 41 |
| NY | Westchester | 42 |
| | **Total** | **439** |

All 439 of 439 facilities have rows in the QRP dataset (some with "Not Available" scores).

## Summary stats (SNF)

Overall star rating:

| Stars | Facilities |
|---|---|
| (blank) | 1 |
| 1 | 42 |
| 2 | 62 |
| 3 | 98 |
| 4 | 104 |
| 5 | 132 |

Adjusted RN hours per resident day (n=436): min 0.17, Q1 0.49, median 0.65, Q3 0.88, max 5.15.

Abuse icon: 20 of 439. Special focus status: SFF 1, SFF Candidate 4.

Potentially preventable readmissions vs national (S_004_01_PPR_PD_COMP_PERF): No Different than the National Rate: 404, Not Available: 16, Better than the National Rate: 12, Worse than the National Rate: 7.
By point estimate only, 155 of 423 facilities have an RSRR above the national unadjusted average of 10.93% and 268 at or below (not a statistical comparison; use the category above).

Discharge to community vs national: No Different than the National Rate: 189, Better than the National Rate: 120, Worse than the National Rate: 91, Not Available: 39.

HAI requiring hospitalization vs national: No Different than the National Rate: 375, Not Available: 29, Worse than the National Rate: 26, Better than the National Rate: 9.

## Column dictionary: snf_nyc_metro.csv

All values are strings as published by CMS; blank or "Not Available" means not reported (see footnotes in the long file/raw JSON). Definitions from the CMS Nursing Home Data Dictionary.

| Column | Meaning (units) |
|---|---|
| cms_certification_number_ccn | CMS Certification Number, 6-char facility ID (text; keep leading zeros) |
| provider_name | Facility legal/display name |
| provider_address / citytown / state / zip_code | Facility street address, city, state, 5-digit ZIP |
| countyparish | County name without the word 'County' |
| latitude / longitude | Geocoded facility address, decimal degrees |
| ownership_type | For profit / Non profit / Government, with sub-type |
| number_of_certified_beds | Medicare/Medicaid certified beds (count) |
| average_number_of_residents_per_day | Average daily census (residents) |
| provider_resides_in_hospital | Y/N: facility is inside a hospital |
| chain_name | Owning chain/affiliated entity name; blank if none |
| special_focus_status | 'SFF' (Special Focus Facility, persistent poor inspection history), 'SFF Candidate', or blank |
| abuse_icon | Y/N: cited for abuse or neglect at harm level (scope/severity G+) in the last cycle, or at potential-harm level in each of the last 2 years |
| provider_changed_ownership_in_last_12_months | Y/N |
| overall_rating | Care Compare overall star rating, 1-5 |
| health_inspection_rating | Health inspection star rating, 1-5 |
| staffing_rating | Staffing star rating, 1-5 |
| qm_rating | Quality measures star rating (combined), 1-5 |
| shortstay_qm_rating | Short-stay (post-acute) quality measures star rating, 1-5 |
| reported_rn_staffing_hours_per_resident_per_day | RN hours per resident per day, as reported via Payroll-Based Journal (hours) |
| reported_total_nurse_staffing_hours_per_resident_per_day | RN+LPN+aide hours per resident per day, reported (hours) |
| adjusted_rn_staffing_hours_per_resident_per_day | RN hours per resident day, case-mix adjusted (hours); use for cross-facility comparison |
| adjusted_total_nurse_staffing_hours_per_resident_per_day | Total nurse hours per resident day, case-mix adjusted (hours) |
| registered_nurse_hours_per_resident_per_day_on_the_weekend | RN hours per resident day on weekends, reported (hours) |
| reported_physical_therapist_staffing_hours_per_resident_per_day | PT hours per resident day, reported (hours) |
| total_nursing_staff_turnover | Annual turnover of total nursing staff (percent) |
| registered_nurse_turnover | Annual RN turnover (percent) |
| number_of_fines | Federal civil money penalties in past 3 years (count) |
| total_amount_of_fines_in_dollars | Total fines in past 3 years (USD) |
| total_number_of_penalties | Fines plus payment denials, past 3 years (count) |
| number_of_citations_from_infection_control_inspections | Infection-control citations in past 3 years (count) |
| processing_date | Date CMS processed/retrieved the data |
| qrp_ppr_rsrr_pct | S_004_01_PPR_PD_RSRR: risk-standardized potentially preventable readmission rate within 30 days after SNF discharge (percent; lower is better) |
| qrp_ppr_rsrr_ci_low / _ci_high | S_004_01_PPR_PD_RSRR_2_5 / _97_5: 95% CI bounds on that rate (percent) |
| qrp_ppr_observed_pct | S_004_01_PPR_PD_OBS: unadjusted PPR rate (percent) |
| qrp_ppr_eligible_stays | S_004_01_PPR_PD_VOLUME: eligible stays (count) |
| qrp_ppr_vs_national | S_004_01_PPR_PD_COMP_PERF: Better / No Different / Worse than the National Rate, or Not Available |
| qrp_dtc_rs_rate_pct | S_005_02_DTC_RS_RATE: risk-standardized rate of successful discharge to home/community (percent; higher is better) |
| qrp_dtc_observed_pct / qrp_dtc_eligible_stays | S_005_02_DTC_OBS_RATE / _VOLUME |
| qrp_dtc_vs_national | S_005_02_DTC_COMP_PERF: comparative performance category |
| qrp_mspb_score | S_006_01_MSPB_SCORE: Medicare Spending Per Beneficiary ratio vs national median episode (1.00 = national; lower = less spending) |
| qrp_mspb_episodes | S_006_01_MSPB_NUMB: eligible episodes (count) |
| qrp_hai_rs_rate_pct | S_039_01_HAI_RS_RATE: risk-standardized rate of healthcare-associated infections acquired in the SNF that resulted in hospitalization (percent; lower is better) |
| qrp_hai_observed_pct / qrp_hai_eligible_stays | S_039_01_HAI_OBS_RATE / _VOLUME |
| qrp_hai_vs_national | S_039_01_HAI_COMP_PERF: comparative performance category |
| qrp_falls_major_injury_pct / qrp_falls_denominator | S_013_02_OBS_RATE / _DENOMINATOR: percent of SNF stays with one or more falls with major injury (lower is better) |
| qrp_pressure_ulcer_adj_pct | S_038_02_ADJ_RATE: risk-adjusted percent of residents with new or worsened pressure ulcers/injuries |
| qrp_med_review_followup_pct | S_007_02_OBS_RATE: percent with drug regimen review and follow-up on identified issues |
| qrp_discharge_function_pct | S_042_03_OBS_RATE: percent at or above expected self-care and mobility at discharge |
| qrp_med_list_to_provider_pct | S_043_02_OBS_RATE: percent where a current medication list went to the next provider |
| qrp_med_list_to_patient_pct | S_044_02_OBS_RATE: percent where a current medication list went to the resident/family at final discharge |
| qrp_staff_flu_vax_pct | S_041_01_OBS_RATE: percent of healthcare personnel with flu vaccine this season |
| qrp_staff_covid_vax_pct | S_040_02_OBS_RATE: percent of healthcare personnel up to date on COVID-19 vaccines |
| qrp_resident_covid_vax_pct | S_045_01_OBS_RATE: percent of residents up to date on COVID-19 vaccines |

## QRP measure codes and how they were confirmed

Every code used here was matched against the CMS Nursing Home Data Dictionary (Nov 2026), Table 20 (National Data Measure Codes) and Table 21 (Provider Data Measure Codes), extracted from the PDF linked in the dataset metadata (`describedBy` at https://data.cms.gov/provider-data/api/1/metastore/schemas/dataset/items/fykj-qjee). No code meaning is guessed.

| Measure | Meaning | National benchmark (period) |
|---|---|---|
| S_004_01 (PPR) | Potentially preventable hospital readmissions within 30 days after SNF discharge | S_004_01_PPR_PD_NAT_UNADJUST_AVG = 10.93 (10/01/2023-09/30/2025) |
| S_005_02 (DTC) | Successful discharge to home or community | S_005_02_DTC_NAT_OBS_RATE = 50.61 (10/01/2023-09/30/2025) |
| S_006_01 (MSPB) | Medicare Spending Per Beneficiary, ratio | S_006_01_MSPB_SCORE_NATL = 1.02 (10/01/2022-09/30/2024) |
| S_007_02 | Drug regimen review with follow-up | S_007_02_NATL_OBS_RATE = 95.45 (01/01/2025-12/31/2025) |
| S_013_02 | Falls with major injury during SNF stay | S_013_02_NATL_OBS_RATE = 0.78 (01/01/2025-12/31/2025) |
| S_024_07 | At/above expected self-care ability at discharge | S_024_07_NATL_OBS_RATE = 55.56 (01/01/2025-12/31/2025) |
| S_025_07 | At/above expected mobility at discharge | S_025_07_NATL_OBS_RATE = 52.98 (01/01/2025-12/31/2025) |
| S_038_02 | New or worsened pressure ulcers/injuries | S_038_02_NATL_OBS_RATE = 2.18 (01/01/2025-12/31/2025) |
| S_039_01 (HAI) | Healthcare-associated infections acquired in SNF resulting in hospitalization | S_039_01_HAI_NAT_OBS_RATE = 7.22 (10/01/2024-09/30/2025) |
| S_040_02 | Healthcare personnel up to date on COVID-19 vaccine | S_040_02_NATL_OBS_RATE = 7.20 (10/01/2025-12/31/2025) |
| S_041_01 | Healthcare personnel flu vaccination | S_041_01_NATL_OBS_RATE = 40.10 (10/01/2025-03/31/2026) |
| S_042_03 | At/above expected self-care and mobility at discharge | S_042_03_NATL_OBS_RATE = 58.99 (01/01/2025-12/31/2025) |
| S_043_02 | Medication list transferred to next provider | S_043_02_NATL_OBS_RATE = 96.76 (01/01/2025-12/31/2025) |
| S_044_02 | Medication list transferred to resident/family | S_044_02_NATL_OBS_RATE = 96.55 (01/01/2025-12/31/2025) |
| S_045_01 | Residents up to date on COVID-19 vaccine | S_045_01_NATL_OBS_RATE = 22.29 (10/01/2025-12/31/2025) |

Suffix conventions (Table 21): `_RSRR`/`_RS_RATE` risk-standardized rate; `_2_5`/`_97_5` 95% CI bounds; `_OBS`/`_OBS_RATE` observed rate; `_VOLUME`/`_NUMB`/`_DENOMINATOR` eligible stays/episodes; `_NUMBER`/`_OBS_READM`/`_NUMERATOR` events; `_COMP_PERF` comparative performance category; `_ADJ_RATE` adjusted rate. National `_N_BETTER_NAT`/`_N_NO_DIFF_NAT`/`_N_WORSE_NAT`/`_N_TOO_SMALL` are counts of SNFs nationally in each category.

Caveats: national PPR and DTC benchmarks are *observed/unadjusted* national rates, while facility values are risk-standardized; the `_COMP_PERF` category (CI vs national rate) is the CMS-sanctioned comparison. S_024_07 and S_025_07 are in the long file but not pivoted. Measurement periods differ by measure (PPR/DTC 10/2023-9/2025; MSPB 10/2022-9/2024; HAI 10/2024-9/2025; assessment-based 2025).

## Home health file

CMS Home Health Care Agencies (6jpm-sxkc) has no county field, only the office address/ZIP. Inclusion rule for `home_health_nyc_metro.csv`:

1. Agency `state` is NY or NJ, and
2. Either its office ZIP falls in a metro county (`office_in_metro`=Y, `office_county`), or it lists at least one metro ZIP in its CMS service area (Home Health Care - Zip Codes, m5eg-upu5): `metro_zips_served`, `metro_counties_served`.

ZIP-to-county uses the Census 2020 ZCTA-county relationship file, assigning each ZCTA to the county with the largest land-area overlap. ZCTAs approximate USPS ZIPs; PO-box-only ZIPs have no ZCTA and would not match. Rows: 80 (69 with office in metro). Star rating = `quality_of_patient_care_star_rating` (1-5 in half stars; '-' = not rated): -: 7, 1.5: 2, 2: 4, 2.5: 3, 3: 14, 3.5: 15, 4: 12, 4.5: 13, 5: 10. `mspb_episode_ratio` is the agency Medicare spending per episode vs national (1.00 = national). NY has relatively few Medicare-certified home health agencies (certificate-of-need state), so the count is small.

