#!/usr/bin/env python3
"""Regenerate data/cms/README.md (sources, dictionary, summary stats) from the pulled files.
Run after scripts/pull_cms.py. Stdlib only."""
import collections
import csv
import json
import os
import statistics

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "cms")

SLIM_DICT = [
    ("cms_certification_number_ccn", "CMS Certification Number, 6-char facility ID (text; keep leading zeros)"),
    ("provider_name", "Facility legal/display name"),
    ("provider_address / citytown / state / zip_code", "Facility street address, city, state, 5-digit ZIP"),
    ("countyparish", "County name without the word 'County'"),
    ("latitude / longitude", "Geocoded facility address, decimal degrees"),
    ("ownership_type", "For profit / Non profit / Government, with sub-type"),
    ("number_of_certified_beds", "Medicare/Medicaid certified beds (count)"),
    ("average_number_of_residents_per_day", "Average daily census (residents)"),
    ("provider_resides_in_hospital", "Y/N: facility is inside a hospital"),
    ("chain_name", "Owning chain/affiliated entity name; blank if none"),
    ("special_focus_status", "'SFF' (Special Focus Facility, persistent poor inspection history), 'SFF Candidate', or blank"),
    ("abuse_icon", "Y/N: cited for abuse or neglect at harm level (scope/severity G+) in the last cycle, or at potential-harm level in each of the last 2 years"),
    ("provider_changed_ownership_in_last_12_months", "Y/N"),
    ("overall_rating", "Care Compare overall star rating, 1-5"),
    ("health_inspection_rating", "Health inspection star rating, 1-5"),
    ("staffing_rating", "Staffing star rating, 1-5"),
    ("qm_rating", "Quality measures star rating (combined), 1-5"),
    ("shortstay_qm_rating", "Short-stay (post-acute) quality measures star rating, 1-5"),
    ("reported_rn_staffing_hours_per_resident_per_day", "RN hours per resident per day, as reported via Payroll-Based Journal (hours)"),
    ("reported_total_nurse_staffing_hours_per_resident_per_day", "RN+LPN+aide hours per resident per day, reported (hours)"),
    ("adjusted_rn_staffing_hours_per_resident_per_day", "RN hours per resident day, case-mix adjusted (hours); use for cross-facility comparison"),
    ("adjusted_total_nurse_staffing_hours_per_resident_per_day", "Total nurse hours per resident day, case-mix adjusted (hours)"),
    ("registered_nurse_hours_per_resident_per_day_on_the_weekend", "RN hours per resident day on weekends, reported (hours)"),
    ("reported_physical_therapist_staffing_hours_per_resident_per_day", "PT hours per resident day, reported (hours)"),
    ("total_nursing_staff_turnover", "Annual turnover of total nursing staff (percent)"),
    ("registered_nurse_turnover", "Annual RN turnover (percent)"),
    ("number_of_fines", "Federal civil money penalties in past 3 years (count)"),
    ("total_amount_of_fines_in_dollars", "Total fines in past 3 years (USD)"),
    ("total_number_of_penalties", "Fines plus payment denials, past 3 years (count)"),
    ("number_of_citations_from_infection_control_inspections", "Infection-control citations in past 3 years (count)"),
    ("processing_date", "Date CMS processed/retrieved the data"),
    ("qrp_ppr_rsrr_pct", "S_004_01_PPR_PD_RSRR: risk-standardized potentially preventable readmission rate within 30 days after SNF discharge (percent; lower is better)"),
    ("qrp_ppr_rsrr_ci_low / _ci_high", "S_004_01_PPR_PD_RSRR_2_5 / _97_5: 95% CI bounds on that rate (percent)"),
    ("qrp_ppr_observed_pct", "S_004_01_PPR_PD_OBS: unadjusted PPR rate (percent)"),
    ("qrp_ppr_eligible_stays", "S_004_01_PPR_PD_VOLUME: eligible stays (count)"),
    ("qrp_ppr_vs_national", "S_004_01_PPR_PD_COMP_PERF: Better / No Different / Worse than the National Rate, or Not Available"),
    ("qrp_dtc_rs_rate_pct", "S_005_02_DTC_RS_RATE: risk-standardized rate of successful discharge to home/community (percent; higher is better)"),
    ("qrp_dtc_observed_pct / qrp_dtc_eligible_stays", "S_005_02_DTC_OBS_RATE / _VOLUME"),
    ("qrp_dtc_vs_national", "S_005_02_DTC_COMP_PERF: comparative performance category"),
    ("qrp_mspb_score", "S_006_01_MSPB_SCORE: Medicare Spending Per Beneficiary ratio vs national median episode (1.00 = national; lower = less spending)"),
    ("qrp_mspb_episodes", "S_006_01_MSPB_NUMB: eligible episodes (count)"),
    ("qrp_hai_rs_rate_pct", "S_039_01_HAI_RS_RATE: risk-standardized rate of healthcare-associated infections acquired in the SNF that resulted in hospitalization (percent; lower is better)"),
    ("qrp_hai_observed_pct / qrp_hai_eligible_stays", "S_039_01_HAI_OBS_RATE / _VOLUME"),
    ("qrp_hai_vs_national", "S_039_01_HAI_COMP_PERF: comparative performance category"),
    ("qrp_falls_major_injury_pct / qrp_falls_denominator", "S_013_02_OBS_RATE / _DENOMINATOR: percent of SNF stays with one or more falls with major injury (lower is better)"),
    ("qrp_pressure_ulcer_adj_pct", "S_038_02_ADJ_RATE: risk-adjusted percent of residents with new or worsened pressure ulcers/injuries"),
    ("qrp_med_review_followup_pct", "S_007_02_OBS_RATE: percent with drug regimen review and follow-up on identified issues"),
    ("qrp_discharge_function_pct", "S_042_03_OBS_RATE: percent at or above expected self-care and mobility at discharge"),
    ("qrp_med_list_to_provider_pct", "S_043_02_OBS_RATE: percent where a current medication list went to the next provider"),
    ("qrp_med_list_to_patient_pct", "S_044_02_OBS_RATE: percent where a current medication list went to the resident/family at final discharge"),
    ("qrp_staff_flu_vax_pct", "S_041_01_OBS_RATE: percent of healthcare personnel with flu vaccine this season"),
    ("qrp_staff_covid_vax_pct", "S_040_02_OBS_RATE: percent of healthcare personnel up to date on COVID-19 vaccines"),
    ("qrp_resident_covid_vax_pct", "S_045_01_OBS_RATE: percent of residents up to date on COVID-19 vaccines"),
]


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def main():
    meta = json.load(open(os.path.join(OUT, "_pull_meta.json")))
    rows = list(csv.DictReader(open(os.path.join(OUT, "snf_nyc_metro.csv"))))
    hh = list(csv.DictReader(open(os.path.join(OUT, "home_health_nyc_metro.csv"))))
    nat = json.load(open(os.path.join(OUT, "snf_qrp_national.json")))["measures"]

    by_county = collections.Counter((r["state"], r["countyparish"]) for r in rows)
    stars = collections.Counter(r["overall_rating"] or "(blank)" for r in rows)
    rn = sorted(v for v in (num(r["adjusted_rn_staffing_hours_per_resident_per_day"]) for r in rows) if v is not None)
    q = statistics.quantiles(rn, n=4, method="inclusive")
    abuse = sum(r["abuse_icon"] == "Y" for r in rows)
    sff = collections.Counter(r["special_focus_status"] for r in rows if r["special_focus_status"])
    ppr = collections.Counter(r["qrp_ppr_vs_national"] or "(no QRP row)" for r in rows)
    dtc = collections.Counter(r["qrp_dtc_vs_national"] or "(no QRP row)" for r in rows)
    hai = collections.Counter(r["qrp_hai_vs_national"] or "(no QRP row)" for r in rows)
    ppr_rates = [v for v in (num(r["qrp_ppr_rsrr_pct"]) for r in rows) if v is not None]
    nat_ppr = num(nat.get("S_004_01_PPR_PD_NAT_UNADJUST_AVG", {}).get("score"))
    hh_star = collections.Counter(r["quality_of_patient_care_star_rating"] for r in hh)

    L = []
    a = L.append
    a("# CMS public nursing home (SNF) and home health data: NYC metro\n")
    a("**Real, public, facility-level CMS data (no PHI).** Facility names are real. "
      "The demo shows real names, always citing CMS as the source and the measurement period. "
      "`snf_demo_alias.csv` holds neutral ids (\"SNF-001\", ...) for any screen that should hide names.\n")
    a(f"Pulled: {meta['pulled']} via the CMS Provider Data Catalog datastore API (no login). "
      "Re-run: `python3 scripts/pull_cms.py && python3 scripts/build_readme.py` from the project root.\n")
    a("## Sources\n")
    a("| Dataset | ID | CMS data as of | URL |\n|---|---|---|---|")
    for name, ds, asof in [
        ("Nursing Home Provider Information", "4pq5-n9py", "2026-11-01"),
        ("SNF Quality Reporting Program - Provider Data", "fykj-qjee", "2026-11-01"),
        ("SNF Quality Reporting Program - National Data", "5sqm-2qku", "2026-10-01"),
        ("Home Health Care Agencies", "6jpm-sxkc", "2026-09-21"),
        ("Home Health Care - Zip Codes (service areas)", "m5eg-upu5", "-"),
    ]:
        a(f"| {name} | {ds} | {asof} | https://data.cms.gov/provider-data/dataset/{ds} |")
    a("| Census 2020 ZCTA-to-county relationship file | - | 2020 | "
      "https://www2.census.gov/geo/docs/maps-data/data/rel2020/zcta520/tab20_zcta520_county20_natl.txt |")
    a("\nData dictionary: https://data.cms.gov/provider-data/sites/default/files/data_dictionaries/nursing_home/NH_Data_Dictionary.pdf (Nov 2026); "
      "home health: https://data.cms.gov/provider-data/sites/default/files/data_dictionaries/home_health/HHS_Data_Dictionary.pdf\n")
    a("API pattern: `https://data.cms.gov/provider-data/api/1/datastore/query/<id>/0?conditions[0][property]=state&conditions[0][value]=NY&limit=1500&offset=N`. "
      "Page size 1500 accepted; script paginates until `count` is reached and warns on mismatch.\n")

    a("## Geography\n")
    a("NY: New York, Kings, Queens, Bronx, Richmond, Nassau, Suffolk, Westchester, Rockland. "
      "NJ: Bergen, Hudson, Essex, Passaic, Union, Middlesex. `countyparish` values match these names exactly (verified; no \"County\" suffix).\n")

    a("## Files\n")
    a("| File | Rows | Contents |\n|---|---|---|")
    a(f"| snf_nyc_metro.csv | {len(rows)} | Slim provider info + pivoted QRP measures, one row per CCN |")
    a(f"| snf_nyc_metro_raw.json | {meta['snf_rows']} | All 102 provider-info columns, untouched API strings |")
    a(f"| snf_qrp_nyc_metro_long.csv | {meta['qrp_long_rows']} | All QRP measure rows for these CCNs (long format, includes codes not pivoted) |")
    a(f"| snf_qrp_national.json | {meta['national_rows']} | National benchmark values keyed by measure code |")
    a(f"| snf_demo_alias.csv | {len(rows)} | CCN -> \"SNF-001\"... neutral id (order: state, county, name) |")
    a(f"| home_health_nyc_metro.csv | {len(hh)} | NY/NJ home health agencies with office or service area in the metro |")
    a("| _pull_meta.json | - | Pull run metadata |\n")

    a("### SNF rows by county\n")
    a("| State | County | Facilities |\n|---|---|---|")
    for (st, c), n in sorted(by_county.items()):
        a(f"| {st} | {c} | {n} |")
    a(f"| | **Total** | **{len(rows)}** |\n")
    a(f"All {meta['qrp_ccns_with_data']} of {len(rows)} facilities have rows in the QRP dataset (some with \"Not Available\" scores).\n")

    a("## Summary stats (SNF)\n")
    a("Overall star rating:\n")
    a("| Stars | Facilities |\n|---|---|")
    for k in sorted(stars):
        a(f"| {k} | {stars[k]} |")
    a(f"\nAdjusted RN hours per resident day (n={len(rn)}): min {rn[0]:.2f}, Q1 {q[0]:.2f}, median {q[1]:.2f}, Q3 {q[2]:.2f}, max {rn[-1]:.2f}.\n")
    a(f"Abuse icon: {abuse} of {len(rows)}. Special focus status: "
      + (", ".join(f"{k} {v}" for k, v in sorted(sff.items())) or "none") + ".\n")
    a("Potentially preventable readmissions vs national (S_004_01_PPR_PD_COMP_PERF): "
      + ", ".join(f"{k}: {v}" for k, v in ppr.most_common()) + ".")
    if ppr_rates and nat_ppr:
        above = sum(v > nat_ppr for v in ppr_rates)
        a(f"By point estimate only, {above} of {len(ppr_rates)} facilities have an RSRR above the national unadjusted average "
          f"of {nat_ppr}% and {len(ppr_rates) - above} at or below (not a statistical comparison; use the category above).\n")
    a("Discharge to community vs national: " + ", ".join(f"{k}: {v}" for k, v in dtc.most_common()) + ".\n")
    a("HAI requiring hospitalization vs national: " + ", ".join(f"{k}: {v}" for k, v in hai.most_common()) + ".\n")

    a("## Column dictionary: snf_nyc_metro.csv\n")
    a("All values are strings as published by CMS; blank or \"Not Available\" means not reported (see footnotes in the long file/raw JSON). "
      "Definitions from the CMS Nursing Home Data Dictionary.\n")
    a("| Column | Meaning (units) |\n|---|---|")
    for c, d in SLIM_DICT:
        a(f"| {c} | {d} |")

    a("\n## QRP measure codes and how they were confirmed\n")
    a("Every code used here was matched against the CMS Nursing Home Data Dictionary (Nov 2026), Table 20 (National Data Measure Codes) "
      "and Table 21 (Provider Data Measure Codes), extracted from the PDF linked in the dataset metadata "
      "(`describedBy` at https://data.cms.gov/provider-data/api/1/metastore/schemas/dataset/items/fykj-qjee). No code meaning is guessed.\n")
    a("| Measure | Meaning | National benchmark (period) |\n|---|---|---|")
    for m, desc, natcode in [
        ("S_004_01 (PPR)", "Potentially preventable hospital readmissions within 30 days after SNF discharge", "S_004_01_PPR_PD_NAT_UNADJUST_AVG"),
        ("S_005_02 (DTC)", "Successful discharge to home or community", "S_005_02_DTC_NAT_OBS_RATE"),
        ("S_006_01 (MSPB)", "Medicare Spending Per Beneficiary, ratio", "S_006_01_MSPB_SCORE_NATL"),
        ("S_007_02", "Drug regimen review with follow-up", "S_007_02_NATL_OBS_RATE"),
        ("S_013_02", "Falls with major injury during SNF stay", "S_013_02_NATL_OBS_RATE"),
        ("S_024_07", "At/above expected self-care ability at discharge", "S_024_07_NATL_OBS_RATE"),
        ("S_025_07", "At/above expected mobility at discharge", "S_025_07_NATL_OBS_RATE"),
        ("S_038_02", "New or worsened pressure ulcers/injuries", "S_038_02_NATL_OBS_RATE"),
        ("S_039_01 (HAI)", "Healthcare-associated infections acquired in SNF resulting in hospitalization", "S_039_01_HAI_NAT_OBS_RATE"),
        ("S_040_02", "Healthcare personnel up to date on COVID-19 vaccine", "S_040_02_NATL_OBS_RATE"),
        ("S_041_01", "Healthcare personnel flu vaccination", "S_041_01_NATL_OBS_RATE"),
        ("S_042_03", "At/above expected self-care and mobility at discharge", "S_042_03_NATL_OBS_RATE"),
        ("S_043_02", "Medication list transferred to next provider", "S_043_02_NATL_OBS_RATE"),
        ("S_044_02", "Medication list transferred to resident/family", "S_044_02_NATL_OBS_RATE"),
        ("S_045_01", "Residents up to date on COVID-19 vaccine", "S_045_01_NATL_OBS_RATE"),
    ]:
        n = nat.get(natcode, {})
        a(f"| {m} | {desc} | {natcode} = {n.get('score', 'n/a')} ({n.get('start_date', '')}-{n.get('end_date', '')}) |")
    a("\nSuffix conventions (Table 21): `_RSRR`/`_RS_RATE` risk-standardized rate; `_2_5`/`_97_5` 95% CI bounds; `_OBS`/`_OBS_RATE` observed rate; "
      "`_VOLUME`/`_NUMB`/`_DENOMINATOR` eligible stays/episodes; `_NUMBER`/`_OBS_READM`/`_NUMERATOR` events; `_COMP_PERF` comparative performance category; "
      "`_ADJ_RATE` adjusted rate. National `_N_BETTER_NAT`/`_N_NO_DIFF_NAT`/`_N_WORSE_NAT`/`_N_TOO_SMALL` are counts of SNFs nationally in each category.\n")
    a("Caveats: national PPR and DTC benchmarks are *observed/unadjusted* national rates, while facility values are risk-standardized; the "
      "`_COMP_PERF` category (CI vs national rate) is the CMS-sanctioned comparison. S_024_07 and S_025_07 are in the long file but not pivoted. "
      "Measurement periods differ by measure (PPR/DTC 10/2023-9/2025; MSPB 10/2022-9/2024; HAI 10/2024-9/2025; assessment-based 2025).\n")

    a("## Home health file\n")
    a("CMS Home Health Care Agencies (6jpm-sxkc) has no county field, only the office address/ZIP. Inclusion rule for `home_health_nyc_metro.csv`:\n")
    a("1. Agency `state` is NY or NJ, and")
    a("2. Either its office ZIP falls in a metro county (`office_in_metro`=Y, `office_county`), or it lists at least one metro ZIP in its CMS service area "
      "(Home Health Care - Zip Codes, m5eg-upu5): `metro_zips_served`, `metro_counties_served`.\n")
    a("ZIP-to-county uses the Census 2020 ZCTA-county relationship file, assigning each ZCTA to the county with the largest land-area overlap. "
      "ZCTAs approximate USPS ZIPs; PO-box-only ZIPs have no ZCTA and would not match. "
      f"Rows: {len(hh)} ({sum(r['office_in_metro'] == 'Y' for r in hh)} with office in metro). "
      "Star rating = `quality_of_patient_care_star_rating` (1-5 in half stars; '-' = not rated): "
      + ", ".join(f"{k}: {v}" for k, v in sorted(hh_star.items())) + ". "
      "`mspb_episode_ratio` is the agency Medicare spending per episode vs national (1.00 = national). "
      "NY has relatively few Medicare-certified home health agencies (certificate-of-need state), so the count is small.\n")

    with open(os.path.join(OUT, "README.md"), "w") as f:
        f.write("\n".join(L) + "\n")
    print("README written")


if __name__ == "__main__":
    main()
