"""Generate SYNTHETIC capability data for all NYC metro SNFs in data/cms/snf_nyc_metro.csv.

Language, specialty services, payers and bed availability are not in public CMS data.
The team decided to manufacture them for demonstration, labeled synthetic everywhere.
Values are seeded random draws with loose, made-up correlations (bigger and better
staffed facilities are more likely to offer specialty services; county shifts the
language mix). They are not facts about any facility.

The 3 demo facilities get fixed values so the demo story is stable.

    python3 scripts/make_synthetic_capabilities.py

Writes data/synthetic/snf_capabilities_synthetic.csv. Standard library only.
"""
import csv
import os
import random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "data", "cms", "snf_nyc_metro.csv")
OUT = os.path.join(ROOT, "data", "synthetic", "snf_capabilities_synthetic.csv")
SEED = 20261204
AS_OF = "2026-12-04"

# Made-up probabilities of having staff who speak each language, by county.
LANG = {
    "Spanish": {"default": 0.45, "Bronx": 0.85, "Queens": 0.75, "New York": 0.7, "Kings": 0.6, "Hudson": 0.8, "Passaic": 0.75, "Essex": 0.55, "Union": 0.6},
    "Chinese (Mandarin or Cantonese)": {"default": 0.1, "Queens": 0.4, "Kings": 0.35, "New York": 0.35},
    "Russian": {"default": 0.08, "Kings": 0.45, "Queens": 0.2, "Richmond": 0.25},
    "Haitian Creole": {"default": 0.1, "Kings": 0.4, "Queens": 0.25, "Nassau": 0.2, "Essex": 0.2},
    "Tagalog": {"default": 0.25},
    "Polish": {"default": 0.04, "Kings": 0.15, "Queens": 0.12, "Passaic": 0.12},
    "Korean": {"default": 0.05, "Queens": 0.15, "Bergen": 0.3},
    "Greek": {"default": 0.02, "Queens": 0.1},
    "Yiddish": {"default": 0.03, "Kings": 0.2, "Rockland": 0.3},
    "Bengali": {"default": 0.04, "Queens": 0.15, "Kings": 0.1, "Bronx": 0.1},
}

FIELDS = ["ccn", "synthetic", "staff_languages", "interpreter_access", "dialysis_on_site", "iv_therapy",
          "wound_care_program", "respiratory_therapy", "ventilator_unit", "stroke_rehab_program",
          "bariatric_capable", "memory_care_unit", "accepts_medicaid", "accepts_medicare_advantage",
          "beds_open_today", "synthetic_as_of"]

DEMO = {
    # Central Queens Rehab & Nursing Center: planned facility, flagged.
    "335472": dict(staff_languages="English", interpreter_access="phone line only", dialysis_on_site="N", iv_therapy="N",
                   wound_care_program="Y", respiratory_therapy="N", ventilator_unit="N", stroke_rehab_program="N",
                   bariatric_capable="N", memory_care_unit="N", accepts_medicaid="Y", accepts_medicare_advantage="Y", beds_open_today=3),
    # Queens Boulevard Extended Care Facility: where the patient is admitted.
    "335791": dict(staff_languages="English; Spanish; Tagalog", interpreter_access="in-person staff", dialysis_on_site="N", iv_therapy="Y",
                   wound_care_program="Y", respiratory_therapy="Y", ventilator_unit="N", stroke_rehab_program="Y",
                   bariatric_capable="Y", memory_care_unit="N", accepts_medicaid="Y", accepts_medicare_advantage="Y", beds_open_today=2),
    # New York Center For Rehabilitation & Nursing: good fit, no bed today.
    "335838": dict(staff_languages="English; Spanish; Greek; Russian", interpreter_access="in-person staff", dialysis_on_site="Y", iv_therapy="Y",
                   wound_care_program="Y", respiratory_therapy="Y", ventilator_unit="Y", stroke_rehab_program="Y",
                   bariatric_capable="Y", memory_care_unit="Y", accepts_medicaid="Y", accepts_medicare_advantage="Y", beds_open_today=0),
}


def num(v, d=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return d


def yn(rng, p):
    return "Y" if rng.random() < p else "N"


def main():
    rows = list(csv.DictReader(open(SRC)))
    out = []
    for r in rows:
        ccn = r["cms_certification_number_ccn"]
        rng = random.Random(f"{SEED}-{ccn}")
        county = r["countyparish"]
        size = min(num(r.get("number_of_certified_beds"), 120) / 300, 1.0)
        rn = min(num(r.get("adjusted_rn_staffing_hours_per_resident_per_day"), 0.6) / 1.2, 1.0)
        langs = ["English"] + [l for l, p in LANG.items() if rng.random() < p.get(county, p["default"])]
        rec = dict(
            ccn=ccn, synthetic="SYNTHETIC",
            staff_languages="; ".join(langs),
            interpreter_access="in-person staff" if len(langs) >= 3 else rng.choice(["phone line only", "video interpreter"]),
            dialysis_on_site=yn(rng, 0.08 + 0.2 * size),
            iv_therapy=yn(rng, 0.35 + 0.45 * rn),
            wound_care_program=yn(rng, 0.5 + 0.35 * rn),
            respiratory_therapy=yn(rng, 0.3 + 0.3 * size + 0.2 * rn),
            ventilator_unit=yn(rng, 0.04 + 0.15 * size),
            stroke_rehab_program=yn(rng, 0.3 + 0.3 * rn),
            bariatric_capable=yn(rng, 0.25 + 0.3 * size),
            memory_care_unit=yn(rng, 0.2 + 0.25 * size),
            accepts_medicaid=yn(rng, 0.92),
            accepts_medicare_advantage=yn(rng, 0.85),
            beds_open_today=rng.choice([0, 0, 0, 1, 1, 2, 3, 4, 6]),
            synthetic_as_of=AS_OF,
        )
        if ccn in DEMO:
            rec.update(DEMO[ccn])
        out.append(rec)
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(out)
    print(f"{OUT}: {len(out)} facilities")
    for k in ["dialysis_on_site", "iv_therapy", "wound_care_program", "respiratory_therapy", "stroke_rehab_program"]:
        print(f"  {k}: {sum(o[k] == 'Y' for o in out)} of {len(out)}")
    print(f"  Spanish-speaking staff: {sum('Spanish' in o['staff_languages'] for o in out)}; "
          f"no open bed: {sum(o['beds_open_today'] == 0 for o in out)}")


if __name__ == "__main__":
    main()
