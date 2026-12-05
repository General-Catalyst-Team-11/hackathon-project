"""Score the medication engine on every synthetic patient with an answer key.

    python3 scoring/score_all.py

Demo patient: data/synthetic/patient_record.json + expected_findings.json.
Test patients: data/synthetic/patients/<ID>/patient_record.json + expected_findings.json.
"""
import io
import json
import os
import sys
from contextlib import redirect_stdout

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from med_engine.run import run  # noqa: E402
from scoring.score import score  # noqa: E402


def cases():
    syn = os.path.join(ROOT, "data", "synthetic")
    yield os.path.join(syn, "patient_record.json"), os.path.join(syn, "expected_findings.json")
    pdir = os.path.join(syn, "patients")
    for pid in sorted(os.listdir(pdir)) if os.path.isdir(pdir) else []:
        rec, key = os.path.join(pdir, pid, "patient_record.json"), os.path.join(pdir, pid, "expected_findings.json")
        if os.path.exists(rec) and os.path.exists(key):
            yield rec, key


def main():
    tot = {"caught": 0, "total": 0, "false_flags": 0, "extras": 0, "bad_quotes": 0}
    for rec_path, key_path in cases():
        rec = json.load(open(rec_path))
        buf = io.StringIO()
        with redirect_stdout(buf):
            s = score(json.load(open(key_path)), run(rec_path), "medication", rec)
        print(buf.getvalue().rstrip())
        for k in tot:
            tot[k] += s[k]
    print(f"\nALL PATIENTS medication: caught {tot['caught']} of {tot['total']}; false flags {tot['false_flags']}; "
          f"extras {tot['extras']}; unverifiable quotes {tot['bad_quotes']}")


if __name__ == "__main__":
    main()
