"""Facility data: CMS (real, public) joined with synthetic capability data, plus benchmarks."""
import csv
import json
import re
import statistics
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CMS_CSV = ROOT / "data/cms/snf_nyc_metro.csv"
CAP_CSV = ROOT / "data/synthetic/snf_capabilities_synthetic.csv"
DEMO_PROFILES = ROOT / "data/synthetic/facility_profiles_synthetic.json"
NATIONAL = ROOT / "data/cms/snf_qrp_national.json"
DEMO_CCNS = ["335472", "335791", "335838"]

CMS_SOURCE = "CMS 4pq5-n9py"
QRP_SOURCE = "CMS fykj-qjee"
PERIODS = {
    "staffing": "CMS Provider Information, processed {processing_date}",
    "qrp_ppr": "10/01/2023 to 09/30/2025",
    "qrp_dtc": "10/01/2023 to 09/30/2025",
    "qrp_hai": "10/01/2024 to 09/30/2025",
}
BOOL_CAPS = ["dialysis_on_site", "iv_therapy", "wound_care_program", "respiratory_therapy", "ventilator_unit",
             "stroke_rehab_program", "bariatric_capable", "memory_care_unit", "accepts_medicaid", "accepts_medicare_advantage"]


def _num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


@lru_cache(maxsize=1)
def _cms_rows():
    return {r["cms_certification_number_ccn"]: r for r in csv.DictReader(open(CMS_CSV))}


@lru_cache(maxsize=1)
def _caps():
    out = {}
    with CAP_CSV.open() as file:
        for r in csv.DictReader(file):
            c = dict(r)
            c["staff_languages"] = [s.strip() for s in r["staff_languages"].split(";") if s.strip()]
            for k in BOOL_CAPS:
                c[k] = {"Y": True, "N": False}.get(r.get(k))
            c["beds_open_today"] = int(r["beds_open_today"]) if r.get("beds_open_today") not in (None, "") else None
            out[r["ccn"]] = c
    return out


def demo_distances(patient_id):
    distances = {}
    if patient_id == "SYN-001":
        for item in json.loads(DEMO_PROFILES.read_text())["facilities"]:
            note = item["location_note"].partition("; ")[2]
            match = re.search(r"(\d+(?:\.\d+)?) miles", note)
            if match:
                distances[item["ccn"]] = (float(match[1]), note)
    return distances


def cms_case_mix_ratio(row):
    """Implied CMS Case Mix Index ratio (reported / case-mix-adjusted nurse hours; 1.00 = national avg)."""
    for rep_key, adj_key in (
        ("reported_total_nurse_staffing_hours_per_resident_per_day",
         "adjusted_total_nurse_staffing_hours_per_resident_per_day"),
        ("reported_rn_staffing_hours_per_resident_per_day",
         "adjusted_rn_staffing_hours_per_resident_per_day"),
    ):
        rep, adj = _num(row.get(rep_key)), _num(row.get(adj_key))
        if rep is not None and adj is not None and adj > 0:
            return round(rep / adj, 2)
    return None


@lru_cache(maxsize=1)
def benchmarks():
    rows = list(_cms_rows().values())
    rn = sorted(x for x in (_num(r["adjusted_rn_staffing_hours_per_resident_per_day"]) for r in rows) if x is not None)
    q = statistics.quantiles(rn, n=4)
    cmi = sorted(x for x in (cms_case_mix_ratio(r) for r in rows) if x is not None)
    cmi_q = statistics.quantiles(cmi, n=4) if len(cmi) >= 4 else [1.0, 1.0, 1.0]
    nat = json.load(open(NATIONAL)).get("measures", {})
    return {
        "metro": {
            "n_facilities": len(rn),
            "adjusted_rn_hours_p25": round(q[0], 2),
            "adjusted_rn_hours_median": round(q[1], 2),
            "adjusted_rn_hours_p75": round(q[2], 2),
            "case_mix_ratio_p25": round(cmi_q[0], 2),
            "case_mix_ratio_median": round(cmi_q[1], 2),
            "case_mix_ratio_p75": round(cmi_q[2], 2),
            "source": f"{CMS_SOURCE}, NYC metro ({len(rn)} facilities)",
        },
        "national": {k: v.get("score") for k, v in nat.items()},
    }


def facility(ccn):
    r = _cms_rows().get(ccn)
    if r is None:
        return None
    return {
        "ccn": ccn,
        "name": r["provider_name"],
        "city": r["citytown"],
        "county": r["countyparish"],
        "zip": r["zip_code"],
        "lat": _num(r["latitude"]),
        "lon": _num(r["longitude"]),
        "cms": r,
        "cms_case_mix_ratio": cms_case_mix_ratio(r),
        "synthetic_capabilities": _caps().get(ccn),
        "periods": {k: v.format(processing_date=r.get("processing_date", "")) for k, v in PERIODS.items()},
    }


def all_ccns():
    return list(_cms_rows().keys())


def build_facilities_json(ccns=DEMO_CCNS, path=ROOT / "data/facilities.json"):
    out = {
        "_note": "CMS fields are real public data (cite CMS and the measurement period). 'synthetic_capabilities' is SYNTHETIC, for demonstration.",
        "benchmarks": benchmarks(),
        "facilities": [facility(c) for c in ccns],
    }
    Path(path).write_text(json.dumps(out, indent=2))
    return path


if __name__ == "__main__":
    print(build_facilities_json())
