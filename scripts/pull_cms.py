#!/usr/bin/env python3
"""Pull public CMS Provider Data Catalog data for NYC-metro nursing homes (SNFs)
and home health agencies. Stdlib only. Re-runnable.

Usage: python3 scripts/pull_cms.py
Writes to data/cms/ (relative to the project root = parent of this script's dir).
Then run scripts/build_readme.py to regenerate README.md.

All data is public, facility-level, non-PHI CMS data (no login needed).
"""
import csv
import datetime
import io
import json
import os
import sys
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "cms")
API = "https://data.cms.gov/provider-data/api/1"
PAGE = 1500  # API accepts up to 1500 per page (verified)

DS_PROVIDER = "4pq5-n9py"   # Nursing Home Provider Information
DS_QRP = "fykj-qjee"        # SNF QRP - Provider Data (long format)
DS_QRP_NAT = "5sqm-2qku"    # SNF QRP - National Data
DS_HH = "6jpm-sxkc"         # Home Health Care Agencies
DS_HH_ZIP = "m5eg-upu5"     # Home Health Care - Zip Codes (service-area ZIPs per agency)
CENSUS_ZCTA_COUNTY = ("https://www2.census.gov/geo/docs/maps-data/data/rel2020/"
                      "zcta520/tab20_zcta520_county20_natl.txt")

# NYC metro definition (county names as they appear in `countyparish`) with FIPS
METRO = {
    "NY": {"New York": "36061", "Kings": "36047", "Queens": "36081", "Bronx": "36005",
           "Richmond": "36085", "Nassau": "36059", "Suffolk": "36103",
           "Westchester": "36119", "Rockland": "36087"},
    "NJ": {"Bergen": "34003", "Hudson": "34017", "Essex": "34013", "Passaic": "34031",
           "Union": "34039", "Middlesex": "34023"},
}
FIPS_TO_COUNTY = {f: (st, c) for st, d in METRO.items() for c, f in d.items()}

SLIM_COLS = [
    "cms_certification_number_ccn", "provider_name", "provider_address", "citytown", "state",
    "zip_code", "countyparish", "latitude", "longitude", "ownership_type",
    "number_of_certified_beds", "average_number_of_residents_per_day",
    "provider_resides_in_hospital", "chain_name", "special_focus_status", "abuse_icon",
    "provider_changed_ownership_in_last_12_months", "overall_rating",
    "health_inspection_rating", "staffing_rating", "qm_rating", "shortstay_qm_rating",
    "reported_rn_staffing_hours_per_resident_per_day",
    "reported_total_nurse_staffing_hours_per_resident_per_day",
    "adjusted_rn_staffing_hours_per_resident_per_day",
    "adjusted_total_nurse_staffing_hours_per_resident_per_day",
    "registered_nurse_hours_per_resident_per_day_on_the_weekend",
    "reported_physical_therapist_staffing_hours_per_resident_per_day",
    "total_nursing_staff_turnover", "registered_nurse_turnover", "number_of_fines",
    "total_amount_of_fines_in_dollars", "total_number_of_penalties",
    "number_of_citations_from_infection_control_inspections", "processing_date",
]

# QRP measure codes pivoted into columns (code -> output column name).
# Meanings confirmed against CMS NH_Data_Dictionary.pdf (Nov 2026), Table 21.
QRP_COLS = {
    "S_004_01_PPR_PD_RSRR": "qrp_ppr_rsrr_pct",
    "S_004_01_PPR_PD_RSRR_2_5": "qrp_ppr_rsrr_ci_low",
    "S_004_01_PPR_PD_RSRR_97_5": "qrp_ppr_rsrr_ci_high",
    "S_004_01_PPR_PD_OBS": "qrp_ppr_observed_pct",
    "S_004_01_PPR_PD_VOLUME": "qrp_ppr_eligible_stays",
    "S_004_01_PPR_PD_COMP_PERF": "qrp_ppr_vs_national",
    "S_005_02_DTC_RS_RATE": "qrp_dtc_rs_rate_pct",
    "S_005_02_DTC_OBS_RATE": "qrp_dtc_observed_pct",
    "S_005_02_DTC_VOLUME": "qrp_dtc_eligible_stays",
    "S_005_02_DTC_COMP_PERF": "qrp_dtc_vs_national",
    "S_006_01_MSPB_SCORE": "qrp_mspb_score",
    "S_006_01_MSPB_NUMB": "qrp_mspb_episodes",
    "S_039_01_HAI_RS_RATE": "qrp_hai_rs_rate_pct",
    "S_039_01_HAI_OBS_RATE": "qrp_hai_observed_pct",
    "S_039_01_HAI_VOLUME": "qrp_hai_eligible_stays",
    "S_039_01_HAI_COMP_PERF": "qrp_hai_vs_national",
    "S_013_02_OBS_RATE": "qrp_falls_major_injury_pct",
    "S_013_02_DENOMINATOR": "qrp_falls_denominator",
    "S_038_02_ADJ_RATE": "qrp_pressure_ulcer_adj_pct",
    "S_007_02_OBS_RATE": "qrp_med_review_followup_pct",
    "S_042_03_OBS_RATE": "qrp_discharge_function_pct",
    "S_043_02_OBS_RATE": "qrp_med_list_to_provider_pct",
    "S_044_02_OBS_RATE": "qrp_med_list_to_patient_pct",
    "S_041_01_OBS_RATE": "qrp_staff_flu_vax_pct",
    "S_040_02_OBS_RATE": "qrp_staff_covid_vax_pct",
    "S_045_01_OBS_RATE": "qrp_resident_covid_vax_pct",
}

