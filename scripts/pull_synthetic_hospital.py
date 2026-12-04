"""Extract seed patients from the Synthetic Hospital benchmark (MIT, fully synthetic).

Source: https://github.com/sparkcpark/synthetic_hospital (commit 911f34c), benchmark_v1.3.db.
Download the .db yourself (92 MB, not committed here), then:

    python3 scripts/pull_synthetic_hospital.py /path/to/benchmark_v1.3.db

Writes data/synthetic/source_patients/sh_<id>.json: profile plus every encounter,
with the note split into its typed sections, in timeline order. Standard library only.
"""
import json
import os
import sqlite3
import sys

PATIENTS = ["2275", "2304", "2841", "2855"]
SOURCE = {
    "dataset": "Synthetic Hospital v1.3 (benchmark_v1.3.db)",
    "repo": "https://github.com/sparkcpark/synthetic_hospital",
    "commit": "911f34c4ac65a508543c4b3b90c373a0cd16534d",
    "license": "MIT, Copyright (c) 2026 sparkcpark",
    "citation": "Park, Chen, Dettmers. Synthetic Hospital: An Open, Verifiable, Physician-Validated Longitudinal EHR Benchmark. Preprint, 2026.",
    "note": "Fully synthetic, generated from medical education material. Not for clinical use.",
}

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "synthetic", "source_patients")


def main():
    db = sqlite3.connect(sys.argv[1])
    os.makedirs(OUT, exist_ok=True)
    for pid in PATIENTS:
        age, sex, race, ins, dx, com, prof = db.execute(
            "select age, sex, race_ethnicity, insurance, primary_diagnoses, comorbidities, profile "
            "from longitudinal_patients where patient_id=?", (pid,)).fetchone()
        encs = []
        for eid, order, etype, date, cc, dept, att in db.execute(
                "select encounter_id, encounter_order, encounter_type, encounter_date, chief_complaint, department, attending_name "
                "from longitudinal_encounters where patient_id=? order by encounter_order", (pid,)):
            sections = {t: txt for t, txt in db.execute(
                "select section_type, section_text from encounter_ehr_sections where encounter_id=? order by section_order", (eid,))}
            encs.append({"encounter_id": eid, "order": order, "type": etype, "date": date,
                         "chief_complaint": cc, "department": dept, "attending": att, "sections": sections})
        rec = {"_synthetic": "SYNTHETIC DATA from the Synthetic Hospital benchmark. Not a real patient.",
               "source": SOURCE, "source_patient_id": pid, "age": age, "sex": sex,
               "race_ethnicity": race, "insurance": ins,
               "primary_diagnoses": json.loads(dx), "comorbidities": json.loads(com),
               "profile": json.loads(prof), "encounters": encs}
        path = os.path.join(OUT, f"sh_{pid}.json")
        with open(path, "w") as f:
            json.dump(rec, f, indent=2)
        print(f"{path}: {len(encs)} encounters")


if __name__ == "__main__":
    main()