HH_COLS = [
    "cms_certification_number_ccn", "provider_name", "address", "citytown", "state",
    "zip_code", "telephone_number", "type_of_ownership", "certification_date",
    "quality_of_patient_care_star_rating",
    "offers_nursing_care_services", "offers_physical_therapy_services",
    "offers_occupational_therapy_services", "offers_speech_pathology_services",
    "offers_medical_social_services", "offers_home_health_aide_services",
    "ppr_riskstandardized_rate", "ppr_performance_categorization",
    "pph_riskstandardized_rate", "pph_performance_categorization",
    "dtc_riskstandardized_rate", "dtc_performance_categorization",
    "how_much_medicare_spends_on_an_episode_of_care_at_this_agen_56e6",
]
HH_RENAME = {
    "how_much_medicare_spends_on_an_episode_of_care_at_this_agen_56e6": "mspb_episode_ratio",
}


def get_json(url, tries=4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                return json.load(r)
        except Exception as e:  # noqa: BLE001
            if i == tries - 1:
                raise
            print(f"  retry {i+1} after error: {e}", file=sys.stderr)
            time.sleep(2 * (i + 1))


def query_all(ds, conditions=None):
    """Paginate the datastore query endpoint until all `count` rows are fetched."""
    rows, offset, count = [], 0, None
    while True:
        params = {"limit": PAGE, "offset": offset, "schema": "false", "keys": "true"}
        for i, (prop, val) in enumerate(conditions or []):
            params[f"conditions[{i}][property]"] = prop
            params[f"conditions[{i}][value]"] = val
        url = f"{API}/datastore/query/{ds}/0?" + urllib.parse.urlencode(params)
        d = get_json(url)
        count = d.get("count", count)
        batch = d.get("results", [])
        rows.extend(batch)
        offset += len(batch)
        if not batch or offset >= (count or 0):
            break
    if count is not None and len(rows) != count:
        print(f"WARNING {ds} {conditions}: got {len(rows)} rows, count={count}", file=sys.stderr)
    print(f"  {ds} {conditions or ''}: {len(rows)} rows (count={count})")
    return rows


def zip_to_metro_county():
    """ZIP(ZCTA) -> (state, county) for metro counties, by largest land-area overlap."""
    print("Downloading Census ZCTA-county relationship file...")
    with urllib.request.urlopen(CENSUS_ZCTA_COUNTY, timeout=300) as r:
        text = r.read().decode("utf-8-sig")
    best = {}
    for row in csv.DictReader(io.StringIO(text), delimiter="|"):
        z = row["GEOID_ZCTA5_20"]
        if not z:
            continue
        area = int(row["AREALAND_PART"] or 0)
        if z not in best or area > best[z][0]:
            best[z] = (area, row["GEOID_COUNTY_20"])
    return {z: FIPS_TO_COUNTY[f] for z, (_, f) in best.items() if f in FIPS_TO_COUNTY}


def write_csv(path, rows, cols):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def alias(i):
    s, i = "", i
    while True:
        s = chr(65 + i % 26) + s
        i = i // 26 - 1
        if i < 0:
            return "Facility " + s


def main():
    os.makedirs(OUT, exist_ok=True)
    pulled = datetime.date.today().isoformat()

    # 1. Provider info
    print("Provider info...")
    prov = []
    for st, counties in METRO.items():
        rows = query_all(DS_PROVIDER, [("state", st)])
        seen = {r["countyparish"] for r in rows}
        missing = set(counties) - seen
        if missing:
            print(f"WARNING: county names not found in {st}: {missing}", file=sys.stderr)
        prov += [r for r in rows if r["countyparish"] in counties]
    prov.sort(key=lambda r: (r["state"], r["countyparish"], r["provider_name"]))
    ccns = {r["cms_certification_number_ccn"] for r in prov}
    with open(os.path.join(OUT, "snf_nyc_metro_raw.json"), "w") as f:
        json.dump({"source": f"{API}/datastore/query/{DS_PROVIDER}/0", "pulled": pulled,
                   "count": len(prov), "results": prov}, f, indent=1)

    # 2. QRP provider data (long) -> pivot
    print("SNF QRP provider data...")
    qrp_long = []
    for st in METRO:
        qrp_long += [r for r in query_all(DS_QRP, [("state", st)])
                     if r["cms_certification_number_ccn"] in ccns]
    all_codes = sorted({r["measure_code"] for r in qrp_long})
    unmapped = [c for c in all_codes if c not in QRP_COLS]
    pivot = {}
    for r in qrp_long:
        code = r["measure_code"]
        if code in QRP_COLS:
            pivot.setdefault(r["cms_certification_number_ccn"], {})[QRP_COLS[code]] = r["score"]
    write_csv(os.path.join(OUT, "snf_qrp_nyc_metro_long.csv"), qrp_long,
              ["cms_certification_number_ccn", "measure_code", "score", "footnote",
               "start_date", "end_date"])

    # 3. National
    print("SNF QRP national data...")
    nat = query_all(DS_QRP_NAT)
    with open(os.path.join(OUT, "snf_qrp_national.json"), "w") as f:
        json.dump({"source": f"{API}/datastore/query/{DS_QRP_NAT}/0", "pulled": pulled,
                   "measures": {r["measure_code"]: {k: r[k] for k in
                                ("score", "footnote", "start_date", "end_date")}
                                for r in nat}}, f, indent=1)

    # Joined slim file
    qcols = list(dict.fromkeys(QRP_COLS.values()))
    joined = []
    for r in prov:
        row = {c: r.get(c, "") for c in SLIM_COLS}
        row.update({c: pivot.get(r["cms_certification_number_ccn"], {}).get(c, "") for c in qcols})
        joined.append(row)
    write_csv(os.path.join(OUT, "snf_nyc_metro.csv"), joined, SLIM_COLS + qcols)

    # Demo aliases
    write_csv(os.path.join(OUT, "snf_demo_alias.csv"),
              [{"cms_certification_number_ccn": r["cms_certification_number_ccn"],
                "alias": alias(i), "state": r["state"], "countyparish": r["countyparish"]}
               for i, r in enumerate(prov)],
              ["cms_certification_number_ccn", "alias", "state", "countyparish"])

    # 4. Home health
    print("Home health agencies...")
    z2c = zip_to_metro_county()
    hh_zip = []
    for st in METRO:
        hh_zip += query_all(DS_HH_ZIP, [("state", st)])
    served = {}
    for r in hh_zip:
        if r["zip_code"][:5] in z2c:
            served.setdefault(r["cms_certification_number_ccn"], set()).add(r["zip_code"][:5])
    hh = []
    for st in METRO:
        for r in query_all(DS_HH, [("state", st)]):
            ccn = r["cms_certification_number_ccn"]
            office = z2c.get(r["zip_code"][:5])
            n_served = len(served.get(ccn, ()))
            if not office and not n_served:
                continue
            row = {HH_RENAME.get(c, c): r.get(c, "") for c in HH_COLS}
            row["office_county"] = office[1] if office else ""
            row["office_in_metro"] = "Y" if office else "N"
            row["metro_zips_served"] = n_served
            row["metro_counties_served"] = ";".join(sorted({z2c[z][1] for z in served.get(ccn, ())}))
            hh.append(row)
    hh.sort(key=lambda r: (r["office_in_metro"] != "Y", r["state"], r["office_county"], r["provider_name"]))
    hh_cols = [HH_RENAME.get(c, c) for c in HH_COLS] + [
        "office_county", "office_in_metro", "metro_zips_served", "metro_counties_served"]
    write_csv(os.path.join(OUT, "home_health_nyc_metro.csv"), hh, hh_cols)

    meta = {"pulled": pulled, "snf_rows": len(prov), "qrp_long_rows": len(qrp_long),
            "qrp_codes_present": all_codes, "qrp_codes_not_pivoted": unmapped,
            "qrp_ccns_with_data": len(pivot), "national_rows": len(nat), "hh_rows": len(hh),
            "metro_zctas": len(z2c)}
    with open(os.path.join(OUT, "_pull_meta.json"), "w") as f:
        json.dump(meta, f, indent=1)
    print(json.dumps(meta, indent=1))


if __name__ == "__main__":
    main()
